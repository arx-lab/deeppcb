#!/usr/bin/env python3
"""Have a layout graded by the task's verifier, in a fresh container, and keep the review.

    scripts/run_review.py TASK LAYOUT [--service claude|codex|grok] [--model MODEL] [--effort ...]
                          [--one-rule]

LAYOUT is a board file (.kicad_pcb) or a project folder: a run's workdir/project, rollouts/TASK/ROLLOUT/project, or
tasks/TASK/answer-key.
The benchmark used Claude Opus 5.5 at medium for review. Board generation used xhigh.

The reviewer gets this in its working folder, as the benchmark's reviewers did:
    project/                        the layout's KiCad project (a board file alone is put into the task's starting
                                    project, so that the rule check runs on the board's own limits)
    context/before/                 the task's starting board
    context/instructions.md         verifier/SKILL/instructions.md, with tasks/TASK/this-board.md as "This board"
    context/general-preferences.md  the rules every layout shares, and the gates DRC and High current
    context/tools/                  measure.py, the measuring tool, and its guide
    context/plots/                  KiCad's plots of the layout, made beforehand by scripts/plots.py
and the prompt verifier/prompt.md with the task's names filled in, followed by prompts/viewing.md. It is not told
who or what made the layout.

--one-rule asks for the rule "Pair kept together" alone, with verifier/prompt-one-rule.md. That rule belongs to the pair
gate of four tasks (ddr-length-match R3, hdmi-tmds R1, usb3-ss R1, ethernet-phy R2) and is included in the full review. This optional diagnostic does not replace a full review.

Results go into runs/TASK-review-SERVICE-MODEL-TIME/ (or --out): review.json (the verdict and every gate's result),
review.md (the reviewer's closing message), workdir/ (what it was given and the pictures it made), transcript.jsonl,
prompt.md and sendoff.json (the prompt as sent and every file with its checksum), network.log.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import common as C

V = C.ROOT / "verifier"
ONE_RULE = "Pair kept together"
ONE_RULE_GATE = {"ddr-length-match": "R3", "hdmi-tmds": "R1", "usb3-ss": "R1", "ethernet-phy": "R2"}
GENERAL_GATES = ["DRC", "High current"]


def natural(ref):
    m = re.match(r"^(.*?)(\d+)$", ref)
    return (m.group(1), int(m.group(2))) if m else (ref, 0)


def names(task: dict) -> dict:
    """The names the reviewer's prompt is filled with."""
    parts = sorted(task.get("parts") or [], key=natural)
    more = sorted(task.get("fixed") or [], key=natural)
    anchor = task["anchor"] + (f" (on this board {' and '.join(more)} too)" if more else "")
    return {"board": task["source"]["board"], "title": task["title"], "count": len(parts), "list": ", ".join(parts), "anchor": anchor}


def gates_in(instructions: str) -> list:
    """The gates of the criteria: P1.. under Placement, R1.. under Routing, then the two general gates."""
    ids, section = [], None
    for line in instructions.splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
        m = re.match(r"- \*\*([PR]\d+)\.", line)
        if m and section in ("Placement", "Routing"):
            ids.append(m.group(1))
    return ids + GENERAL_GATES


def version(skill: str, facts: str, prompt: str) -> dict:
    """What a verdict depends on besides the board, as a hash of each part and one short hash of them all. Reviews
    compare only when this is equal."""
    parts = {"criteria": (V / skill / "instructions.md").read_bytes(), "board_facts": facts.encode(),
             "general": (V / "general-preferences.md").read_bytes(), "prompt": (V / prompt).read_bytes(),
             "tools": b"".join(f.read_bytes() for f in sorted((V / "tools").glob("*")) if f.is_file())}
    out = {k: hashlib.sha256(v).hexdigest()[:16] for k, v in parts.items()}
    out["version"] = hashlib.sha256("".join(out[k] for k in sorted(out)).encode()).hexdigest()[:12]
    return out


def canon(label: str) -> str:
    low = label.strip().strip(" .:-*`").lower()
    m = re.match(r"([pr]\d+)\b", low)
    if m:
        return m.group(1).upper()
    return {"drc": "DRC", "high current": "High current", "high-current": "High current"}.get(low, label.strip())


def read_review(text: str, expected: list) -> dict:
    """The verdict and each gate's result, from the JSON block the prompt asks for. A missing, extra or repeated gate,
    or a verdict that does not follow from the gates, is listed under "problems" and makes the review incomplete."""
    blocks = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    try:
        data = json.loads(blocks[-1]) if blocks else {}
    except ValueError:
        data = {}
    gates = []
    for g in data.get("gates", []):
        res = str(g.get("result", "")).upper().replace("/", "").strip()
        gates.append({"gate": canon(str(g.get("gate", ""))), "result": "NA" if res.startswith(("NA", "N A", "SKIP")) else res,
                      "says": str(g.get("measured", "")), "against": str(g.get("against", "")), "na_reason": str(g.get("na_reason", ""))})
    verdict = str(data.get("verdict", "")).upper() or None
    seen = [g["gate"] for g in gates]
    failed = [g["gate"] for g in gates if g["result"] == "FAIL"]
    problems = [p for p in (
        "no JSON block" if not blocks else "",
        "repeated: " + ", ".join(sorted({g for g in seen if seen.count(g) > 1})) if len(set(seen)) < len(seen) else "",
        "missing: " + ", ".join(g for g in expected if g not in seen) if any(g not in seen for g in expected) else "",
        "not in the criteria: " + ", ".join(g for g in seen if g not in expected) if any(g not in expected for g in seen) else "",
        "no result: " + ", ".join(g["gate"] for g in gates if g["result"] not in ("PASS", "FAIL", "NA"))
        if any(g["result"] not in ("PASS", "FAIL", "NA") for g in gates) else "",
        f"verdict {verdict} does not follow from the gates" if verdict and gates and (verdict == "FAIL") != bool(failed) else "",
    ) if p]
    return {"verdict": verdict, "gates": gates, "failed": failed, "na": [g["gate"] for g in gates if g["result"] == "NA"],
            "problems": problems, "complete": not problems and verdict is not None}


def stage(name: str, layout: Path, staged: Path, one_rule: bool) -> tuple[str, dict]:
    """Put together the reviewer's working folder. -> the prompt as sent, and the verifier's version"""
    folder, task = C.task(name)
    board = task["source"]["board"]
    start = folder / "starting-board"
    project = staged / "project"
    if layout.suffix == ".kicad_pcb":
        C.copy_project(start, project, licence=False)
        shutil.copyfile(layout, project / board)
    elif (layout / board).is_file():
        # A folder that holds only some of the project's files (tasks/TASK/answer-key, or a published rollout's
        # project/, which keeps only the files that differ from the starting board) is put over the task's starting
        # project, so that the reviewer has the whole project and the rule check runs on the board's own limits.
        if any(not (layout / f.relative_to(start)).exists() for f in start.rglob("*.kicad_*")):
            C.copy_project(start, project, licence=False)
        C.copy_project(layout, project, licence=False, view_settings=layout == folder / "answer-key")
    else:
        sys.exit(f"No board {board} in {layout}")
    context = staged / "context"
    (context / "before").mkdir(parents=True)
    for suffix in (".kicad_pcb", ".kicad_pro"):
        shutil.copyfile((start / board).with_suffix(suffix), (context / "before" / board).with_suffix(suffix))
    criteria = (V / task["skill"] / "instructions.md").read_text()
    facts = (folder / "this-board.md").read_text().strip()
    (context / "instructions.md").write_text(criteria.replace("\n## How to grade", f"\n## This board\n\n{facts}\n\n## How to grade", 1))
    shutil.copyfile(V / "general-preferences.md", context / "general-preferences.md")
    shutil.copytree(V / "tools", context / "tools", ignore=shutil.ignore_patterns("__pycache__", "tests"))
    # KiCad's plots of the layout, made in a container of the base image with no network. KiCad rewrites its local
    # settings file (.kicad_prl) when it opens a board: the reviewer gets the layout's files as they were.
    kept = {f: f.read_bytes() for f in project.rglob("*") if f.is_file()}
    C.open_to_container(staged)
    done = subprocess.run(["docker", "run", "--rm", "--network", "none", "--workdir", "/home/workdir",
                           "--volume", f"{staged}:/home/workdir", "--volume", f"{C.ROOT / 'scripts' / 'plots.py'}:/plots.py:ro",
                           C.BASE_IMAGE, "python3", "/plots.py", f"project/{board}", "context/plots", *task.get("parts", [])],
                          capture_output=True, text=True, timeout=1800)
    if done.returncode or "RESULT " not in done.stdout:
        sys.exit(f"Could not make the plots: {(done.stderr or done.stdout).strip()[-500:]}")
    C.give_back(staged)
    for f, data in kept.items():
        if f.read_bytes() != data:
            f.write_bytes(data)
    asks = "prompt-one-rule.md" if one_rule else "prompt.md"
    more = {"rule": ONE_RULE, "gate": ONE_RULE_GATE[name]} if one_rule else {}
    prompt = (V / asks).read_text().format(**names(task), **more) + (C.ROOT / "prompts" / "viewing.md").read_text()
    ver = {**version(task["skill"], facts, asks),
           "expected_gates": [more["gate"]] if one_rule else gates_in((context / "instructions.md").read_text())}
    return prompt, ver


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("task")
    p.add_argument("layout", type=Path)
    p.add_argument("--one-rule", action="store_true", help=f'judge only the rule "{ONE_RULE}" (the four pair tasks)')
    C.add_service_args(p)
    p.set_defaults(effort="medium")
    a = p.parse_args()
    C.ready(a.service)
    if a.one_rule and a.task not in ONE_RULE_GATE:
        sys.exit(f"--one-rule is for {', '.join(ONE_RULE_GATE)} only")
    model = a.model or C.SERVICES[a.service]["model"]
    out = a.out or C.new_out("review", a.task, a.service, model)
    out.mkdir(parents=True, exist_ok=True)
    staged = out / "workdir"
    prompt, ver = stage(a.task, a.layout.resolve(), staged, a.one_rule)
    expected = ver.pop("expected_gates")
    setup = {"service": a.service, "model": model, "effort": a.effort, "image": C.SERVICES[a.service]["image"],
             "network": "open" if a.open_network else "limited to " + " ".join(C.SERVICES[a.service]["hosts"]),
             "verifier": ver, "layout": str(a.layout)}
    C.write_sendoff(out, f"review of {a.layout} for task {a.task}", staged, prompt, setup)
    print(f"Reviewing {a.layout} ({a.task}) on {a.service} {model} at {a.effort}, verifier {ver['version']}. Results: {out}", flush=True)
    record = C.trial(a.service, model, a.effort, prompt, staged, out, a.open_network)
    text = record.pop("result", "")
    (out / "review.md").write_text((text or "(The reviewer gave no closing message.)") + "\n")
    review = {"task": a.task, **setup, **record, **read_review(text, expected)}
    (out / "review.json").write_text(json.dumps(review, indent=1))
    print(f"{review['verdict'] or 'no verdict'}" + (f" (failed: {', '.join(review['failed'])})" if review["failed"] else "")
          + (f"; INCOMPLETE: {'; '.join(review['problems'])}" if review["problems"] else "")
          + f"; {record.get('minutes')} min" + (f", ${record['cost_usd']}" if record.get("cost_usd") else ""))
    return 0 if review["complete"] and not record.get("error") else 1


if __name__ == "__main__":
    sys.exit(main())

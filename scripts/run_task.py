#!/usr/bin/env python3
"""Run one task on a model, in a fresh container, and keep what it made.

    scripts/run_task.py TASK [--service claude|codex|grok] [--model MODEL] [--effort low|medium|high|xhigh|max]

The container gets exactly what every rollout of the benchmark got: the task's starting project in project/, and the
prompt tasks/TASK/prompt.md followed by prompts/viewing.md. Nothing else. Its network reaches only the model's own
servers unless --open-network is given.

Results go into runs/TASK-task-SERVICE-MODEL-TIME/ (or --out):
    workdir/          everything the model left in its working folder; the board it made is in workdir/project/
    result.json       service, model, effort, time, turns, cost or tokens
    closing-message.md, transcript.jsonl, sessions/ (Codex and Grok's own record), network.log
    prompt.md, sendoff.json   the prompt as sent and every file the container was given, with its checksum
Review it with: scripts/run_review.py TASK runs/.../workdir/project
"""
import argparse
import json
import sys

import common as C


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("task")
    C.add_service_args(p)
    a = p.parse_args()
    C.ready(a.service)
    folder, task = C.task(a.task)
    model = a.model or C.SERVICES[a.service]["model"]
    out = a.out or C.new_out("task", a.task, a.service, model)
    out.mkdir(parents=True, exist_ok=True)
    workdir = out / "workdir"
    C.copy_project(folder / "starting-board", workdir / "project")
    prompt = (folder / "prompt.md").read_text() + (C.ROOT / "prompts" / "viewing.md").read_text()
    setup = {"service": a.service, "model": model, "effort": a.effort, "image": C.SERVICES[a.service]["image"],
             "network": "open" if a.open_network else "limited to " + " ".join(C.SERVICES[a.service]["hosts"])}
    C.write_sendoff(out, f"task {a.task}", workdir, prompt, setup)
    print(f"Running {a.task} on {a.service} {model} at {a.effort}. Results: {out}", flush=True)
    record = C.trial(a.service, model, a.effort, prompt, workdir, out, a.open_network)
    (out / "closing-message.md").write_text(record.pop("result", "") + "\n")
    board = workdir / "project" / task["source"]["board"]
    result = {"task": a.task, **setup, **record, "board": str(board.relative_to(out))}
    (out / "result.json").write_text(json.dumps(result, indent=1))
    print(json.dumps({k: v for k, v in result.items() if k in ("minutes", "turns", "cost_usd", "tokens", "error", "exit_status")}))
    print(f"Review it with: scripts/run_review.py {a.task} {board.parent}")
    return 1 if result.get("error") else 0


if __name__ == "__main__":
    sys.exit(main())

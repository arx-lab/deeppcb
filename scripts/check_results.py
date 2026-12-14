"""Check the archived DeepPCB files and reproduce the paper's pass counts offline."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "gpt-6.2-astra": 49,
    "gpt-6.3-astra": 47,
    "claude-fable-5-2": 48,
    "claude-opus-5-5": 41,
    "gpt-6.2-sol": 16,
    "grok-4.7": 5,
}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def main():
    rollouts = ROOT / "rollouts"
    tasks = {}
    for file in (ROOT / "tasks").glob("*/task.json"):
        task = file.parent.name
        board = json.loads(file.read_text())["source"]["board"]
        tasks[task] = board
        for path in (file.parent / "prompt.md", file.parent / "starting-board" / board,
                     file.parent / "answer-key" / board, ROOT / "verifier" / task / "instructions.md"):
            require(path.is_file(), f"Missing {path}")
    require(len(tasks) == 14, "Expected 14 tasks")
    seen = set()
    passed = Counter()
    with (rollouts / "results.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            task, model, n = row["task"], row["model"], int(row["round"])
            key = task, model, n
            require(task in tasks and model in EXPECTED and 1 <= n <= 8 and key not in seen,
                    f"Unexpected or duplicate trial {key}")
            seen.add(key)
            folder = rollouts / task / row["rollout"]
            meta = json.loads((folder / "result.json").read_text())
            for field in ("task", "model", "round", "tool", "effort", "rollout"):
                require(str(meta[field]) == row[field], f"{key} mismatched {field}")
            for path in (folder / "transcript.txt", folder / "project" / tasks[task]):
                require(path.is_file() and path.stat().st_size, f"Missing or empty {path}")
            require(row["effort"] == "xhigh" and row["review_effort"] == "medium", f"{key} effort mismatch")
            require(row["review_model"] == "claude-opus-5-5", f"{key} reviewer mismatch")
            digest = hashlib.sha256((folder / "project" / tasks[task]).read_bytes()).hexdigest()
            require(row["board_sha256"] == digest, f"{key} board mismatch")
            verdict = "FAIL" if row["failed_gates"].strip() else "PASS"
            require(row["verdict"] == verdict, f"{key} inconsistent verdict")
            passed[model] += verdict == "PASS"
    require(len(seen) == 672, f"Expected 672 trials, found {len(seen)}")
    for model, total in EXPECTED.items():
        print(f"{model:20} {passed[model]:3}/112  {passed[model]/112:3.0%}")
        require(passed[model] == total, f"{model} differs from the paper")
    print(f"Total                {sum(passed.values())}/672")


if __name__ == "__main__":
    main()

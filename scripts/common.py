"""What run_task.py and run_review.py share: the services, the images, the logins, and one trial in a container."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_IMAGE = "ghcr.io/arx-lab/deeppcb-base:kicad10.0.8"

# One entry for each command-line tool. `image` is built by environment/build.sh on top of the base image. `hosts` are
# the only hosts a trial can reach when the network is limited (the default). `keys` are the environment variables a
# login is read from, in order.
SERVICES = {
    "claude": {"image": "deeppcb-claude:2.1.334", "model": "claude-opus-5-5",
               "hosts": ["api.anthropic.com"], "keys": ["ANTHROPIC_API_KEY"]},
    "codex": {"image": "deeppcb-codex:0.177.3", "model": "gpt-6.3-astra",
              "hosts": ["api.openai.com"], "keys": ["OPENAI_API_KEY", "CODEX_API_KEY"]},
    "grok": {"image": "deeppcb-grok:1.0.104", "model": "grok-4.7",
             "hosts": ["api.x.ai"], "keys": ["XAI_API_KEY"]},
}
EFFORTS = ["low", "medium", "high", "xhigh", "max"]
KICAD_FILES = {".kicad_pcb", ".kicad_pro", ".kicad_prl", ".kicad_sch", ".kicad_sym", ".kicad_mod", ".kicad_dru", ".kicad_wks",
               ".sch", ".lib", ".dcm", ".pro"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def task(name: str) -> tuple[Path, dict]:
    folder = ROOT / "tasks" / name
    if not (folder / "task.json").is_file():
        names = sorted(p.name for p in (ROOT / "tasks").iterdir() if (p / "task.json").is_file())
        sys.exit(f"No task '{name}'. The tasks: {', '.join(names)}")
    return folder, json.loads((folder / "task.json").read_text())


def copy_project(src: Path, dst: Path, licence: bool = True, view_settings: bool = True):
    """The KiCad files of a project folder, and nothing else that was left beside them. A task agent is given the
    board's licence file too; a reviewer is not, nor KiCad's own view settings (.kicad_prl) from a model's folder."""
    keep = {"fp-lib-table", "sym-lib-table"} | ({"LICENSE"} if licence else set())
    for f in sorted(src.rglob("*")):
        rel = f.relative_to(src)
        if f.suffix == ".kicad_prl" and not view_settings:
            continue
        if f.is_file() and not f.is_symlink() and (f.suffix in KICAD_FILES or f.name in keep) \
                and not any(p.startswith(".") or p.endswith("-backups") for p in rel.parts):
            (dst / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst / rel)


def add_service_args(parser, model_default: str | None = None):
    parser.add_argument("--service", choices=SERVICES, default="claude", help="the command-line tool (default: claude)")
    parser.add_argument("--model", help="the model (default: the service's model in scripts/common.py)")
    parser.add_argument("--effort", choices=EFFORTS, default="xhigh", help="reasoning effort (default: %(default)s)")
    parser.add_argument("--open-network", action="store_true",
                        help="let the container reach the whole internet, not only the model's own servers")
    parser.add_argument("--out", type=Path, help="where to keep the results (default: runs/...)")


def write_sendoff(out: Path, what: str, staged: Path, prompt: str, setup: dict):
    """The record of what the container was given: the prompt as sent and every file with its checksum."""
    files = [[str(f.relative_to(staged)), f.stat().st_size, sha(f)] for f in sorted(staged.rglob("*")) if f.is_file()]
    (out / "prompt.md").write_text(prompt)
    (out / "sendoff.json").write_text(json.dumps({"what": what, **setup, "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
                                                  "files": files}, indent=1))


# ---- the network: an internal Docker network whose only way out is a proxy that lets through the service's hosts

def _docker(*args, check=True, **kw) -> subprocess.CompletedProcess:
    return subprocess.run(["docker", *args], capture_output=True, text=True, check=check, **kw)


class Network:
    """`with Network(hosts) as net:` gives the `docker run` options of a trial that can reach only `hosts` (port 443),
    through a proxy in a container of the base image. The proxy's log is kept as network.log."""

    def __init__(self, hosts: list[str], out: Path):
        self.hosts, self.out, self.name = hosts, out, f"deeppcb-{uuid.uuid4().hex[:10]}"

    def __enter__(self) -> list[str]:
        _docker("network", "create", "--internal", self.name)
        _docker("run", "--detach", "--name", self.name, "--volume", f"{ROOT / 'scripts' / 'proxy.py'}:/proxy.py:ro",
                BASE_IMAGE, "python3", "/proxy.py", "3128", *self.hosts)
        _docker("network", "connect", self.name, self.name)
        ip = _docker("inspect", "--format", f'{{{{(index .NetworkSettings.Networks "{self.name}").IPAddress}}}}', self.name).stdout.strip()
        proxy = f"http://{ip}:3128"
        self.options = ["--network", self.name] + [x for v in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy")
                                                   for x in ("--env", f"{v}={proxy}")] + ["--env", "NO_PROXY=localhost,127.0.0.1"]
        for _ in range(60):
            if "listening" in _docker("logs", self.name, check=False).stdout:
                break
            time.sleep(0.5)
        self.check()
        return self.options

    def check(self):
        """Before the model starts: a host that is not listed, and a bare address without the proxy, must not be
        reached; every listed host must be."""
        script = ('try() { curl -s -o /dev/null --max-time 10 "$@"; }; try https://example.com && echo "OPEN example.com"; '
                  'try --noproxy "*" https://1.1.1.1 && echo "OPEN 1.1.1.1"; '
                  'for h in "$@"; do try "https://$h" || echo "CLOSED $h"; done; echo CHECKED')
        done = _docker("run", "--rm", *self.options, BASE_IMAGE, "bash", "-c", script, "check", *self.hosts, check=False)
        if "OPEN" in done.stdout or "CLOSED" in done.stdout or "CHECKED" not in done.stdout:
            self.__exit__()
            sys.exit(f"The network is not as it must be, so nothing was run:\n{done.stdout}{done.stderr}")

    def __exit__(self, *exc):
        log = _docker("logs", self.name, check=False)
        (self.out / "network.log").write_text(log.stdout + log.stderr)
        _docker("rm", "--force", self.name, check=False)
        _docker("network", "rm", self.name, check=False)


# ---- one trial

def login(service: str) -> dict:
    keys = SERVICES[service]["keys"]
    for key in keys:
        if os.environ.get(key, "").strip():
            return {"CODEX_API_KEY" if service == "codex" else key: os.environ[key]}
    sys.exit(f"Set {' or '.join(keys)} to run {service}.")


def command(service: str, model: str, effort: str, prompt: str) -> list[str]:
    """The tool, run once on the prompt with nobody at the keyboard, every message and tool call written as JSON."""
    if service == "claude":
        return ["claude", "--print", prompt, "--model", model, "--effort", effort, "--dangerously-skip-permissions",
                "--strict-mcp-config", "--output-format", "stream-json", "--verbose"]
    if service == "codex":
        return ["codex", "exec", prompt, "-m", model, "-c", f'model_reasoning_effort="{effort}"',
                "--dangerously-bypass-approvals-and-sandbox", "--skip-git-repo-check", "-c", 'web_search="disabled"',
                "-c", 'model_reasoning_summary="detailed"', "--json"]
    return ["grok", "-p", prompt, "-m", model, "--effort", effort, "--always-approve",
            "--disallowed-tools", "send_feedback", "--output-format", "streaming-messages-json"]


def ready(service: str):
    """Stop with a plain message, before anything is made, where Docker, the tool's image or its login is missing."""
    done = _docker("version", "--format", "{{.Server.Version}}", check=False)
    if done.returncode:
        sys.exit(f"Docker does not answer. Is it running, and may your user use it?\n  {done.stderr.strip()[:300]}")
    image = SERVICES[service]["image"]
    if _docker("image", "inspect", image, check=False).returncode:
        sys.exit(f"Image {image} is not built: run environment/build.sh {service}")
    login(service)


def trial(service: str, model: str, effort: str, prompt: str, workdir: Path, out: Path, open_network: bool) -> dict:
    """Run the tool in a fresh container of its image on `workdir` (mounted as /home/workdir), write the transcript
    and the tool's own session record into `out`, and return the closing record: the last message, turns, time, cost
    or tokens. The container is deleted when the tool exits."""
    image = SERVICES[service]["image"]
    env = login(service)
    home = Path(tempfile.mkdtemp(prefix="deeppcb-home-"))          # the tool's own folder in the container's home
    mounts = ["--volume", f"{workdir}:/home/workdir"]
    if service == "codex":
        mounts += ["--volume", f"{home}:/home/kicad/.codex"]
    elif service == "grok":
        mounts += ["--volume", f"{home}:/home/kicad/.grok", "--env", "SHELL=/bin/bash"]
    open_to_container(workdir, home)
    options = ["--rm", *mounts, *[x for k in env for x in ("--env", k)]]
    started = time.time()
    with open(out / "transcript.jsonl", "w") as transcript:
        run = lambda net: subprocess.run(["docker", "run", *options, *net, image, *command(service, model, effort, prompt.rstrip("\n"))],
                                         stdout=transcript, stdin=subprocess.DEVNULL, env={**os.environ, **env})
        if open_network:
            (out / "network.log").write_text("open: the whole internet could be reached\n")
            status = run([]).returncode
        else:
            with Network(SERVICES[service]["hosts"], out) as net:
                status = run(net).returncode
    give_back(workdir, home)
    if (home / "sessions").is_dir():
        shutil.move(str(home / "sessions"), out / "sessions")
    shutil.rmtree(home, ignore_errors=True)
    record = closing(out)
    record.update(exit_status=status, minutes=round((time.time() - started) / 60, 1))
    for value in env.values():                                     # no login is kept in any file of the results
        for f in out.rglob("*"):
            if f.is_file() and f.suffix in (".jsonl", ".json", ".md", ".log", ".txt"):
                text = f.read_text(errors="replace")
                if value in text:
                    f.write_text(text.replace(value, "[login removed]"))
    return record


def closing(out: Path) -> dict:
    """The run's last message, turns and cost. Claude Code and Grok Build end their transcript with a `result` event
    (more than one when the tool was woken again after its answer: the answer is the one with the most turns). Codex
    writes none: its own session record has the last message, and the tokens used instead of a price."""
    events = []
    for line in (out / "transcript.jsonl").read_text(errors="replace").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and e.get("type") == "result":
            events.append(e)
    if events:
        main = max(events, key=lambda e: e.get("num_turns") or 0)
        return {"result": main.get("result") or "", "turns": sum(e.get("num_turns") or 0 for e in events),
                "cost_usd": max(e.get("total_cost_usd") or 0 for e in events), "error": bool(main.get("is_error"))}
    record, turns = {"result": "", "error": True}, 0
    files = sorted((out / "sessions").rglob("*.jsonl")) if (out / "sessions").is_dir() else []
    for line in (files[0].read_text(errors="replace").splitlines() if files else []):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        p = e.get("payload") if isinstance(e, dict) and e.get("type") == "event_msg" else None
        if isinstance(p, dict) and p.get("type") == "token_count":
            turns += 1
            record["tokens"] = (p.get("info") or {}).get("total_token_usage")
        elif isinstance(p, dict) and p.get("type") == "task_complete":
            record.update(result=p.get("last_agent_message") or "", error=False)
    record["turns"] = turns
    return record


def open_to_container(*paths: Path):
    """The containers work as the image's user, id 1000. When you are not 1000, let it write into these folders."""
    if os.getuid() != 1000:
        for top in paths:
            for p in [top, *top.rglob("*")]:
                p.chmod(p.stat().st_mode | (0o777 if p.is_dir() else 0o666))


def give_back(*paths: Path):
    """Make you the owner again of everything a container wrote into these folders."""
    if os.getuid() != 1000:
        mounts = [x for i, p in enumerate(paths) for x in ("--volume", f"{p}:/f{i}")]
        _docker("run", "--rm", "--user", "0", *mounts, BASE_IMAGE, "chown", "-R", f"{os.getuid()}:{os.getgid()}",
                *[f"/f{i}" for i in range(len(paths))], check=False)


def new_out(kind: str, name: str, service: str, model: str) -> Path:
    out = ROOT / "runs" / f"{name}-{kind}-{service}-{model}-{time.strftime('%Y%m%d-%H%M%S')}"
    out.mkdir(parents=True)
    return out

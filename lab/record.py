"""A run's folder: everything needed to understand, replay and compare it.

    runs/<id>/
      run.json        what ran: the config, the code (commit, branch, diff when
                      dirty), the engine version, the parent run of a replay
      calls.jsonl     every model call: role, model, settings, the messages (a
                      long one as a blob), the reply, tokens, cost, time, errors
      events.jsonl    what happened: the player's inputs, the engine's own
                      events, what each step showed, errors, the stop
      states.jsonl    the engine's whole state after each step
      transcript.md   the experiment header and the steps a player reads
      budget.jsonl    the run's own spending ledger (`budget.py`)
      summary.json    written when the run ends: steps, why it stopped, calls,
                      tokens, cost, where a replay diverged
      blobs/<sha>.txt message texts too long to repeat in every call record

Runs live in `runs/` at the root of the main checkout, shared by every git
worktree (`LAB_RUNS` overrides it), git-ignored, and never pruned.

Everything written passes through `redact`, so an API key that reaches a
prompt, a reply or an error message never reaches the disk.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from datetime import datetime
from importlib import metadata
from pathlib import Path
from typing import Any

from lab.durable import append_line, read_jsonl, replace, write_synced

REPO = Path(__file__).resolve().parents[1]
BLOB_CHARS = 2000
_KEYISH = re.compile(r"\b(sk-[A-Za-z0-9_\-]{16,}|sess-[A-Za-z0-9_\-]{16,})")


def redact(text: str) -> str:
    """`text` with anything that looks like an OpenAI key, and the key in the
    environment itself, replaced."""
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if len(key) >= 8:
        text = text.replace(key, "[REDACTED]")
    return _KEYISH.sub("[REDACTED]", text)


def dumps(record: Any) -> str:
    return redact(json.dumps(record, ensure_ascii=False, default=str))


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def main_checkout() -> Path | None:
    """The main checkout of the repository (where its `.git` is), from this
    checkout or any linked worktree; None when Git cannot say."""
    try:
        out = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=REPO,
                             capture_output=True, text=True, timeout=5)
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip()).parent
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def runs_root() -> Path:
    """`LAB_RUNS`, or `runs/` next to the main checkout's `.git`, so every
    worktree of the repository writes to the same place."""
    env = os.getenv("LAB_RUNS", "").strip()
    if env:
        root = Path(env).expanduser()
        if not root.is_absolute():
            raise SystemExit("use the same absolute LAB_RUNS directory in every worktree")
        return root.resolve()
    main = main_checkout()
    if main is not None:
        return main / "runs"
    if (REPO / ".git").is_file():
        raise SystemExit("cannot locate shared runs from this worktree; check Git or set an absolute LAB_RUNS")
    return REPO / "runs"


def new_run_dir(name: str) -> Path:
    root = runs_root()
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:48] or "run"
    base = f"{datetime.now():%Y%m%d-%H%M%S}-{slug}"
    path, n = root / base, 2
    while True:
        try:
            path.mkdir(parents=True)
            return path
        except FileExistsError:
            path, n = root / f"{base}-{n}", n + 1


def find_run(ref: str) -> Path:
    """A run by its path, its id, or a part of its id that only it has."""
    path = Path(ref).expanduser()
    if (path / "run.json").exists():
        return path.resolve()
    root = runs_root()
    if (root / ref / "run.json").exists():
        return root / ref
    found = sorted(d for d in root.glob(f"*{ref}*") if (d / "run.json").exists()) if root.exists() else []
    if len(found) == 1:
        return found[0]
    if not found:
        raise SystemExit(f"no run matches {ref!r} in {root}")
    raise SystemExit(f"{ref!r} matches {len(found)} runs: " + ", ".join(d.name for d in found[:8]))


def code_state(folder: Path) -> dict:
    """The code a run ran: commit, branch, whether it was dirty; a dirty tree's
    diff against HEAD goes to `code.diff` in `folder`, and untracked files are
    named (their contents are not saved)."""
    def git(*args: str) -> str | None:
        try:
            out = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.SubprocessError):
            return None
        return out.stdout if out.returncode == 0 else None

    commit = git("rev-parse", "HEAD")
    if commit is None:
        return {"commit": None}
    diff = git("diff", "HEAD") or ""
    untracked = [f for f in (git("ls-files", "--others", "--exclude-standard") or "").splitlines() if f]
    if diff:
        write_synced(folder / "code.diff", redact(diff).encode("utf-8"))
    return {"commit": commit.strip(), "branch": (git("rev-parse", "--abbrev-ref", "HEAD") or "").strip(),
            "dirty": bool(diff or untracked), "diff": "code.diff" if diff else None, "untracked": untracked}


def environment() -> dict:
    versions = {}
    for package in ("openai", "pydantic"):
        try:
            versions[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            versions[package] = None
    return {"python": sys.version.split()[0], "platform": platform.platform(), "packages": versions,
            "argv": sys.argv}


class Recorder:
    """Writes one run's folder. Also the engine's `Trace`: `event` records
    the engine's own events with the current step."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.step = 0
        self._events = sum(1 for _ in read_jsonl(root / "events.jsonl"))
        self._calls = sum(1 for _ in read_jsonl(root / "calls.jsonl"))
        (root / "blobs").mkdir(exist_ok=True)

    def manifest(self, manifest: dict) -> None:
        replace(self.root / "run.json", dumps(manifest).encode("utf-8"))

    def event(self, kind: str, **data: Any) -> None:
        self._events += 1
        append_line(self.root / "events.jsonl",
                    dumps({"n": self._events, "step": self.step, "t": now(), "kind": kind, "data": data}))

    def blob(self, text: str) -> str:
        text = redact(text)
        sha = hashlib.sha256(text.encode("utf-8")).hexdigest()[:20]
        path = self.root / "blobs" / f"{sha}.txt"
        if not path.exists():
            write_synced(path, text.encode("utf-8"))
        return sha

    def call(self, record: dict) -> int:
        """Record a model call; messages longer than BLOB_CHARS are stored
        once as blobs and referenced by `blob`."""
        self._calls += 1
        messages = []
        for m in record.get("messages", []):
            content = str(m.get("content", ""))
            messages.append({"role": m.get("role"), "blob": self.blob(content)} if len(content) > BLOB_CHARS
                            else {"role": m.get("role"), "content": content})
        append_line(self.root / "calls.jsonl", dumps({"n": self._calls, **record, "messages": messages}))
        return self._calls

    def state(self, step: int, state: dict) -> None:
        append_line(self.root / "states.jsonl", dumps({"step": step, "state": state}))

    def transcript(self, text: str) -> None:
        with (self.root / "transcript.md").open("a", encoding="utf-8") as f:
            f.write(redact(text))

    def summary(self, summary: dict) -> None:
        replace(self.root / "summary.json", (json.dumps(json.loads(dumps(summary)), indent=2)).encode("utf-8"))


def message_text(run: Path, message: dict) -> str:
    """A recorded message's text, from its blob when it has one."""
    if "blob" in message:
        return (run / "blobs" / f"{message['blob']}.txt").read_text(encoding="utf-8")
    return message.get("content", "")


def player_steps(run: Path, *, through: int | None = None) -> list[dict]:
    """Read just the recorded inputs and outputs, including any public briefing.

    A last input with no output belongs to an unfinished step. A gap inside
    the log could hide an input and make a player look silent.
    """
    steps = []
    typed = []
    for n, e in enumerate(read_jsonl(run / "events.jsonl"), 1):
        if through is not None and len(steps) >= through:
            break
        if e.get("n") != n:
            raise SystemExit(f"{run.name}: gap in recorded events at event {n}")
        if e["kind"] not in ("input", "output"):
            continue
        if e["step"] != len(steps) + 1:
            raise SystemExit(f"{run.name}: expected input or output for step {len(steps) + 1}, got {e['step']}")
        if e["kind"] == "input":
            typed.extend(e["data"]["texts"])
        else:
            steps.append({"step": e["step"], "typed": typed, "text": e["data"]["text"]})
            typed = []
    # A missing final output leaves no later event number to reveal the gap.
    summary = run / "summary.json"
    if summary.is_file():
        done = json.loads(summary.read_text()).get("steps", 0)
        if len(steps) < (done if through is None else min(through, done)):
            raise SystemExit(f"{run.name}: missing recorded output at step {len(steps) + 1}")
    return steps


def render_step(step: int, typed: list[str], text: str) -> str:
    lines = "".join(f"> **Player:** {t}\n\n" for t in typed)
    return f"## Step {step}\n\n{lines}{text.strip()}\n"


def player_view(run: Path) -> str:
    """The story for a reader or judge, without the experiment header."""
    steps = player_steps(run)
    if not steps:
        raise SystemExit(f"{run.name}: no recorded story to read")
    return "\n".join(render_step(**s) for s in steps)

"""Local notices of ongoing investigations, shared by the lab's worktrees."""

import json
import uuid
from datetime import UTC, datetime, timedelta

from lab.durable import locked, replace
from lab.record import REPO, redact, runs_root


def registry(*, start=None, renew=None, finish=None) -> dict:
    """Publish a change and return the same snapshot, including concurrent predecessors."""
    path = runs_root() / "registry.json"
    # Lock a stable sibling because replace() changes the data file's inode.
    with locked(path.with_suffix(".lock")):
        entries = json.loads(path.read_bytes()) if path.exists() else {}
        now = datetime.now(UTC)
        stamp = now.isoformat(timespec="seconds")
        result = {}
        if start:
            key = uuid.uuid4().hex[:12]
            while key in entries:
                key = uuid.uuid4().hex[:12]
            question, why = start
            entries[key] = dict(worktree=redact(REPO.name), question=redact(question), why=redact(why), updated=stamp)
            result["registered"] = key
        elif renew is not None or finish is not None:
            key = renew if renew is not None else finish
            if key not in entries:
                raise SystemExit("unknown investigation ID")
            if finish is not None:
                del entries[key]
            else:
                entries[key]["updated"] = stamp

        if start or renew is not None or finish is not None:
            replace(path, json.dumps(entries).encode())

        for entry in entries.values():
            age = now - datetime.fromisoformat(entry["updated"])
            entry["status"] = "stale" if age >= timedelta(days=1) else "active"
        return {**result, "investigations": entries}

import json
import shutil
import subprocess
import sys
from datetime import UTC, datetime, timedelta

import pytest

from lab import record
from lab.registry import registry


def test_interrupted_session(runs):
    result = registry(start=("question", "sk-test-0123456789abcdefghijklmnop"))
    key = result["registered"]
    path = runs / "registry.json"
    entries = json.loads(path.read_bytes())
    assert entries[key]["why"] == result["investigations"][key]["why"] == "[REDACTED]"
    entries[key]["updated"] = (datetime.now(UTC) - timedelta(days=2)).isoformat()
    path.write_text(json.dumps(entries))
    assert registry()["investigations"][key]["status"] == "stale"
    assert registry(renew=key)["investigations"][key]["status"] == "active"
    assert registry(finish=key)["investigations"] == {}
    with pytest.raises(SystemExit):
        registry(renew=key)


def test_concurrent_worktrees(tmp_path, monkeypatch):
    monkeypatch.delenv("LAB_RUNS", raising=False)
    main = tmp_path / "main"
    other = tmp_path / "other"
    main.mkdir()

    def git(*args):
        subprocess.run(["git", *args], cwd=main, check=True)

    (main / "lab").mkdir()
    for module in ("__init__", "record", "durable", "registry"):
        shutil.copy(record.REPO / "lab" / f"{module}.py", main / "lab")
    git("init", "-q")
    git("add", "lab")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
        "commit", "-qm", "fixture")
    git("worktree", "add", "--detach", str(other))

    # Release independent processes together after imports.
    script = """
import json
from lab.registry import registry
print("ready", flush=True)
input()
print(json.dumps(registry(start=("same question", "independent check"))))
"""
    workers = [
        subprocess.Popen([sys.executable, "-c", script], cwd=root, text=True,
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        for root in [main, other] * 4
    ]
    for worker in workers:
        assert worker.stdout.readline().strip() == "ready"
    for worker in workers:
        print("go", file=worker.stdin, flush=True)
    snapshots = [json.loads(worker.communicate(timeout=15)[0]) for worker in workers]
    assert sorted(len(s["investigations"]) for s in snapshots) == list(range(1, len(workers) + 1))
    monkeypatch.setattr(record, "REPO", other)
    entries = registry()["investigations"]
    assert set(entries) == {s["registered"] for s in snapshots}
    assert {e["worktree"] for e in entries.values()} == {"main", "other"}


def test_failed_discovery_does_not_open_private_registry(tmp_path, monkeypatch):
    import pytest

    monkeypatch.setattr(record, "REPO", tmp_path)
    (tmp_path / ".git").write_text("gitdir: missing")
    monkeypatch.delenv("LAB_RUNS", raising=False)
    with pytest.raises(SystemExit, match="shared runs"):
        registry()
    monkeypatch.setenv("LAB_RUNS", "relative")
    with pytest.raises(SystemExit, match="absolute"):
        registry()
    assert not (tmp_path / "runs").exists()

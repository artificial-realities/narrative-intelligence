"""A replay with the same code reproduces the run exactly; a fork goes
live where it is told; a changed prompt shows where it diverged."""

from __future__ import annotations

import asyncio
import json

from lab.durable import read_jsonl
from lab.run import run

from conftest import FakeTransport


def outputs(folder):
    return [e["data"]["text"] for e in read_jsonl(folder / "events.jsonl") if e["kind"] == "output"]


def states(folder):
    return [s["state"] for s in read_jsonl(folder / "states.jsonl")]


def summary(folder):
    return json.loads((folder / "summary.json").read_text())


def test_replay_reproduces_and_fork_goes_live(runs, config):
    c = config()
    live = asyncio.run(run(c, transport=FakeTransport(), quiet=True))
    s = summary(live)
    assert s["stop"] == "done" and s["steps"] == 6 and s["usd"] > 0
    assert any(e["kind"] == "input" for e in read_jsonl(live / "events.jsonl"))
    assert {k.split("/")[1] for k in (c["key"] for c in read_jsonl(live / "calls.jsonl"))} == \
        {"genesis", "writer", "editor", "player"}

    never = FakeTransport()
    replay = asyncio.run(run(c, kind="replay", parent=live, transport=never, quiet=True))
    assert never.calls == []
    assert outputs(replay) == outputs(live) and states(replay) == states(live)
    assert summary(replay)["divergence"] is None and summary(replay)["usd"] == 0

    fresh = FakeTransport()
    fork = asyncio.run(run(c, kind="fork", parent=live, live_from=4, transport=fresh, quiet=True))
    calls = read_jsonl(fork / "calls.jsonl")
    assert all("replayed_from" in x for x in calls if x["step"] < 4)
    assert all("replayed_from" not in x for x in calls if x["step"] >= 4) and fresh.calls
    assert outputs(fork)[:3] == outputs(live)[:3]


def test_changed_prompt_shows_divergence(runs, config, monkeypatch):
    c = config(player={"kind": "script", "script": {2: "ask Bo about the fog"}})
    live = asyncio.run(run(c, transport=FakeTransport(), quiet=True))
    import engine.baseline.writer as writer
    original = writer.prompt
    monkeypatch.setattr(writer, "prompt", lambda name, **v: original(name, **v) + ("\nChanged." if v.get("step") == 3 else ""))
    replay = asyncio.run(run(c, kind="replay", parent=live, transport=FakeTransport(), quiet=True))
    d = summary(replay)["divergence"]
    assert d is not None and d["key"] == "3/writer/1"


def test_replay_stops_when_the_recording_runs_out(runs, config):
    live = asyncio.run(run(config(steps=3), transport=FakeTransport(), quiet=True))
    longer = asyncio.run(run(config(steps=5), kind="replay", parent=live, transport=FakeTransport(), quiet=True))
    assert summary(longer)["stop"].startswith("halted") and summary(longer)["steps"] == 3


def test_only_free_replay_can_ignore_shared_ledger(runs, config):
    import pytest

    from lab.budget import Ledger
    from lab.run import ledger_path

    source = asyncio.run(run(config(steps=1), transport=FakeTransport(), quiet=True))
    assert Ledger(ledger_path("offline")).status()["spent"] > 0
    never = FakeTransport()
    for name in ("", "missing", "../other"):
        c = config(steps=1, ledger=name)
        with pytest.raises(SystemExit):
            asyncio.run(run(c, transport=never, quiet=True))
        replay = asyncio.run(run(c, kind="replay", parent=source, transport=never, quiet=True))
        assert summary(replay)["stop"] == "done"
    with pytest.raises(ValueError):
        asyncio.run(run(c, kind="replay", parent=source, live_from=0, transport=never, quiet=True))
    assert never.calls == []


def test_paid_cli_never_inherits_parent_ledger(runs, config, monkeypatch):
    import pytest

    from lab import __main__ as cli

    source = asyncio.run(run(config(steps=1), transport=FakeTransport(), quiet=True))
    monkeypatch.setattr(cli, "load_dotenv", lambda *_: None)
    selected = []

    async def capture(c, **kwargs):
        selected.append((kwargs["kind"], c.ledger))

    monkeypatch.setattr("lab.run.run", capture)
    for args in (["rerun", source.name], ["replay", source.name, "--live-from", "1"]):
        monkeypatch.setattr("sys.argv", ["lab", *args])
        with pytest.raises(SystemExit):
            cli.main()
        monkeypatch.setattr("sys.argv", ["lab", *args, "--ledger", "current"])
        cli.main()
    assert selected == [("rerun", "current"), ("fork", "current")]


def test_cancelled_call_is_charged_but_never_replayed_as_a_reply(runs, config):
    import pytest

    from lab.checks import check
    from lab.llm import Recording

    async def cancelled(*args):
        raise asyncio.CancelledError

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(run(config(), transport=cancelled, quiet=True))
    folder = next(runs.glob("*/summary.json")).parent
    s = summary(folder)
    assert s["stop"] == "interrupted" and s["steps"] == 0
    assert s["usd"] == pytest.approx(s["budget"][1]["spent"], abs=1e-6)
    assert s["usd"] > 0 and check(folder)["calls"]["interrupted"] == 1
    assert not Recording.load(folder).calls


def test_concurrent_run_directories(runs, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from datetime import datetime

    from lab.record import Recorder, find_run, new_run_dir

    class Frozen(datetime):
        @classmethod
        def now(cls):
            return cls(2026, 12, 13)

    monkeypatch.setattr("lab.record.datetime", Frozen)
    with ThreadPoolExecutor(8) as pool:
        paths = list(pool.map(new_run_dir, ["same"] * 32))
    assert len(set(paths)) == 32 and all(p.is_dir() for p in paths)
    for path in paths:
        Recorder(path).manifest({"id": path.name})
    assert all(find_run(path.name) == path for path in paths)


def test_archive_ties_have_a_stable_prompt_order():
    from engine.baseline.context import coming_back, format_memory
    from engine.baseline.history import History, Summary
    from engine.baseline.world import Entity, WorldModel

    names = ["ridge", "mule", "city", "saddle", "valley", "brook"]
    world = WorldModel(entities={n: Entity(id=n, name=n, kind="thing") for n in names})
    history = History([
        Summary(first=1, last=2, text="Packing.", entities=names[:-1]),
        Summary(first=3, last=4, text="Crossing.", entities=["brook"]),
    ])
    back = coming_back(world, history, set(names), shown=0)
    assert back == ["brook", "city", "mule", "ridge", "saddle", "valley"]
    past = format_memory(world, history, back, recent=0, caps=(0, 2))
    assert "`city`, `mule`, `ridge`, `saddle`, `valley` were last part" in past

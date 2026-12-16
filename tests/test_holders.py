"""The holders version offline: the World names secrets and their tellers
after its plan, first steps join the agendas, the timer reads what the
player saw and sends a teller only when nothing came out and nobody
arrived, rest skips the clock, the World carries the ledger, and a replay
reproduces the run."""

from __future__ import annotations

import asyncio
import json

from engine.holders.engine import Holders, Settings
from lab.durable import read_jsonl
from lab.record import message_text
from lab.run import run

from conftest import role
from test_living import LivingTransport, events

SECRETS = {"secrets": [
    {"truth": 1, "about": "The well is dry.", "holders": ["cy"], "teller": "cy", "why": "She is tired of lying.",
     "cost": "Her inn's custom.", "holding_back": "Fear of the guild.",
     "first": {"at": 0, "where": "inn", "what": "Cy writes a note she does not send.", "unless": ""}},
    {"truth": 1, "about": "Twice.", "holders": ["cy"], "teller": "cy", "why": "x", "cost": "x", "holding_back": "x",
     "first": {"at": 60, "where": "inn", "what": "x", "unless": ""}},
    {"truth": 9, "about": "No such truth.", "holders": ["cy"], "teller": "cy", "why": "x", "cost": "x",
     "holding_back": "x", "first": {"at": 60, "where": "inn", "what": "x", "unless": ""}},
]}


class HoldersTransport(LivingTransport):
    """The living replies, a secrets list (one good, one twice, one with no
    truth), beats that ask for `rest` at step 3, and a Reader that sees
    nothing come out until `reveal_at`."""

    def __init__(self, reveal_at: int = 99) -> None:
        super().__init__()
        self.reveal_at, self.readings = reveal_at, 0

    async def __call__(self, model, messages, schema, role):
        title = (schema or {}).get("title")
        if title == "RestingBeat":
            reply = await super().__call__(model, messages, {"title": "TimedBeat"}, role)
            data = json.loads(reply["text"])
            data["rest"] = 300 if self.writes == 3 else 0
            return {**reply, "text": json.dumps(data)}
        if title not in ("Secrets", "Reading"):
            return await super().__call__(model, messages, schema, role)
        self.calls.append((model, messages))
        if title == "Secrets":
            data = SECRETS
        else:
            self.readings += 1
            step = int(messages[1]["content"].split("### Step ")[-1].split("\n")[0])
            knows = "part" if step >= self.reveal_at else "nothing"
            data = {"secrets": [{"secret": 1, "knows": knows, "step": step if knows != "nothing" else 0}]}
        return {"text": json.dumps(data), "finish_reason": "stop", "refusal": "", "served_model": model, "id": "x",
                "usage": {"input": 1000, "cached": 200, "output": 300, "reasoning": 100}}


def holders(config, settings=None, **over):
    return config(engine="holders", engine_settings=settings or {}, player={"kind": "none"},
                  roles={r: role("fake") for r in ("genesis", "writer", "editor", "world", "reader")}, **over)


def test_secrets_are_chosen_after_the_plan_and_first_steps_join_the_agendas(runs, config):
    folder = asyncio.run(run(holders(config, {"press_after": 0}, steps=1), transport=HoldersTransport(), quiet=True))
    chosen = events(folder, "secrets")[0]
    assert [s["truth"] for s in chosen["secrets"]] == [1]
    assert any("named twice" in r for r in chosen["refused"]) and any("no such truth" in r for r in chosen["refused"])
    calls = [c for c in read_jsonl(folder / "calls.jsonl") if c["role"] == "world"]
    assert "Choose the secrets" in message_text(folder, calls[1]["messages"][1])
    state = read_jsonl(folder / "states.jsonl")[-1]["state"]
    cy = next(a for a in state["offscreen"]["agendas"] if a["who"] == "cy")
    assert any(s["what"] == "Cy writes a note she does not send." and s["at"] >= 1 for s in cy["steps"]) or any(
        "note" in e["what"] for e in state["offscreen"]["chronicle"])


def test_the_world_carries_the_ledger_and_the_writer_its_sections(runs, config):
    folder = asyncio.run(run(holders(config, steps=2), transport=HoldersTransport(), quiet=True))
    world_calls = [c for c in read_jsonl(folder / "calls.jsonl") if c["role"] == "world"]
    plan = message_text(folder, world_calls[0]["messages"][0])
    assert "**Fronts.**" in plan and "# Secrets that want out" not in plan
    later = message_text(folder, world_calls[-1]["messages"][0])
    assert "# Secrets that want out" in later and "teller `cy`" in later and "The player knows: nothing." in later
    writer = [c for c in read_jsonl(folder / "calls.jsonl") if c["role"] == "writer"]
    system = message_text(folder, writer[0]["messages"][0])
    assert "# People who want something out" in system and "# Rest" in system


def test_the_timer_reads_and_presses_only_when_nothing_came(runs, config):
    t = HoldersTransport()
    folder = asyncio.run(run(holders(config, {"press_after": 3}, steps=8), transport=t, quiet=True))
    presses = [p for p in events(folder, "press") if p["done"]]
    assert presses, "no teller was sent"
    assert presses[0]["teller"] == "cy" and "sets out to find" in presses[0]["step"]["what"] or \
        "turns to" in presses[0]["step"]["what"]
    reader = [c for c in read_jsonl(folder / "calls.jsonl") if c["role"] == "reader"]
    seen = message_text(folder, reader[0]["messages"][1])
    assert "### Step 1" in seen and "1. The ferry leaks." in seen

    quiet = HoldersTransport(reveal_at=1)
    folder = asyncio.run(run(holders(config, {"press_after": 3}, steps=8), transport=quiet, quiet=True))
    assert quiet.readings >= 1 and not [p for p in events(folder, "press") if p["done"]]


def test_rest_skips_the_clock_and_the_writer_is_told(runs, config):
    folder = asyncio.run(run(holders(config, {"press_after": 0}, steps=5), transport=HoldersTransport(), quiet=True))
    rest = events(folder, "rest")
    assert len(rest) == 1 and rest[0]["skipped"] == 300
    writer = [c for c in read_jsonl(folder / "calls.jsonl") if c["role"] == "writer"]
    assert "**The story has skipped ahead** 5 h" in message_text(folder, writer[3]["messages"][1])


def test_switched_off_there_is_no_ledger_and_no_rest(runs, config):
    t = HoldersTransport()
    folder = asyncio.run(run(holders(config, {"secrets": False, "rest": False}, steps=3), transport=t, quiet=True))
    assert not events(folder, "secrets") and not events(folder, "rest")
    assert not [c for c in read_jsonl(folder / "calls.jsonl") if c["role"] == "reader"]
    assert Holders("", Settings(), None).settings.press_after == 5


def test_replay_reproduces_a_holders_run(runs, config):
    c = holders(config, {"press_after": 3}, steps=8)
    live = asyncio.run(run(c, transport=HoldersTransport(), quiet=True))
    never = HoldersTransport()
    replay = asyncio.run(run(c, kind="replay", parent=live, transport=never, quiet=True))
    assert never.calls == []
    assert ([s["state"] for s in read_jsonl(replay / "states.jsonl")]
            == [s["state"] for s in read_jsonl(live / "states.jsonl")])


def test_no_second_teller_until_the_first_arrives(runs, config):
    folder = asyncio.run(run(holders(config, {"press_after": 2, "most_presses": 5}, steps=9),
                             transport=HoldersTransport(), quiet=True))
    steps = [p["step"] for p in read_jsonl(folder / "events.jsonl") if p["kind"] == "press" and p["data"]["done"]]
    # Cy never reaches the scene in these beats: after the first press, the next waits twice press_after.
    assert steps and all(b - a >= 4 for a, b in zip(steps, steps[1:]))

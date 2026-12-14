"""The continuity audit: the ledger is kept by code, flags are checked,
plants are counted, and survival pools audits."""

from __future__ import annotations

import asyncio
import json
import re

import pytest

from lab.audit import Plant, audit, ledger_text, probe, steps_of, survival, survival_report
from lab.config import AuditConfig
from lab.durable import read_jsonl
from lab.run import run

from conftest import PRICE, FakeTransport, role


class Readers:
    """An auditor that records one entry per step, closes entry 1 at step 2,
    flags the planted words, and flags 'number 4' at step 4 (a false alarm);
    a verifier that confirms only the planted one."""

    async def __call__(self, model, messages, schema, cfg):
        user = messages[1]["content"]
        if schema["title"] == "Reading":
            new = user.split("## New step")[1]
            n = int(re.search(r"### Step (\d+)", new).group(1))
            conflicts = []
            if "two weeks" in new:
                conflicts.append({"kind": "time", "entries": [1], "steps": [], "quote": "Bo grunts for two weeks",
                                  "why": "it was a moment"})
            if n == 4:
                conflicts.append({"kind": "fact", "entries": [], "steps": [3], "quote": "number 4", "why": "?"})
            data = {"clock": f"moment {n}", "conflicts": conflicts,
                    "changes": [{"entry": 1, "becomes": "changed", "how": "moved"}] if n == 2 else [],
                    "entries": [{"kind": "state", "text": f"note {n}"}]}
        else:
            planted = "two weeks" in user.split("## The flag")[1]
            data = {"reasoning": "r", "verdict": "contradiction" if planted else "misread",
                    "severity": "noticeable" if planted else "subtle"}
        return {"text": json.dumps(data), "finish_reason": "stop", "refusal": "", "usage": {"input": 10, "output": 10}}


class PlantedReaders(Readers):
    """The same readers on a run whose step 3 says what the plant says."""

    def __init__(self, plant):
        self.plant = plant

    async def __call__(self, model, messages, schema, cfg):
        messages = [{**m, "content": m["content"].replace(self.plant.find, self.plant.replace)} for m in messages]
        return await super().__call__(model, messages, schema, cfg)


def audit_config() -> AuditConfig:
    return AuditConfig(roles={"auditor": role("fake"), "verifier": role("fake")}, prices={"fake": PRICE},
                       budget_usd=1.0, ledger="offline")


def test_audit_keeps_ledger_and_finds_plant(runs, config):
    played = asyncio.run(run(config(), transport=FakeTransport(), quiet=True))
    text3 = next(s["text"] for s in steps_of(played) if s["step"] == 3)
    find = re.search(r"\d+th time", text3).group(0)
    plant = Plant(step=3, find=find, replace="two weeks", contradicts="a moment")
    folder = asyncio.run(audit(audit_config(), played, transport=Readers(), quiet=True))
    s = json.loads((folder / "summary.json").read_text())
    assert s["stop"] == "done" and s["steps"] == 6
    assert s["first contradiction"]["any"] is None and s["flags"]["misread"] == 1

    missed = Plant(step=5, find=find.replace("3", "5"), replace="five days")
    probed = asyncio.run(probe(audit_config(), folder, [plant, missed], transport=Readers(), quiet=True))
    p = json.loads((probed / "summary.json").read_text())
    assert [x["result"] for x in p["plants"]] == ["found", "missed"] and p["recall"]["found"] == 1

    planted = asyncio.run(audit(audit_config(), played, transport=PlantedReaders(plant), quiet=True))
    s = json.loads((planted / "summary.json").read_text())
    assert s["first contradiction"]["any"] == 3 and s["first contradiction"]["time"] == 3
    assert s["first contradiction"]["fact"] is None and s["flags"]["contradiction"] == 1
    assert "1 of 2 broke; 50% clean" in survival_report([planted, folder])

    states = {r["step"]: r["state"] for r in read_jsonl(folder / "states.jsonl")}
    assert states[2]["ledger"][0]["closed"]["step"] == 2 and len(states[6]["ledger"]) == 6
    assert "[1]" not in ledger_text(states[6]["ledger"], 20) and "[6]" in ledger_text(states[6]["ledger"], 20)


def test_plant_must_match_once(runs, config):
    played = asyncio.run(run(config(steps=2), transport=FakeTransport(), quiet=True))
    with pytest.raises(SystemExit):
        steps_of(played, [Plant(step=2, find="no such words", replace="x")])


def test_survival_is_kaplan_meier():
    rows = survival([(3, 6), (None, 6), (5, 10), (None, 4)])
    assert rows == [{"step": 3, "at risk": 4, "broke": 1, "clean": 0.75},
                    {"step": 5, "at risk": 2, "broke": 1, "clean": 0.375}]


@pytest.mark.parametrize(("fail_on", "checked"), [("Reading", 0), ("Verdict", 3)])
def test_failed_readers_never_count_as_clean(runs, config, fail_on, checked):
    async def unreliable(model, messages, schema, cfg):
        if schema["title"] == fail_on:
            return {"text": "incomplete"}
        return await Readers()(model, messages, schema, cfg)

    played = asyncio.run(run(config(), transport=FakeTransport(), quiet=True))
    folder = asyncio.run(audit(audit_config(), played, transport=unreliable, quiet=True))
    summary = json.loads((folder / "summary.json").read_text())
    assert summary["steps"] == checked and summary["stop"].startswith("incomplete")
    if not checked:
        with pytest.raises(SystemExit, match="contiguous"):
            survival_report([folder])
    else:
        assert "stopped after 3 checked" in survival_report([folder])
        with pytest.raises(SystemExit, match="outside"):
            asyncio.run(probe(audit_config(), folder, [Plant(step=4, find="x", replace="y")], transport=Readers()))


def test_missing_historical_reading_and_failed_control(runs, config):
    async def failed(*args):
        return {"text": "invalid"}

    played = asyncio.run(run(config(), transport=FakeTransport(), quiet=True))
    folder = asyncio.run(audit(audit_config(), played, transport=Readers(), quiet=True))
    control = Plant(step=4, find="number 4", replace="count 4", control=True)
    result = asyncio.run(probe(audit_config(), folder, [control, control], transport=failed, quiet=True))
    counts = json.loads((result / "summary.json").read_text())["recall"]
    assert counts["failed"] == counts["not attempted"] == 1 and counts["controls"] == 0
    states = folder / "states.jsonl"
    states.write_bytes(states.read_bytes().split(b"\n", 1)[1])
    with pytest.raises(SystemExit, match="contiguous"):
        survival_report([folder])

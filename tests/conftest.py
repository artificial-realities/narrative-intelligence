"""Offline fixtures: a fake transport that answers each schema with a valid
reply, and run configs that use it. No test makes a network call."""

from __future__ import annotations

import json

import pytest

from lab.budget import Ledger
from lab.config import RunConfig
from lab.llm import TransportError

GENESIS = {
    "briefing": "You are Ada, who runs the ferry.", "tone": "quiet, wry", "truths": ["The ferry leaks."],
    "places": [{"handle": "dock", "name": "the dock", "look": "wet planks", "about": "The ferry dock; the inn is two minutes away."},
               {"handle": "inn", "name": "the inn", "look": "low beams", "about": "The inn by the dock."}],
    "protagonist": {"handle": "ada", "name": "Ada", "look": "oilskin coat", "personality": "Calm.", "voice": "low",
                    "state": "on the dock", "place": "dock"},
    "characters": [{"handle": "bo", "name": "Bo", "look": "an old man in a cap", "personality": "Gruff.",
                    "voice": "rasp", "state": "mending a net", "place": "dock"}],
    "things": [{"handle": "ferry", "name": "the ferry", "look": "rusty", "state": "moored", "place": "dock",
                "about": "Ada's ferry."}],
    "opening_place": "dock", "in_opening": ["bo", "ferry"], "opening": "Ada stands on the dock; Bo mends a net.",
}

EDITOR = {
    "summary": "Bo grunted.", "checkpoint": None, "story_so_far": "", "since_checkpoint": "Bo grunted.",
    "notebook": {"characters": [{"entity": "bo", "personality": "", "because": "", "lately": "grunting"}],
                 "alive": "Bo's silence", "seeds": [], "world_moves": "Bo goes home.", "intentions": "calm"},
    "player": {"readings": [], "lately": "", "unknown": "everything"}, "marks": [], "rationale": "r",
}


def beat(n: int, spoke: bool) -> dict:
    move = [{"op": "update", "entity": "ada", "name": "", "kind": "character", "look": "", "personality": "",
             "voice": "", "state": "in the inn", "location": "inn", "present": None}] if n == 3 else []
    return {"ruling": {"attempt": "", "verdict": "nothing attempted", "because": "", "waits_for_player": True},
            "intent": f"beat {n}", "ends_on": "Ada waits.", "input": "absorbed" if spoke else "none",
            "input_reason": "she does it" if spoke else "", "owed": [],
            "moments": [{"action": f"Bo grunts for the {n}th time.",
                         "dialogue": [{"speaker": "bo", "line": f"Hm, number {n}.", "delivery": "low"}],
                         "in_scene": ["ada", "bo"], "ops": move}]}


class FakeTransport:
    """Answers by schema title. `fail` is a list of TransportErrors raised
    first, one per call."""

    def __init__(self, fail: list[TransportError] | None = None) -> None:
        self.fail = list(fail or [])
        self.calls: list[tuple[str, list[dict]]] = []
        self.writes = 0

    async def __call__(self, model, messages, schema, role):
        self.calls.append((model, messages))
        if self.fail:
            raise self.fail.pop(0)
        title = (schema or {}).get("title")
        if title == "Genesis":
            data = GENESIS
        elif title in ("Beat", "ReasonedBeat"):
            self.writes += 1
            data = beat(self.writes, "## The player\nNo player input" not in messages[1]["content"])
            if title == "ReasonedBeat":
                data = {**data, "choices": [{"who": "bo", "options": "mend or rest", "aware": "the net is torn",
                                             "unaware": "the ferry leaks", "chooses": "mend, for the net"}]}
        elif title == "EditorUpdate":
            data = EDITOR
        elif title == "Turn":
            data = {"thinking": "curious", "input": "ask Bo about the fog" if len(self.calls) % 2 else ""}
        else:
            data = {"answers": []}
        text = json.dumps(data)
        return {"text": text, "finish_reason": "stop", "refusal": "", "served_model": model, "id": "x",
                "usage": {"input": 1000, "cached": 200, "output": 300, "reasoning": 100}}


def role(model: str, max_out: int = 2000) -> dict:
    return {"model": model, "why": "test", "max_output_tokens": max_out, "retries": 2}


PRICE = {"input": 1.0, "cached_input": 0.1, "output": 10.0, "source": "test", "checked": "2026-12-12"}


@pytest.fixture
def runs(tmp_path, monkeypatch):
    async def instant(attempt):
        pass
    monkeypatch.setattr("lab.llm.backoff", instant)
    monkeypatch.setenv("LAB_RUNS", str(tmp_path / "runs"))
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-0123456789abcdefghijklmnop")
    Ledger(tmp_path / "runs" / "ledgers" / "offline.jsonl", 100)
    return tmp_path / "runs"


@pytest.fixture
def config():
    def make(**over) -> RunConfig:
        data = {"ledger": "offline", "name": "test", "engine": "baseline", "seed": "A ferry pilot on a foggy coast.", "steps": 6,
                "roles": {r: role("fake") for r in ("genesis", "writer", "editor", "player")},
                "prices": {"fake": PRICE}, "budget_usd": 5.0,
                "player": {"kind": "persona", "persona": "a curious player"}}
        data.update(over)
        return RunConfig(**data)
    return make

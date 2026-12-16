"""Offline. Vary the first edit, stop at the next prompt. See handover.md."""

from __future__ import annotations

import asyncio
import difflib
import json
import random

from compare import PILOT, series

from engine.baseline.history import RECORD, History
from engine.baseline.player import PlayerMemory
from engine.baseline.world import WorldModel
from engine.interface import Context
from engine.living.engine import Living, Settings
from engine.living.world import Offscreen
from engine.relay.listener import Review, apply
from lab.durable import read_jsonl
from lab.record import find_run, message_text, player_steps


class NextPrompt(Exception):
    """No model or reply. Stop before sending anything."""


class Capture:
    async def call(self, role, messages, schema=None, *, key=""):
        raise NextPrompt(role, messages)

    def event(self, kind, **data):
        raise AssertionError(f"Unexpected event before first call: {kind}")


async def probe(config, state, inputs, review, asked, *, cite_lines=False):
    # Living does exactly the step following the Listener's edit.
    settings = Settings(**{k: v for k, v in config["engine_settings"].items() if k != "first_scene"})
    capture = Capture()
    eng = Living(config["seed"], settings, Context(capture, capture, random.Random(config["rng_seed"])))
    eng.world = WorldModel(**state["world"])
    eng.off = Offscreen(**state["offscreen"])
    eng.memory = PlayerMemory(records=state["player"])
    eng.history = History([RECORD.validate_python(r) for r in state["history"]])
    assert eng.state() == state
    applied, refused = apply(eng.world, eng.off, review, cite_lines=cite_lines)
    due = eng.off.label(eng.off.next_due())
    try:
        await eng.step(inputs)
    except NextPrompt as prompt:
        role, messages = prompt.args
        moved = eng._elapse(asked) if role == "writer" else None
        return (role, messages), due, applied, refused, moved
    raise AssertionError("Expected a prompt")


async def check(code, name, shared):
    path = find_run(name)
    config = json.loads((path / "run.json").read_text())["config"]
    state = read_jsonl(path / "states.jsonl")[shared - 1]["state"]
    inputs = player_steps(path)[shared]["typed"]
    events = [e for e in read_jsonl(path / "events.jsonl") if e["step"] == shared + 1]
    relay = next(e["data"] for e in events if e["kind"] == "relay")
    asked = next(e["data"]["asked"] for e in events if e["kind"] == "clock")
    listener, recorded, *_ = [c for c in read_jsonl(path / "calls.jsonl")
                              if c["step"] == shared + 1 and c["role"] != "player"]
    assert listener["role"] == "listener"
    expected = recorded["role"], [{"role": m["role"], "content": message_text(path, m)}
                                  for m in recorded["messages"]]
    original = Review.model_validate_json(listener["reply"]["text"])
    control, before, *_ = await probe(config, state, inputs, Review(edits=[]), asked)
    if code != "pilot":
        # Compare the no-edit control to the actual other play. Simulated
        # players may have typed different things by this point.
        suffix = name.partition("-hands-")[2].replace("-relay", "-living")
        other = next(find_run(n) for n, _ in series().values() if n.endswith("-hands-" + suffix))
        live = next(c for c in read_jsonl(other / "calls.jsonl")
                    if c["step"] == shared + 1 and c["role"] != "player")
        for key in ("role", "settings", "model", "schema", "schema_blob"):
            assert live[key] == recorded[key]
        match = control[1] == [{"role": m["role"], "content": message_text(other, m)} for m in live["messages"]]
        print(code, "without edit matches living:", match)
    variants = {"recorded": original}
    if code == "08":
        for who, line in (("Iven", "I will."), ("Mara", "Go, then.")):
            copy = original.model_copy(deep=True)
            copy.edits[0].evidence = line
            variants[who] = copy
    for label, review in variants.items():
        result, after, edits, refused, moved = await probe(config, state, inputs, review, asked)
        if label == "recorded":
            assert result == expected and (edits, refused) == (relay["applied"], relay["refused"])
        else:
            # Added after the original probe. Hand-supply the line labels
            # for the same two speakers in the optional citation mode.
            cited = review.model_copy(deep=True)
            cited.edits[0].evidence = {"Iven": "L4", "Mara": "L3"}[label]
            trial = await probe(config, state, inputs, cited, asked, cite_lines=True)
            assert trial == (result, after, edits, refused, moved)
        print(code, label, before, "->", after, result[0], "changed" if control != result else "unchanged",
              f"{len(edits)} applied", refused, f"clock for {asked}: {moved}" if code == "08" else "")
        if control != result:
            assert control[0] == result[0] and control[1][0] == result[1][0]
            old, new = (p[1][1]["content"].splitlines() for p in (control, result))
            for line in difflib.unified_diff(old, new, n=0, lineterm=""):
                if line.startswith(("-", "+")) and not line.startswith(("--- ", "+++ ")):
                    print(" ", line)
    return listener["prompt_sha"]


async def main():
    await check("pilot", PILOT, 23)
    hashes = {c: await check(c, name, n) for c, (name, n) in series().items() if "-relay" in name}
    for a, b in (("04", "12"), ("09", "11")):
        print(a, b, "same Listener prompt:", hashes[a] == hashes[b])


if __name__ == "__main__":
    asyncio.run(main())

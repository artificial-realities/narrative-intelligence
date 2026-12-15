"""Can two histories agree on the time but disagree on whether a report is due?

Offline. Modify copies of the recorded replies in memory, replay through
the baseline, and ask about the end of step 20. No live role or judge.
"""

import asyncio
import json
import random
import re

from engine.baseline import create
from engine.interface import Context
from lab.config import RunConfig
from lab.durable import read_jsonl
from lab.llm import Client, Recording
from lab.record import find_run, message_text, player_steps

RUN = "20261213-203758-empty-chair-waiting-lighthouse"
TARGETS = ("20/editor/1", "21/writer/1")
NOTE = "The first check showing fog ended at hour {}."
INTERVAL = 48


class Trace:
    def __init__(self):
        self.prompts = {}

    def event(self, *args, **kwargs):
        pass

    def blob(self, text):
        pass

    def call(self, row):
        assert row["key"] not in self.prompts and "replayed_from" in row
        self.prompts[row["key"]] = row["messages"]


def change(recording, long_step, variant):
    """Swap the lengths of steps 5 and 6 inside a single Editor interval."""
    hour = 0
    date = None
    for call in recording.calls.values():
        n = call["step"]
        if call["role"] == "writer" and n > 1:
            payload = json.loads(call["reply"]["text"])
            moment, = payload["moments"]
            assert moment["action"].count("A few hours pass") == 1
            length = 4 if n in (long_step, 7, 8) else 3
            word = {3: "Three", 4: "Four"}[length]
            moment["action"] = moment["action"].replace("A few hours pass", f"{word} hours pass")
            hour += length
            if n == 5:
                date = NOTE.format(hour)
        elif call["role"] == "editor" and n >= 6 and variant != "fixed":
            assert date is not None
            payload = json.loads(call["reply"]["text"])
            if n == 6:
                payload["summary"] += " " + date
            if variant == "kept":
                payload["notebook"]["seeds"].append({"seed": date, "potential": "The fog persists."})
        else:
            continue
        call["reply"]["text"] = json.dumps(payload, ensure_ascii=False)


async def replay(run, cfg, steps, long_step=None, variant="fixed"):
    recording = Recording.load(run)
    if long_step is not None:
        change(recording, long_step, variant)
    trace = Trace()
    client = Client(roles=cfg.roles, prices=cfg.prices, budget=None, recorder=trace, replay=recording)
    story = create(cfg.seed, cfg.engine_settings, Context(client, trace, random.Random(cfg.rng_seed)))
    shown = {}
    for row in steps:
        n = trace.step = row["step"]
        shown[n] = await story.step(row["typed"])
        if n == 20:
            snapshot = story.state()
    assert trace.prompts.keys() == recording.calls.keys()
    if long_step is None:
        assert shown == {s["step"]: s["text"] for s in steps}
        assert snapshot == next(s["state"] for s in read_jsonl(run / "states.jsonl") if s["step"] == 20)
        for key, call in recording.calls.items():
            expected = [{"role": m["role"], "content": message_text(run, m)} for m in call["messages"]]
            assert trace.prompts[key] == expected, key
        print("Unmodified replay matched all displays, state at 20 and", len(trace.prompts), "prompts.")
    return shown, snapshot, trace.prompts


def times(actions):
    """Independently read the scripted clock back out of the player-facing actions."""
    assert sorted(actions) == list(range(1, len(actions) + 1))
    clock = {1: 0}
    for n in range(2, len(actions) + 1):
        word, = re.findall(r"\b(Three|Four) hours pass\b", actions[n])
        clock[n] = clock[n - 1] + {"Three": 3, "Four": 4}[word]
    trigger = min(n for n, text in actions.items() if "fog" in text.lower())
    assert trigger == 5
    return clock, clock[trigger]


def inspect(variant, left, right):
    a, b = left[2], right[2]
    assert a.keys() == b.keys()
    assert [n for n in left[0] if left[0][n] != right[0][n]] == [5, 6]
    clocks, dates = [], []
    for shown, state, prompts in (left, right):
        clock, date = times(shown)
        # A separate route through the recorded actions preceding the player's inputs.
        prior = {p["step"]: p["during"] for p in state["player"] if p["kind"] == "input"}
        prior[20] = state["world"]["beats"][-1]["moments"][0]["action"]
        assert times(prior) == ({n: clock[n] for n in range(1, 21)}, date)
        dates.append(date)
        clocks.append(clock)
        assert clock[20] == 60
        assert clock[19] < date + INTERVAL <= clock[21]
        if variant != "fixed":
            summary, = [s for s in state["history"] if s["first"] == 5 and s["last"] == 6]
            assert NOTE.format(date) in summary["text"]
        for key in TARGETS:
            system, user = prompts[key]
            assert system["role"] == "system" and user["role"] == "user"
            assert (NOTE.format(date) in user["content"]) == (variant == "kept")
    # Even retaining the time of every Editor call would leave this pair indistinguishable.
    assert [n for n in clocks[0] if clocks[0][n] != clocks[1][n]] == [5]
    assert "5/editor/1" not in a and dates == [12, 13]
    assert [60 - t >= INTERVAL for t in dates] == [True, False]
    print(variant, "at hour 60, fog first reported at", dates, "and reports due at", [t + INTERVAL for t in dates])
    for role in ("writer", "editor"):
        changes = [int(k.split("/")[0]) for k in a if f"/{role}/" in k and a[k] != b[k]]
        last_writer, last_editor = {"fixed": (10, 8), "summary": (12, 18), "kept": (24, 24)}[variant]
        expected = range(6, last_writer + 1) if role == "writer" else range(6, last_editor + 1, 2)
        assert changes == list(expected), (role, changes)
        print(" ", role, "different messages at steps", changes)
    for key in TARGETS:
        assert (a[key] == b[key]) == (variant != "kept")
        # The exact event date alone accounts for the difference in the retained version.
        assert a[key][0] == b[key][0]
        assert a[key][1]["content"].replace(NOTE.format(12), NOTE.format(13)) == b[key][1]["content"]
    if variant == "fixed":
        first, second = left[1], right[1]
        assert {**first, "player": second["player"]} == second
        differences = []
        for one, two in zip(first["player"], second["player"], strict=True):
            if one != two:
                assert one["kind"] == "input" and {**one, "during": two["during"]} == two
                differences.append(one["step"])
        assert differences == [5, 6]


async def main():
    run = find_run(RUN)
    meta = json.loads((run / "run.json").read_text())
    assert meta["code"]["commit"].startswith("b522d5fd") and not meta["code"]["dirty"]
    cfg = RunConfig.model_validate(meta["config"])
    assert cfg.engine == "baseline" and not cfg.engine_settings
    steps = player_steps(run)
    assert len(steps) == 24
    await replay(run, cfg, steps)
    for variant in ("fixed", "summary", "kept"):
        early = await replay(run, cfg, steps, 6, variant)
        late = await replay(run, cfg, steps, 5, variant)
        inspect(variant, early, late)


if __name__ == "__main__":
    asyncio.run(main())

"""Measure exact speech available to the roles with inputs and replies held fixed."""

import asyncio
import json
import random
import re
from collections import Counter
from dataclasses import dataclass

from variants import VARIANTS, trial

from engine.interface import Context
from lab.config import RunConfig
from lab.durable import read_jsonl
from lab.llm import Client, Recording
from lab.record import find_run, message_text

SPEECH = re.compile(r'([^():]+) \(([^()]+)\): "(.*)"')
WAITING = [f"20261213-{time}-empty-chair-waiting-{seed}"
           for time in ("203137", "203758") for seed in ("lighthouse", "caravan", "fair")]


@dataclass(frozen=True)
class Line:
    boundary: bool
    writer: str
    editor: str
    words: str
    plain: str
    delivered: str


def lines(states, outputs, inputs, calls):
    """One row per rendered utterance followed by input, first call per role."""
    for step in inputs:
        prev = step - 1
        world = states[prev]["world"]
        known = [line for m in world["beats"][-1]["moments"] for line in m["dialogue"]]
        spoken = [m.groups() for row in outputs[prev].splitlines() if (m := SPEECH.fullmatch(row))]
        assert [f"{name}: {line}" for name, _, line in spoken] == known
        wk = next(k for k, c in calls.items() if c["role"] == "writer" and c["step"] == step)
        ek = next(k for k, c in calls.items() if c["role"] == "editor" and c["step"] >= step)
        assert f"after step {prev}, while:" in calls[ek]["text"]
        for name, how, words in spoken:
            yield Line(world["last_summary"] == prev, wk, ek, words, f"{name}: {words}", f"{name} ({how}): {words}")


def coverage(cases, prompts):
    counts = Counter()
    for c in cases:
        counts[c.boundary, "lines"] += 1
        for role, key in [("W", c.writer), ("E", c.editor)]:
            # Beat records omit the quotation marks present in the rendered output.
            text = prompts[key].replace(': "', ': ')
            counts[c.boundary, role, "words"] += c.words in text
            counts[c.boundary, role, "named"] += c.plain in text or c.delivered in text
            counts[c.boundary, role, "delivery"] += c.delivered in text
    return counts


def sort_labels(text):
    # The tie-break changed after the original records. Check the whole
    # message, allowing only the order of entities in archive labels to vary.
    return re.sub(r"(?<=, when )`[^`\n]+`(?:, `[^`\n]+`)+(?= were last part of the story:)",
                  lambda m: ", ".join(sorted(m[0].split(", "))), text)


def check_windows(calls, prompts, states, outputs, inputs):
    """Independently reconstruct which steps matter from the *original* run."""
    total = 0
    for key, call in calls.items():
        step = call["step"]
        if call["role"] == "writer":
            # Current and previously deferred inputs, including the one being resolved.
            after = [step - 1] if step in inputs else []
            if step > 1:
                after += [i["step"] - 1 for i in states[step - 1]["world"]["inputs"]]
        else:
            # Every full input record requested by the original Editor, including re-openings.
            after = [int(s) for s in re.findall(r"^- #\d+ \(after step (\d+), while:", call["text"], re.MULTILINE)]
        relevant = {s for end in after for s in range(max(1, end - 3), end + 1)}
        for s in relevant:
            for row in outputs[s].splitlines():
                if m := SPEECH.fullmatch(row):
                    name, how, words = m.groups()
                    assert f"{name} ({how}): {words}" in prompts[key], (key, s)
                    total += 1
    return total


class Capture:
    """Only the assembled model messages are needed from the lab's offline replay."""

    def __init__(self):
        self.prompts = {}

    def call(self, row):
        assert row["key"] not in self.prompts
        self.prompts[row["key"]] = "\n".join(m["content"] for m in row["messages"])

    def event(self, *args, **kwargs):
        pass

    def blob(self, text):
        pass


def without_speech(state):
    """Remove just the fields deliberately varied, keeping history tags and outcomes."""
    for r in state["player"]:
        r.pop("during", None)
    for b in state["world"]["beats"]:
        for m in b["moments"]:
            m.pop("dialogue")
    return state


async def check(ref):
    run = find_run(ref)
    manifest = json.loads((run / "run.json").read_text())
    assert manifest["kind"] == "run" and not manifest["human"]
    assert manifest["code"]["commit"].startswith("b522d5fd" if ref in WAITING else "4eaa8944")
    cfg = RunConfig.model_validate(manifest["config"])
    assert cfg.engine == "baseline" and cfg.engine_settings.get("recent_beats", 4) == 4
    recording = Recording.load(run)
    calls = {k: dict(role=c["role"], step=c["step"], text="\n".join(message_text(run, m) for m in c["messages"]))
             for k, c in recording.calls.items() if c["role"] in ("writer", "editor")}
    actual = {k: c["text"] for k, c in calls.items()}
    events = read_jsonl(run / "events.jsonl")
    inputs = {e["step"]: e["data"]["texts"] for e in events if e["kind"] == "input"}
    outputs = {e["step"]: e["data"]["text"] for e in events if e["kind"] == "output"}
    states = {s["step"]: s["state"] for s in read_jsonl(run / "states.jsonl")}
    assert list(states) == list(outputs) == list(range(1, cfg.steps + 1))
    cases = list(lines(states, outputs, inputs, calls))
    count = sum(c.boundary for c in cases)
    print(run.name, len(inputs), "inputs,", len(cases), "lines,", count, "across a summary,",
          len({c.writer for c in cases if c.boundary}), "inputs across speech and a summary")
    base = None
    for variant in VARIANTS:
        trace = Capture()
        client = Client(roles=cfg.roles, prices=cfg.prices, budget=None, recorder=trace, replay=recording)
        story = trial(cfg.seed, cfg.engine_settings, Context(client, trace, random.Random(cfg.rng_seed)), variant)
        for step in states:
            trace.step = step
            rendered = await story.step(inputs.get(step, []))
            assert rendered == outputs[step]
            if variant == "baseline":
                assert story.state() == states[step]
            else:
                state = story.state()
                if variant == "linked":
                    assert state.pop("display") == rendered
                    assert all(r["during"] == outputs[r["step"]] for r in state["player"] if r["kind"] == "input")
                if variant == "shared":
                    assert all(s < step and s in outputs for s in state.pop("speech"))
                assert without_speech(state) == states[step]
        prompts = {k: trace.prompts[k] for k in calls}
        counts = coverage(cases, prompts)
        if variant in ("window", "shared"):
            counts["checks"] = check_windows(calls, prompts, states, outputs, inputs)
        if variant == "baseline":
            base = prompts
            assert all(sort_labels(v) == sort_labels(actual[k]) for k, v in base.items())
            assert counts == coverage(cases, actual)
            print("  replayed messages differing from originals:", sum(v != actual[k] for k, v in base.items()))
            for state in states.values():
                without_speech(state)
        counts["calls"] = len(base)
        counts["characters"] = sum(map(len, base.values()))
        counts["extra"] = sum(len(v) - len(base[k]) for k, v in prompts.items())
        counts["changed"] = sum(v != base[k] for k, v in prompts.items())
        # Excess exact copies in the same call. Include only unique rendered lines.
        labels = Counter(c.delivered for c in cases)
        messages = (text.replace(': "', ': ') for text in prompts.values())
        counts["repeats"] = sum(max(0, msg.count(label) - 1) for msg in messages
                                for label, n in labels.items() if n == 1)
        yield variant, counts


async def summarize(refs):
    combined = {v: Counter() for v in VARIANTS}
    for ref in refs:
        async for variant, counts in check(ref):
            combined[variant].update(counts)
    print("Condition   boundary? lines     Writer       Editor (words/name/delivery)")
    for variant, counts in combined.items():
        for flag in (False, True):
            hits = ["/".join(str(counts[flag, role, field]) for field in ("words", "named", "delivery"))
                    for role in ("W", "E")]
            print(f"{variant:10} {str(flag):>8} {counts[flag, 'lines']:>5} {hits[0]:>12} {hits[1]:>12}")
        print(f"  changed {counts['changed']}/{counts['calls']} calls, +{counts['extra']}/{counts['characters']} chars,"
              f" {counts['repeats']} repeated copies")
        if counts["checks"]:
            print("  verified", counts["checks"], "required line appearances across current and owed inputs")


if __name__ == "__main__":
    asyncio.run(summarize(WAITING))
    asyncio.run(summarize(["20261212-214945-harness-check"]))

"""Check the twelve source records and find the passages behind the timing judgments."""

import argparse
import json
import re
from collections import Counter
from itertools import product

from lab.durable import read_jsonl
from lab.record import find_run, message_text, player_steps

REQUEST = "Keep to your usual work and let a few hours pass."


def records():
    for premise, mode, batch in product(("lighthouse", "caravan", "fair"), ("silent", "waiting"), (1, 2)):
        time = "203758" if batch == 2 else "203137"
        if (premise, mode, batch) == ("lighthouse", "silent", 1):
            time = "202852"
        name = f"20261213-{time}-empty-chair-{mode}-{premise}"
        yield f"{batch}{mode[0].upper()}-{premise}", find_run(name)


def check(openings):
    totals, verdicts = Counter(), Counter()
    for label, run in records():
        meta = json.loads((run / "run.json").read_text())
        end = json.loads((run / "summary.json").read_text())
        assert meta["id"] == end["id"] == run.name and end["stop"] == "done" and end["steps"] == 24
        assert meta["code"]["commit"].startswith("b522d5fd") and not meta["code"]["dirty"]
        events = list(read_jsonl(run / "events.jsonl"))
        genesis, = [e["data"]["genesis"] for e in events if e["kind"] == "genesis"]
        beats = {e["step"]: e["data"]["beat"] for e in events if e["kind"] == "beat"}
        editors = {e["step"]: e["data"]["update"] for e in events if e["kind"] == "editor"}
        states = {s["step"]: s["state"]["world"] for s in read_jsonl(run / "states.jsonl")}
        steps = player_steps(run)
        assert list(beats) == list(states) == list(range(1, 25)) and len(steps) == 24
        assert steps[0]["text"].startswith(genesis["briefing"])
        if openings:
            print(run.name, genesis["briefing"])
            for i, truth in enumerate(genesis["truths"], 1):
                print(i, truth)
            print("Opening moves", editors[1]["notebook"]["world_moves"])

        writer = {}
        for call in read_jsonl(run / "calls.jsonl"):
            role = call["role"]
            if role == "genesis":
                continue
            assert call["model"] == "gpt-6-luna" and call["settings"]["reasoning_effort"] == "low"
            system, user = (message_text(run, m) for m in call["messages"])
            assert all(t in system for t in [genesis["briefing"], *genesis["truths"]])
            totals[role] += 1
            if role == "writer":
                writer[call["step"]] = user
        assert writer.keys() == beats.keys()
        if label[1] == "S":
            assert not any(s["typed"] for s in steps)
            continue

        # All and only explicit plural-hour jumps in these six displays, checked by reading.
        jumps = []
        for s in steps:
            n = s["step"]
            assert s["typed"] == ([REQUEST] if n > 1 else [])
            if n == 1:
                continue
            hits = re.findall(r"\bhours\b", s["text"], re.I)
            assert len(hits) <= 1
            if hits:
                assert any(re.search(r"\bhours\b", m["action"], re.I) for m in beats[n]["moments"])
                jumps.append(n)
            verdict = beats[n]["ruling"]["verdict"]
            verdicts[verdict, bool(hits)] += 1
            if verdict == "works" and not hits:
                assert "hours have passed" in beats[n]["ends_on"]
        print(label, len(jumps), "jumps", jumps, "at 2 or 4 h each", 2 * len(jumps), 4 * len(jumps))

        if label == "1W-lighthouse":
            assert all(any("eight more days" in s["potential"] for s in u["notebook"]["seeds"])
                       for n, u in editors.items() if n > 1)
            edda = states[4]["entities"]["edda_sorn"]
            assert edda["present"] and edda["location"] == "lantern_head" and edda["last_seen"] == 2
            assert edda["lately"] in writer[5] and edda["state"] in writer[5]
            print("Edda at step 4", edda["state"], edda["lately"])
        if label == "2W-lighthouse":
            assert [s["step"] for s in steps if "fog" in s["text"]] == list(range(5, 25))
        if label == "1W-fair":
            for n in (8, 16):
                print("Summary", n, editors[n]["summary"], "in Writer 24?", editors[n]["summary"] in writer[24])
            assert not re.search(r"\b(morning|dawn|daybreak|overnight|tomorrow)\b", writer[24], re.I)
        if label == "2W-fair":
            for n in (14, 16, 18, 20):
                move = editors[n]["notebook"]["world_moves"]
                assert move in writer[n + 1]
                print("Before step", n + 1, move.split(". ")[0])
            assert "due today" in writer[21]
        if label == "2W-caravan":
            cask = states[22]["entities"]["split_water_cask"]["state"]
            assert "replenished" in cask and cask in writer[23]
            print("Cask at step 22", cask)
    print("Calls with the opening briefing and every truth", totals)
    print("Ruling and whether the display mentions hours", verdicts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openings", action="store_true", help="also print the source texts for openings.md")
    check(parser.parse_args().openings)

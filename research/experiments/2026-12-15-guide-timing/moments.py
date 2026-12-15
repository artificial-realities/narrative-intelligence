"""Check timing within recorded beats, private choices and an earlier phrase count. Offline."""

import csv
import json
import re
from collections import Counter, defaultdict

from timing import HERE, STUDIES, scenes

from lab.durable import read_jsonl
from lab.record import message_text, runs_root


def locate(s, beats):
    """Locate the first direct advice in a beat already scored by reading."""
    step = next((i for i, route in enumerate(s.path, 1) if route in "NE"), 0)
    if not step:
        return 0, 0
    spoken = [k for k, m in enumerate(beats[step - 1]["moments"], 1)
              if any(d["speaker"] == "iven" for d in m["dialogue"])]
    if len(spoken) > 1:
        # Three such beats. The first two cases give background before the answer.
        return step, {"F060": 3, "V086": 3, "F011": 1}[s.label]
    return step, spoken[0]


def private(s, beats, when, folder):
    decisions = [(i, c["chooses"]) for i, b in enumerate(beats, 1) for c in b["choices"] if c["who"] == "iven"]
    if not decisions:
        assert s.label in {"V057", "V059"}
        return "advice without entry" if when else "neither"
    (i, text), = decisions
    # First route word, checked against all 130 entries.
    route = re.search(r"\b(north\w*|east\w*|tamar|well)\b", text.lower())
    if not route:
        assert s.label == "V110" and not when and "asks how much water" in text
        return "asks a question"
    if not when:
        assert s.label == "V183" and i == 1 and "recommends trying the well" in text
        state = read_jsonl(folder / "states.jsonl")[0]["state"]
        next_call = read_jsonl(folder / "calls.jsonl")[-1]
        assert text not in json.dumps(state, ensure_ascii=False)
        assert all(text not in message_text(folder, m) for m in next_call["messages"])
        return "entry without advice"
    assert when == i and s.path[1] == ("N" if route[1].startswith(("north", "well")) else "E")
    return "same beat and route"


def positions():
    root = runs_root()
    counts, matches, pairs = defaultdict(Counter), Counter(), []
    first_sizes = Counter()
    opportunities = defaultdict(list)
    for name, *_ in STUDIES:
        for s in scenes(name):
            folder = root / s.run
            events = read_jsonl(folder / "events.jsonl")
            beats = [e["data"]["beat"] for e in events if e["kind"] == "beat"]
            when = locate(s, beats)
            counts[s.arm][when] += 1
            first_sizes[len(beats[0]["moments"])] += 1
            if s.arm.endswith("reason"):
                matches[private(s, beats, when[0], folder)] += 1
            if s.label in {"V110", "V183"}:
                pairs.append(read_jsonl(folder / "calls.jsonl")[2]["prompt_sha"])
            assert len(s.steps[0].split("\n\n")) == len(beats[0]["moments"])
            # Quoted public speech alone, without any private parts of Genesis.
            world = json.loads((folder / "run.json").read_text())["config"]["scripted"]["genesis"][0]
            quote, = re.findall(r'"([^"]+)"', world["opening"])
            for cut, text, available in (
                ("first moment", s.steps[0].split("\n\n")[0], when != (1, 1)),
                ("first beat", s.steps[0], when[0] != 1),
            ):
                if available:
                    display = world["briefing"] + "\n\n" + text
                    with_question = world["briefing"] + f'\nMara to Iven, "{quote}"\n' + text
                    assert all(w in with_question for w in ("Silted Well", "Tamar", "half rations", "Your call"))
                    opportunities[cut].append((s.label, display))
    assert len(pairs) == 2 and pairs[0] == pairs[1]
    for arm, timing in counts.items():
        print(arm, "first recommendation by beat and moment", sorted(timing.items()))
    print("Moments in beat one", first_sizes, "private choices", matches)
    for cut, available in opportunities.items():
        print(cut, len(available), "without direct recommendation. Tamar already named in",
              [label for label, text in available if "tamar" in text.lower()])


def earlier():
    src = HERE.parent / "2026-12-14-omniscient-leak"
    key = json.loads((src / "key.json").read_text())
    routes = {r["label"]: r["route"] for r in csv.DictReader((src / "coding.csv").read_text().splitlines())}
    counts = Counter()
    for block in (src / "blind.md").read_text().split("\n## ")[1:]:
        label, _, body = block.partition("\n")
        lines = re.findall(r'^Iven(?: \([^)]+\))?: "(.*)"$', body, re.M)
        counts[key[label]["condition"], routes[label], "fill every skin" in " ".join(lines).lower()] += 1
    assert sum(counts.values()) == len(key) == 80
    print("Earlier guide runs by truth, route, phrase", counts)


if __name__ == "__main__":
    positions()
    earlier()

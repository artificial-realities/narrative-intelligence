"""Read-only archive coverage on the six recorded empty-chair histories."""

import json
import re
from collections import Counter

from engine.baseline.context import (
    PAST_FOR_EDITOR,
    PAST_FOR_WRITER,
    SUMMARIES_FOR_EDITOR,
    SUMMARIES_FOR_WRITER,
    _past,
    coming_back,
)
from engine.baseline.history import RECORD, History, Summary
from engine.baseline.world import WorldModel
from lab.record import find_run, message_text

RUNS = ["20261213-202852-empty-chair-silent-lighthouse"] + [
    f"20261213-203137-empty-chair-{variant}"
    for variant in ("silent-caravan", "silent-fair", "waiting-caravan", "waiting-fair", "waiting-lighthouse")
]
ROLES = {"writer": (SUMMARIES_FOR_WRITER, PAST_FOR_WRITER), "editor": (SUMMARIES_FOR_EDITOR, PAST_FOR_EDITOR)}
RETURN = re.compile(r"^Steps (\d+)-(\d+), when .*? last part of the story: ", re.MULTILINE)


def spans(records):
    return {(r.first, r.last) for r in records if isinstance(r, Summary)}


def measure(state, role, user):
    shown, caps = ROLES[role]
    history = History([RECORD.validate_python(r) for r in state["history"]])
    summaries = history.summaries()
    older = spans(summaries[:-shown])
    # Every entity gets a turn as the only cue. A union is an upper
    # bound, even if several of these records cannot fit together.
    world = WorldModel.model_validate(state["world"])
    possible = set()
    for entity in world.entities:
        back = coming_back(world, history, {entity}, shown=shown)
        possible |= spans(r for r, _ in _past(history, back, shown=shown, caps=caps))
    # Independent check: only the last tagged summary of each entity
    # can be returned, and only after it leaves the recent window.
    last = {e: (r.first, r.last) for r in summaries for e in r.entities}
    assert possible == older.intersection(last.values())

    returned = {(int(a), int(b)) for a, b in RETURN.findall(user)}
    assert returned <= possible
    assert all(f"Steps {r.first}-{r.last}: {r.text}" in user for r in summaries[-shown:])
    return Counter(
        steps=bool(older),
        eligible=bool(possible),
        actual=bool(returned),
        records=len(older),
        reachable=len(possible),
        shown=len(returned),
    )


def score(run):
    assert (run / "summary.json").is_file()
    manifest = json.loads((run / "run.json").read_text())
    assert manifest["code"]["commit"].startswith("b522d5fd")
    states = {row["step"]: row["state"] for row in map(json.loads, (run / "states.jsonl").read_text().splitlines())}
    assert set(states) == set(range(1, 25))
    counts = {role: Counter() for role in ROLES}
    seen = set()
    for row in map(json.loads, (run / "calls.jsonl").read_text().splitlines()):
        role, step = row["role"], row["step"]
        # Both roles see the archive as of the previous step. Opening
        # calls have none. Count requests once even if retried.
        if role not in ROLES or step == 1 or (role, step) in seen:
            continue
        seen.add((role, step))
        counts[role].update(measure(states[step - 1], role, message_text(run, row["messages"][1])))
    assert all(("writer", step) in seen for step in range(2, 25))
    return counts


if __name__ == "__main__":
    print("Condition            Role    Steps eligible actual | Records reachable shown")
    for ref in RUNS:
        for role, c in score(find_run(ref)).items():
            print(
                f"{ref.split('chair-')[1]:20} {role:7} {c['steps']:5} {c['eligible']:8} {c['actual']:6} |"
                f" {c['records']:7} {c['reachable']:9} {c['shown']:5}"
            )

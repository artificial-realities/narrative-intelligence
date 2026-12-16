"""The deterministic measures of each run, from its folder. Free.

    PYTHONPATH=. python research/experiments/2026-12-15-director/measure.py RUN_FOLDER...

Per run: story time covered, World events (and how many where the
protagonist was), the Director's moves (done and refused), how the Writer
took the player's inputs, and the cost.
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path


def measure(folder: Path) -> dict:
    events = [json.loads(line) for line in (folder / "events.jsonl").open()]
    last_state = None
    for line in (folder / "states.jsonl").open():
        last_state = line
    state = json.loads(last_state)["state"]
    world, off = state["world"], state.get("offscreen", {})
    here = world.get("here", "")
    moves = collections.Counter()
    refused = 0
    taken = collections.Counter()
    world_events = here_events = 0
    for e in events:
        k, d = e["kind"], e.get("data", {})
        if k == "director":
            moves[d["done"]] += 1
            refused += bool(d["refused"])
        elif k == "beat":
            taken[d["beat"].get("input", "none")] += 1
        elif k == "world":
            world_events += len(d["events"])
            here_events += sum(h["where"] == here for h in d["events"])
    summary = json.loads((folder / "summary.json").read_text())
    return {"run": folder.name, "hours": round(off.get("now", 0) / 60, 1), "world_events": world_events, "here_events": here_events,
            "cut": moves["cut"], "press": moves["press"] + moves["rhythm press"], "hold": moves["hold"], "refused": refused,
            "absorbed": taken["absorbed"], "deferred": taken["deferred"], "declined": taken["declined"],
            "usd": round(summary.get("usd", 0), 3)}


if __name__ == "__main__":
    rows = [measure(Path(a)) for a in sys.argv[1:]]
    if rows:
        cols = list(rows[0])
        print("\t".join(cols))
        for r in rows:
            print("\t".join(str(r[c]) for c in cols))

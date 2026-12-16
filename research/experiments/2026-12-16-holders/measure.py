"""The deterministic measures of holders and director runs. Free.

    PYTHONPATH=. python research/experiments/2026-12-16-holders/measure.py RUN_FOLDER...

Per run: story time covered, World events, presses (the timer's, or the
Director's), skips (rest, or the Director's cuts), Reader calls, the
secrets the ledger named and the Reader's last word on them, and cost.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def measure(folder: Path) -> dict:
    events = [json.loads(line) for line in (folder / "events.jsonl").open()]
    last = None
    for line in (folder / "states.jsonl").open():
        last = line
    state = json.loads(last)["state"]
    off = state.get("offscreen", {})
    row = {"run": folder.name, "hours": round(off.get("now", 0) / 60, 1), "world_events": 0, "press": 0,
           "skip": 0, "readings": 0}
    for e in events:
        k, d = e["kind"], e.get("data", {})
        if k == "world":
            row["world_events"] += len(d["events"])
        elif k == "press" and d.get("done"):
            row["press"] += 1
        elif k == "director":
            row["press"] += d["done"] in ("press", "rhythm press")
            row["skip"] += d["done"] == "cut"
        elif k == "rest":
            row["skip"] += 1
        elif k == "reading":
            row["readings"] += 1
    held = state.get("secrets", {}).get("held", [])
    row["secrets"] = len(held)
    row["reader"] = " ".join(f"{h['secret']['truth']}:{h['knows']}" for h in held) or "-"
    row["usd"] = round(json.loads((folder / "summary.json").read_text()).get("usd", 0), 3)
    return row


if __name__ == "__main__":
    rows = [measure(Path(a)) for a in sys.argv[1:]]
    if rows:
        cols = list(rows[0])
        print("\t".join(cols))
        for r in rows:
            print("\t".join(str(r[c]) for c in cols))

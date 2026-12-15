"""A crude check: of the World's events that happen where the protagonist
is (or move someone there), how many have the acting person's first name
in the next beat the player reads? A name check, not a reading. Free.
    python research/experiments/2026-12-15-living-world/here.py RUN_FOLDER...
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.open()]


def check(folder: Path) -> None:
    events = jsonl(folder / "events.jsonl")
    states = jsonl(folder / "states.jsonl")
    heres = {s["step"]: s["state"]["world"]["here"] for s in states}
    entities = {s["step"]: s["state"]["world"]["entities"] for s in states}
    outputs = [e["data"]["text"] for e in events if e["kind"] == "output"]
    step = total = here = shown = 0
    missed = []
    for e in events:
        if e["kind"] == "beat":
            step += 1
        if e["kind"] != "world":
            continue
        place = heres.get(step)
        for h in e["data"]["events"]:
            total += 1
            if not place or not (h["where"] == place or any(f"location={place}" in c for c in h["changes"])):
                continue
            here += 1
            who = (entities.get(step) or {}).get(h["who"])
            name = (who or {}).get("name", h["who"]).split()[0]
            text = outputs[step] if step < len(outputs) else ""  # the beat after this World call
            if name.lower() in text.lower():
                shown += 1
            else:
                missed.append((step + 1, name, h["what"][:90]))
    print(folder.name, "events", total, "here", here, "named in next beat", shown)
    for m in missed[:4]:
        print("   not named:", m)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        check(Path(arg))

"""Print what the World did in a living run: the plan, each batch of
events, the clock, and refusals. Free; reads the run folder.
    python research/experiments/2026-12-15-living-world/trace.py RUN_FOLDER [--short]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main(folder: Path, short: bool) -> None:
    step = 0
    asked = moved = cut = 0
    events = 0
    for line in (folder / "events.jsonl").open():
        e = json.loads(line)
        k, d = e["kind"], e.get("data", {})
        if k == "world_plan" and not short:
            print("PLAN opens", d["opens_at"])
            for a in d["agendas"]:
                print(f"  {a['who']} | {a['wants']}")
                for s in a["steps"]:
                    print(f"     {s['at']:>5} {s['where']}: {s['what'][:110]}")
        elif k == "world":
            events += len(d["events"])
            if not short:
                print(f"WORLD {d['now']} (before step {step + 1}) refused={d['refused']}")
                for h in d["events"]:
                    print(f"   {h['at']:>5} {h['where']}: {h['what'][:170]}")
        elif k == "world_failed":
            print("WORLD FAILED", d)
        elif k == "beat":
            step += 1
        elif k == "clock":
            asked += d["asked"]
            moved += d["moved"]
            cut += d["moved"] < d["asked"]
            if not short:
                print(f"  step {step} began {d['began']}: asked {d['asked']} moved {d['moved']}")
    state = [json.loads(x) for x in (folder / "states.jsonl").open()][-1]["state"]
    off = state.get("offscreen", {})
    print(f"{folder.name}: steps {step}, minutes asked {asked}, moved {moved}, beats cut {cut}, "
          f"World events {events}, ends {off.get('now')} min, agendas left {len(off.get('agendas', []))}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--short" in sys.argv)

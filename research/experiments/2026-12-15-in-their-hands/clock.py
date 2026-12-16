"""Read the six other opening plans, first without times, then with --times."""

import sys

from lab.durable import read_jsonl
from lab.record import find_run

PREFIXES = ("175433", "175439", "175634", "175720", "175914", "180145")


def stamp(t):
    return f"D{t // 1440 + 1} {t // 60 % 24:02d}:{t % 60:02d}"


def main(times):
    for code, prefix in enumerate(PREFIXES, 1):
        folder = find_run(f"20261215-{prefix}-living")
        plan = next(e["data"] for e in read_jsonl(folder / "events.jsonl") if e["kind"] == "world_plan")
        opens = read_jsonl(folder / "states.jsonl")[0]["state"]["offscreen"]["opens_at"]
        if times:
            print(folder.name, "opened", stamp(opens), " | elapsed / midnight")
        steps = [s for a in plan["agendas"] for s in a["steps"]]
        for i, s in enumerate(steps, 1):
            info = f"{stamp(s['at'] + opens)} / {stamp(s['at'])}" if times else ""
            print(f"{code}.{i}", info, s["what"])


if __name__ == "__main__":
    main("--times" in sys.argv)

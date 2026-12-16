"""Free. Read shuffled displays first. Use 'key' and 'trace' for the private records.

From the checkout root with PYTHONPATH=. set, for example:
    python research/experiments/2026-12-15-in-their-hands/compare.py view 01
    python research/experiments/2026-12-15-in-their-hands/compare.py key
    python research/experiments/2026-12-15-in-their-hands/compare.py trace 01
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from lab.durable import read_jsonl
from lab.record import find_run, player_steps, render_step

# The original matched plays. The names also pin the archive when replays or
# new plays of these configs are recorded.
INITIAL = "20261215-210540"
BRANCHES = {"keep": "20261215-211406", "withdraw": "20261215-211407"}


def series() -> dict[str, tuple[str, int]]:
    names = []
    for case, shared in (("scout", 12), ("clerk", 20)):
        for arm in ("living", "relay"):
            names.append((f"{INITIAL}-hands-{case}-{arm}", shared))
    for case in ("gate", "duet"):
        for course in ("keep", "withdraw"):
            for arm in ("living", "relay"):
                stamp = INITIAL if (course, arm) == ("keep", "living") else BRANCHES[course]
                names.append((f"{stamp}-hands-{case}-{arm}-{course}", 2))
    random.Random(821733).shuffle(names)
    return {f"{n:02d}": item for n, item in enumerate(names, start=1)}


def trace(folder: Path, shared: int):
    """Read the agenda just before the fork, then the decisions on it.

    World and listener events at step N precede the Writer's beat N. Find
    earlier changes of plan in the trace even when the actor isn't due.
    """
    states = read_jsonl(folder / "states.jsonl")
    off = states[shared - 1]["state"]["offscreen"]
    print(f"After step {shared}, minute {off['now']}")
    for a in off["agendas"]:
        print(a["who"], " | ".join(f"{s['at']} {s['what']}" for s in a["steps"]))
    for e in read_jsonl(folder / "events.jsonl"):
        step, kind, data = e["step"], e["kind"], e["data"]
        if step <= shared:
            continue
        if kind == "relay":
            for edit in data["applied"]:
                print(step, "listener", data["before"], "→", data["after"], edit)
            for refusal in data["refused"]:
                print(step, "refused", refusal)
        if kind == "world":
            for h in data["events"]:
                print(step, "world", h["at"], h["where"], h["who"], h["what"], h["known_by"])
            for refusal in data["refused"]:
                print(step, "refused", refusal)
        if kind == "clock":
            print(step, "beat", data["began"], "→", data["now"])
        if kind in ("world_failed", "editor_failed"):
            print(step, kind, data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("view", "key", "trace"))
    parser.add_argument("code", nargs="?", choices=series().keys())
    parser.add_argument("--new", action="store_true", help="skip the shared beginning when reading")
    opts = parser.parse_args()
    if opts.mode == "key":
        for code, (name, shared) in series().items():
            folder = find_run(name)
            result = json.loads((folder / "summary.json").read_text())
            print(code, name, result["steps"] - shared, "new steps,", result["stop"], result["usd"], "USD")
        return
    if opts.code is None:
        parser.error("view and trace need a code")
    name, shared = series()[opts.code]
    folder = find_run(name)
    if opts.mode == "trace":
        trace(folder, shared)
        return
    steps = player_steps(folder)
    if len(steps) != (shared + 36 if shared != 2 else 24):
        raise SystemExit("Missing steps")
    for s in steps[shared if opts.new else 0:]:
        print(render_step(**s))


if __name__ == "__main__":
    main()

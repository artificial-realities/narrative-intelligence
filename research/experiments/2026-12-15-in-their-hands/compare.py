"""Free. Read shuffled displays first. Use 'key' and 'trace' for the private records.

From the checkout root with PYTHONPATH=. set, for example:
    python research/experiments/2026-12-15-in-their-hands/compare.py view 01
    python research/experiments/2026-12-15-in-their-hands/compare.py key
    python research/experiments/2026-12-15-in-their-hands/compare.py trace 01 --plans nessa_vale
    python research/experiments/2026-12-15-in-their-hands/compare.py check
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
PILOT = "20261215-205350-hands-pilot-relay"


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


def check():
    """Check the matches in the original runs. No new runs or replies."""
    starts, scripted = {}, {}
    paid, listening = 0.0, 0.0
    reviews = applied = refused = advances = delays = 0
    for code, (name, shared) in series().items():
        path = find_run(name)
        case = name.split("-")[3]
        meta = json.loads((path / "run.json").read_text())
        result = json.loads((path / "summary.json").read_text())
        calls = read_jsonl(path / "calls.jsonl")
        assert result["stop"] == "done" and not result["divergence"] and not meta["code"]["dirty"]
        assert all(not c["error"] and c.get("prompt_matches", True) for c in calls)
        steps = player_steps(path)
        assert len(steps) == shared + (36 if shared > 2 else 22)
        states = read_jsonl(path / "states.jsonl")
        assert len(steps) == len(states)
        start = steps[:shared], states[:shared]
        assert start == starts.setdefault(case, start)
        if meta["parent"]:
            parent = find_run(meta["parent"]["run"])
            assert meta["parent"]["live_from"] == shared + 1
            assert start == (player_steps(parent, through=shared), read_jsonl(parent / "states.jsonl")[:shared])
            assert all(c["prompt_matches"] for c in calls if c["step"] <= shared)
        if shared == 2:
            texts = [s["typed"] for s in steps[shared:]]
            assert texts == scripted.setdefault((case, name.split("-")[-1]), texts)
        events = [e["data"] for e in read_jsonl(path / "events.jsonl") if e["kind"] == "relay"]
        listener = result["roles"].get("listener", {})
        assert len(events) == listener.get("calls", 0)
        reviews += len(events)
        applied += sum(len(d["applied"]) for d in events)
        refused += sum(len(d["refused"]) for d in events)
        advances += sum(d["after"] < d["before"] for d in events)
        delays += sum(d["after"] > d["before"] for d in events)
        paid += result["usd"]
        listening += listener.get("usd", 0)
        print(code, meta["code"]["commit"][:7], len(steps), "steps,", len(events), "reviews")
    for case in ("gate", "duet"):
        keep, withdraw = scripted[case, "keep"], scripted[case, "withdraw"]
        assert keep[0] != withdraw[0] and keep[1:] == withdraw[1:]
    pilot = json.loads((find_run(PILOT) / "summary.json").read_text())["usd"]
    print(f"Matched plays ${paid:.8f}, pilot ${pilot:.8f}, together ${paid + pilot:.8f}")
    print(f"Excluding pilot: {reviews} reviews (${listening:.8f}), {applied} applied, {refused} refused, "
          f"next time due earlier {advances}, later {delays}")


def trace(folder: Path, shared: int, plans: str = ""):
    """Read the agenda just before the fork, then the decisions on it.

    World and listener events at step N precede the Writer's beat N.
    --plans WHO shows the plan after each World rewrite for that actor.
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
            if plans:
                steps = [s for a in data["agendas"] if a["who"] == plans for s in a["steps"]]
                print(step, "plan", plans, steps)
            for refusal in data["refused"]:
                print(step, "refused", refusal)
        if kind == "clock":
            print(step, "beat", data["began"], "→", data["now"])
        if kind in ("world_failed", "editor_failed"):
            print(step, kind, data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("view", "key", "trace", "check"))
    parser.add_argument("code", nargs="?", choices=series().keys())
    parser.add_argument("--new", action="store_true", help="skip the shared beginning when reading")
    parser.add_argument("--plans", metavar="WHO", help="also trace one actor's agenda after each World call")
    opts = parser.parse_args()
    if opts.mode == "check":
        check()
        return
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
        trace(folder, shared, opts.plans)
        return
    steps = player_steps(folder)
    if len(steps) != (shared + 36 if shared != 2 else 24):
        raise SystemExit("Missing steps")
    for s in steps[shared if opts.new else 0:]:
        print(render_step(**s))


if __name__ == "__main__":
    main()

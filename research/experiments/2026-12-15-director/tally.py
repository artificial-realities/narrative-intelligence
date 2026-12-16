"""Tally the judge's pairwise opinions by arm. Free.

    PYTHONPATH=. python research/experiments/2026-12-15-director/tally.py [PLAYER]

Reads every `judge-director-pairs` run in the runs folder. A question counts
for a run only when both orders agreed. Per question: wins, losses and
undecided pairs for each arm; then the director-on runs against the matching
director-off run (plain vs director, fronts vs both) in each block.
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

from lab.record import runs_root

ARMS = ("plain", "fronts", "director", "both")
ON_OFF = (("director", "plain"), ("both", "fronts"))


def arm(run: str) -> tuple[str, str, str]:
    player, premise, a = run.split("-director-", 1)[1].split("-")
    return player, premise, a


def main(player: str | None) -> None:
    rows = []
    for folder in sorted(runs_root().glob("*-judge-director-pairs*")):
        s = json.loads((folder / "summary.json").read_text())
        a, b = s["runs"]
        if player and arm(a)[0] != player:
            continue
        rows.append(s)
    print(f"{len(rows)} judged pairs, ${sum(r['usd'] for r in rows):.3f}")
    questions = [q["question"] for q in rows[0]["results"]] if rows else []
    for qi, q in enumerate(questions):
        score = {x: collections.Counter() for x in ARMS}
        onoff = collections.Counter()
        for r in rows:
            res = r["results"][qi]
            runs = r["runs"]
            arms = [arm(x)[2] for x in runs]
            win = res["agreed"]
            for x, name in zip(runs, arms):
                score[name]["win" if win == x else "undecided" if win in (None, "neither") else "loss"] += 1
            pair = set(arms)
            for on, off in ON_OFF:
                if pair == {on, off}:
                    onoff["on" if win and arm(win)[2] == on else "off" if win and win != "neither" else "undecided"] += 1
        print(f"\n{qi + 1}. {q}")
        for name in ARMS:
            c = score[name]
            print(f"   {name:9} won {c['win']}, lost {c['loss']}, undecided {c['undecided']}")
        print(f"   director on vs off: on {onoff['on']}, off {onoff['off']}, undecided {onoff['undecided']}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)

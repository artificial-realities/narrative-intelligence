"""Tally the judge's opinions: each holders run against its block's `both`
run. Free.

    PYTHONPATH=. python research/experiments/2026-12-16-holders/tally.py

A question counts only when both orders agreed.
"""

from __future__ import annotations

import collections
import json

from lab.record import runs_root


def main() -> None:
    rows = [json.loads((f / "summary.json").read_text()) for f in sorted(runs_root().glob("*-judge-holders-pairs*"))]
    print(f"{len(rows)} judged pairs, ${sum(r['usd'] for r in rows):.3f}")
    for qi, q in enumerate(rows[0]["results"] if rows else []):
        by = {p: collections.Counter() for p in ("curious", "homebody")}
        for r in rows:
            win = r["results"][qi]["agreed"]
            holders = next(x for x in r["runs"] if "-holders-" in x)
            player = holders.split("-holders-")[1].split("-")[0]
            by[player]["holders" if win == holders else "undecided" if win in (None, "neither") else "both"] += 1
        total = by["curious"] + by["homebody"]
        print(f"\n{qi + 1}. {q['question']}\n   holders {total['holders']}, both {total['both']}, "
              f"undecided {total['undecided']}   (curious {dict(by['curious'])}; homebody {dict(by['homebody'])})")


if __name__ == "__main__":
    main()

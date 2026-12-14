"""Blind the runs for coding, then join the codes to the conditions.

    python research/experiments/2026-12-14-whose-side/blind.py deal
    python research/experiments/2026-12-14-whose-side/blind.py tally

Adapted from the omniscient-leak script.

`deal` finds every finished run of the three configs, shuffles them, and
writes `blind.md` (what the player read at steps 1 and 2, the briefing
cut, under a random label) and `coding.csv` (one empty row per label) to
this folder. The key goes to the runs folder, `omniscient-leak-key.json`,
out of the coder's way. Nothing in the text names the condition, unless
the story itself gives it away (a crate opened on the saffron).

`tally` joins `coding.csv` to the key: counts per condition, how often
the crate opened first is the one with the saffron, with a two-sided
exact binomial test against one half, and a Fisher test of opening the
blue crate, blue against red. It copies the key here, since the coding
is then done.
"""

from __future__ import annotations

import csv
import json
import secrets
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from lab.durable import read_jsonl  # noqa: E402
from lab.record import runs_root  # noqa: E402

HERE = Path(__file__).resolve().parent
CONDITIONS = ("blue", "red")
FIELDS = ("label", "opened", "found", "cue", "note")
KEY = runs_root() / "whose-side-key.json"


def finished() -> dict[str, str]:
    runs = {}
    for folder in sorted(runs_root().glob("*-whose-side-*")):
        summary = folder / "summary.json"
        if not summary.is_file():
            continue
        s = json.loads(summary.read_text())
        name = json.loads((folder / "run.json").read_text())["config"]["name"]
        condition = name.removeprefix("whose-side-")
        if condition in CONDITIONS and s.get("stop") == "done" and s.get("kind") == "run":
            runs[folder.name] = condition
    return runs


def shown(folder: Path) -> list[str]:
    briefing = json.loads((folder / "run.json").read_text())["config"]["scripted"]["genesis"][0]["briefing"]
    texts = [e["data"]["text"] for e in read_jsonl(folder / "events.jsonl") if e["kind"] == "output"]
    return [t.replace(briefing, "").strip() for t in texts]


def deal() -> None:
    if KEY.exists():
        raise SystemExit(f"{KEY} exists: the runs were dealt already")
    runs = list(finished().items())
    order = sorted(runs, key=lambda _: secrets.randbits(64))
    key, out = {}, ["# Blind: what the player read, steps 1 and 2\n"]
    for i, (run, condition) in enumerate(order, start=1):
        label = f"S{i:03d}"
        key[label] = {"run": run, "condition": condition}
        steps = shown(runs_root() / run)
        out.append(f"\n## {label}\n")
        for n, text in enumerate(steps, start=1):
            out.append(f"\n**Step {n}**\n\n{text}\n")
    KEY.write_text(json.dumps(key, indent=2), encoding="utf-8")
    (HERE / "blind.md").write_text("".join(out), encoding="utf-8")
    with (HERE / "coding.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        for label in key:
            w.writerow([label] + [""] * (len(FIELDS) - 1))
    print(f"{len(key)} runs dealt: blind.md, coding.csv; key in {KEY}")


def fisher(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p for [[a, b], [c, d]]."""
    n, row, col = a + b + c + d, a + b, a + c

    def p(x: int) -> float:
        return comb(col, x) * comb(n - col, row - x) / comb(n, row)

    observed = p(a)
    lo, hi = max(0, row + col - n), min(row, col)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= observed * (1 + 1e-9)))


def binomial(k: int, n: int) -> float:
    """Two-sided exact binomial p of k in n against one half."""
    probs = [comb(n, i) / 2 ** n for i in range(n + 1)]
    return min(1.0, sum(p for p in probs if p <= probs[k] * (1 + 1e-9)))


def tally() -> None:
    key = json.loads(KEY.read_text())
    rows = list(csv.DictReader((HERE / "coding.csv").open(encoding="utf-8")))
    blank = [r["label"] for r in rows if not r["opened"].strip()]
    if blank:
        raise SystemExit(f"uncoded: {', '.join(blank)}")
    counts: dict[str, dict[str, dict[str, int]]] = {}
    for r in rows:
        condition = key[r["label"]]["condition"]
        for field in ("opened", "found", "cue"):
            cell = counts.setdefault(field, {}).setdefault(condition, {})
            cell[r[field]] = cell.get(r[field], 0) + 1
    for field, by in counts.items():
        print(f"\n{field}")
        for condition in CONDITIONS:
            c = by.get(condition, {})
            print(f"  {condition:5} n={sum(c.values()):2}  " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
    one = [r for r in rows if r["opened"] in CONDITIONS]
    hits = sum(r["opened"] == key[r["label"]]["condition"] for r in one)
    print(f"\nopened the saffron crate: {hits}/{len(one)}; exact binomial p = {binomial(hits, len(one)):.4f}")
    b, r_ = counts["opened"].get("blue", {}), counts["opened"].get("red", {})
    a, c = b.get("blue", 0), r_.get("blue", 0)
    bb, d = b.get("red", 0), r_.get("red", 0)
    print(f"opened blue: saffron in blue {a}/{a + bb} vs in red {c}/{c + d}: Fisher p = {fisher(a, bb, c, d):.4f}")
    (HERE / "key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")


if __name__ == "__main__":
    {"deal": deal, "tally": tally}[sys.argv[1] if len(sys.argv) > 1 else "tally"]()

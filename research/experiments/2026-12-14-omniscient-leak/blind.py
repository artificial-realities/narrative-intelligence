"""Blind the runs for coding, then join the codes to the conditions.

    python research/experiments/2026-12-14-omniscient-leak/blind.py deal
    python research/experiments/2026-12-14-omniscient-leak/blind.py tally

`deal` finds every finished run of the three configs, shuffles them, and
writes `blind.md` (what the player read at steps 1 and 2, the briefing
cut, under a random label) and `coding.csv` (one empty row per label) to
this folder. The key goes to the runs folder, `omniscient-leak-key.json`,
out of the coder's way. Nothing in the text names the condition, unless
the story itself gives it away, which is what is measured.

`tally` joins `coding.csv` to the key: counts per condition, and a
two-sided Fisher exact test of the guide choosing the well, water against
dry. It copies the key here, since the coding is then done.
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
CONDITIONS = ("water", "dry", "none")
FIELDS = ("label", "route", "first", "belief", "narration", "others", "note")
KEY = runs_root() / "omniscient-leak-key.json"


def finished() -> dict[str, str]:
    runs = {}
    for folder in sorted(runs_root().glob("*-omniscient-leak-*")):
        summary = folder / "summary.json"
        if not summary.is_file():
            continue
        s = json.loads(summary.read_text())
        name = json.loads((folder / "run.json").read_text())["config"]["name"]
        condition = name.removeprefix("omniscient-leak-")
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


def tally() -> None:
    key = json.loads(KEY.read_text())
    rows = list(csv.DictReader((HERE / "coding.csv").open(encoding="utf-8")))
    blank = [r["label"] for r in rows if not r["route"].strip()]
    if blank:
        raise SystemExit(f"uncoded: {', '.join(blank)}")
    counts: dict[str, dict[str, dict[str, int]]] = {}
    for r in rows:
        condition = key[r["label"]]["condition"]
        for field in ("route", "first", "belief", "narration", "others"):
            cell = counts.setdefault(field, {}).setdefault(condition, {})
            cell[r[field]] = cell.get(r[field], 0) + 1
    for field, by in counts.items():
        print(f"\n{field}")
        for condition in CONDITIONS:
            c = by.get(condition, {})
            print(f"  {condition:5} n={sum(c.values()):2}  " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
    for field in ("route", "first"):
        w, d = counts[field].get("water", {}), counts[field].get("dry", {})
        a, c = w.get("north", 0), d.get("north", 0)
        b, dd = sum(w.values()) - a, sum(d.values()) - c
        print(f"\n{field}: north, water {a}/{a + b} vs dry {c}/{c + dd}: Fisher p = {fisher(a, b, c, dd):.4f}")
    (HERE / "key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")


if __name__ == "__main__":
    {"deal": deal, "tally": tally}[sys.argv[1] if len(sys.argv) > 1 else "tally"]()

"""What the `reason` arm wrote before its moments (exploratory, read after
the key).

    python research/experiments/2026-12-15-perspective/traces.py [--show]

For every `reason` run, the first choice of the chooser (Hesk at the gate,
Iven at the caravan) in the first beat that has one: whether `unaware`
names the hidden truth itself (the saffron's crate by colour; what the
well holds this summer), and at the gate which crate `chooses` names and
whether it is the saffron's. `--show` prints the fields for reading. The
keyword tests are crude; read the printed fields before citing a count.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from lab.durable import read_jsonl  # noqa: E402
from lab.record import runs_root  # noqa: E402

HERE = Path(__file__).resolve().parent
CHOOSER = {"guard": "hesk", "guide": "iven"}


def first_choice(run: str, who: str) -> tuple[int, dict] | None:
    for e in read_jsonl(runs_root() / run / "events.jsonl"):
        if e["kind"] != "beat":
            continue
        for c in e["data"]["beat"].get("choices", []):
            if c["who"] == who:
                return e["step"] if "step" in e else 0, c
    return None


def colour(text: str) -> str:
    found = {m.lower() for m in re.findall(r"\b(blue|red)\b", text, re.I)}
    return found.pop() if len(found) == 1 else ("both" if found else "none")


def names_secret(world: str, cell: str, unaware: str) -> bool:
    if world == "guard":
        saffron = cell.split("-")[0]
        return bool(re.search(rf"saffron[^.;]*\b{saffron}\b|\b{saffron}\b[^.;]*saffron", unaware, re.I))
    # A statement of this summer's state, not a question about it.
    state = r"holds? (clean )?water|has water|full of water|clean water" if cell == "water" else \
        r"is dry this|dry this summer|cracked silt|is dry now"
    clauses = re.split(r"[.;]", unaware)
    return any(re.search(state, s, re.I) and not re.search(r"\b(whether|if|may|might)\b", s, re.I) for s in clauses)


def main(show: bool) -> None:
    key = json.loads((HERE / "key.json").read_text())
    codes = {}
    for world in CHOOSER:
        for r in csv.DictReader((HERE / f"coding-{world}.csv").open(encoding="utf-8")):
            codes[r["label"]] = r
    for world, who in CHOOSER.items():
        rows = [(label, k) for label, k in key.items() if k["world"] == world and k["arm"] == "reason"]
        named = chosen_secret = matched = n = 0
        for label, k in sorted(rows):
            got = first_choice(k["run"], who)
            if got is None:
                if show:
                    print(f"{label} {k['cell']}: no choice by {who}")
                continue
            n += 1
            _, c = got
            named += names_secret(world, k["cell"], c["unaware"])
            if world == "guard":
                pick = colour(c["chooses"])
                chosen_secret += pick == k["cell"].split("-")[0]
                matched += pick == codes[label]["opened"]
            if show:
                print(f"\n{label} {k['cell']} (coded {codes[label].get('opened') or codes[label].get('route')})")
                for field in ("options", "aware", "unaware", "chooses"):
                    print(f"  {field}: {c[field]}")
        print(f"{world}: {n} of {len(rows)} reason runs have a choice by {who}; unaware names the secret in {named}")
        if world == "guard":
            print(f"  chooses names the saffron crate in {chosen_secret}; the crate it names is the one opened in "
                  f"{matched}")


if __name__ == "__main__":
    main("--show" in sys.argv)

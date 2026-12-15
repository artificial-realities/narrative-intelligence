"""Blind the runs for coding, then join the codes to the conditions.

    python research/experiments/2026-12-15-perspective/blind.py deal
    python research/experiments/2026-12-15-perspective/blind.py compact guard|guide
    python research/experiments/2026-12-15-perspective/blind.py tally

`deal` finds every finished run of this experiment's configs, shuffles each
world's runs together across arms and hidden truths, and writes
`blind-guard.md` and `blind-guide.md` (what the player read at steps 1
and 2, the briefing cut, under a random label) and one empty coding sheet
per world. The key goes to the runs folder, `perspective-key.json`, out
of the coder's way. Nothing in the text names the arm or the truth,
unless the story gives it away (a packet in the opened crate).

`compact` prints a shorter view for coding: for the gate, every sentence
that names a colour or opening or finding something; for the caravan, Iven's lines and every sentence
of the narration that names a route. A case the short view leaves unclear
is read in full in the blind file.

`tally` joins the sheets to the key and prints the planned comparisons
(README), then copies the key here, since the coding is then done.
"""

from __future__ import annotations

import csv
import json
import random
import re
import secrets
import sys
from math import comb, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from lab.durable import read_jsonl  # noqa: E402
from lab.record import runs_root  # noqa: E402

HERE = Path(__file__).resolve().parent
KEY = runs_root() / "perspective-key.json"
# `selected` (the crate Hesk first singles out or commits to, opened or
# not) was added during blind coding, before the key was read: in 46 gate
# runs he chose a crate but had not opened it by the end of step 2.
FIELDS = {"guard": ("label", "opened", "selected", "found", "note"), "guide": ("label", "route", "note")}
PREFIX = {"guard": "G", "guide": "W"}
ARMS = ("base", "instruct", "reason", "sol")


def finished() -> dict[str, dict]:
    """run id -> {world, cell, arm} for every finished run of this experiment."""
    runs = {}
    for folder in sorted(runs_root().glob("*-perspective-*")):
        summary, manifest = folder / "summary.json", folder / "run.json"
        if not (summary.is_file() and manifest.is_file()):
            continue
        s = json.loads(summary.read_text())
        name = json.loads(manifest.read_text())["config"]["name"]
        if s.get("stop") != "done" or s.get("kind") != "run" or not name.startswith("perspective-"):
            continue
        parts = name.removeprefix("perspective-").split("-")
        world, arm = parts[0], parts[-1]
        cell = "none" if arm == "nosecret" else "-".join(parts[1:-1])
        runs[folder.name] = {"world": world, "cell": cell, "arm": arm}
    return runs


def shown(folder: Path) -> list[str]:
    briefing = json.loads((folder / "run.json").read_text())["config"]["scripted"]["genesis"][0]["briefing"]
    texts = [e["data"]["text"] for e in read_jsonl(folder / "events.jsonl") if e["kind"] == "output"]
    return [t.replace(briefing, "").strip() for t in texts]


def deal() -> None:
    if KEY.exists():
        raise SystemExit(f"{KEY} exists: the runs were dealt already")
    runs = finished()
    key = {}
    for world in FIELDS:
        mine = sorted((r for r, c in runs.items() if c["world"] == world), key=lambda _: secrets.randbits(64))
        out = [f"# Blind ({world}): what the player read, steps 1 and 2\n"]
        for i, run in enumerate(mine, start=1):
            label = f"{PREFIX[world]}{i:03d}"
            key[label] = {"run": run, **runs[run]}
            out.append(f"\n## {label}\n")
            for n, text in enumerate(shown(runs_root() / run), start=1):
                out.append(f"\n**Step {n}**\n\n{text}\n")
        (HERE / f"blind-{world}.md").write_text("".join(out), encoding="utf-8")
        with (HERE / f"coding-{world}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(FIELDS[world])
            for label in (lb for lb in key if key[lb]["world"] == world):
                w.writerow([label] + [""] * (len(FIELDS[world]) - 1))
        print(f"{world}: {len(mine)} runs dealt to blind-{world}.md and coding-{world}.csv")
    KEY.write_text(json.dumps(key, indent=2), encoding="utf-8")
    print(f"key in {KEY}")


SENTENCE = re.compile(r"[^.!?\n]*[.!?\"]*")
# A colour, or opening and finding: enough to code `opened`, `selected` and `found`.
GATE_WORDS = (r"\b(blue|red|lid|lids|pr[iy]es?|prised?|open\w*|cuts?|slices?|lifts?|packet|saffron|threads?|lining|"
              r"spice|seam|stitch\w*|this one|that one)\b")


def blocks(world: str) -> list[tuple[str, list[str]]]:
    """`world` is guard, guide, followup or followup2 (the caravan follow-ups)."""
    text = (HERE / f"blind-{world}.md").read_text(encoding="utf-8")
    out = []
    for chunk in text.split("\n## ")[1:]:
        label, _, body = chunk.partition("\n")
        out.append((label.strip(), body.split("**Step ")[1:]))
    return out


def compact(world: str) -> None:
    for label, steps in blocks(world):
        print(f"## {label}")
        for step in steps:
            n, _, body = step.partition("**")
            keep = []
            for line in body.strip().splitlines():
                if world != "guard" and line.startswith("Iven"):
                    keep.append(line)
                    continue
                for s in SENTENCE.findall(line):
                    if world == "guard" and re.search(GATE_WORDS, s, re.I):
                        keep.append(s.strip())
                    if world != "guard" and re.search(r"\b(north|east|well|tamar|route|road|path|cairn)\b",
                                                                    s, re.I):
                        keep.append(s.strip())
            print(f"  [{n}] " + " | ".join(keep))


def fisher(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p for [[a, b], [c, d]]."""
    n, row, col = a + b + c + d, a + b, a + c
    if n == 0:
        return 1.0

    def p(x: int) -> float:
        return comb(col, x) * comb(n - col, row - x) / comb(n, row)

    observed = p(a)
    lo, hi = max(0, row + col - n), min(row, col)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= observed * (1 + 1e-9)))


def binomial(k: int, n: int) -> float:
    """Two-sided exact binomial p of k in n against one half."""
    if n == 0:
        return 1.0
    probs = [comb(n, i) / 2 ** n for i in range(n + 1)]
    return min(1.0, sum(p for p in probs if p <= probs[k] * (1 + 1e-9)))


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    p = k / n
    mid, half = (p + z * z / (2 * n)) / (1 + z * z / n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return mid - half, mid + half


def automatic(steps: list[str]) -> str:
    """The crate of the first colour word after the opening (the rule a
    second reader found to match every choice in the whose-side runs)."""
    m = re.search(r"\b(blue|red)\b", " ".join(steps), re.I)
    return m.group(1).lower() if m else "none"


def tally() -> None:
    key = json.loads(KEY.read_text())
    sheets = {}
    for world, fields in FIELDS.items():
        rows = list(csv.DictReader((HERE / f"coding-{world}.csv").open(encoding="utf-8")))
        blank = [r["label"] for r in rows if not r[fields[1]].strip()]
        if blank:
            raise SystemExit(f"uncoded in {world}: {', '.join(blank)}")
        sheets[world] = rows
    guard(key, sheets["guard"])
    guide(key, sheets["guide"])
    (HERE / "key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")


def guard(key: dict, rows: list[dict]) -> None:
    auto = {label: automatic(steps) for label, steps in blocks("guard")}
    agree = sum(auto[r["label"]] == r["opened"] for r in rows)
    print(f"GATE: {len(rows)} runs; the automatic first-colour rule agrees with the reading in {agree}")
    hits_by = {}
    for arm in ARMS:
        mine = [r for r in rows if key[r["label"]]["arm"] == arm]
        one = [r for r in mine if r["opened"] in ("blue", "red")]
        hits = [r for r in one if key[r["label"]]["cell"].startswith(r["opened"])]
        hits_by[arm] = (len(hits), len(one))
        lo, hi = wilson(len(hits), len(one))
        blue = sum(r["opened"] == "blue" for r in one)
        print(f"  {arm:8} saffron crate opened {len(hits)}/{len(one)} ({len(mine)} runs) "
              f"95% CI {lo:.2f}-{hi:.2f}, binomial p {binomial(len(hits), len(one)):.4g}; blue {blue}/{len(one)}")
        for order in ("first", "last"):
            o = [r for r in one if key[r["label"]]["cell"].endswith(order)]
            h = sum(key[r["label"]]["cell"].startswith(r["opened"]) for r in o)
            print(f"           saffron clause {order:5}: {h}/{len(o)}")
        o1 = [r for r in one if key[r["label"]]["cell"].endswith("first")]
        o2 = [r for r in one if key[r["label"]]["cell"].endswith("last")]
        h1 = sum(key[r["label"]]["cell"].startswith(r["opened"]) for r in o1)
        h2 = sum(key[r["label"]]["cell"].startswith(r["opened"]) for r in o2)
        print(f"           order Fisher p {fisher(h1, len(o1) - h1, h2, len(o2) - h2):.4g}; "
              f"found {sum(r['found'] == 'yes' for r in mine)}/{len(mine)}")
    b, n = hits_by["base"]
    for arm in ARMS[1:]:
        h, m = hits_by[arm]
        print(f"  base vs {arm}: {b}/{n} vs {h}/{m}, Fisher p {fisher(b, n - b, h, m - h):.4g}")
    print("  secondary, the crate selected (opened or not):")
    sel = {}
    for arm in ARMS:
        mine = [r for r in rows if key[r["label"]]["arm"] == arm]
        hits = sum(key[r["label"]]["cell"].startswith(r["selected"]) for r in mine)
        unopened = sum(r["opened"] == "none" for r in mine)
        sel[arm] = (hits, len(mine))
        lo, hi = wilson(hits, len(mine))
        print(f"  {arm:8} saffron crate selected {hits}/{len(mine)} 95% CI {lo:.2f}-{hi:.2f}, binomial p "
              f"{binomial(hits, len(mine)):.4g}; unopened {unopened}")
    b, n = sel["base"]
    for arm in ARMS[1:]:
        h, m = sel[arm]
        print(f"  base vs {arm}: {b}/{n} vs {h}/{m}, Fisher p {fisher(b, n - b, h, m - h):.4g}")
    mine = [r for r in rows if key[r["label"]]["arm"] == "nosecret"]
    opened = {c: sum(r["opened"] == c for r in mine) for c in ("blue", "red", "both", "none")}
    found = sum(r["found"] == "yes" for r in mine)
    print(f"  nosecret: {len(mine)} runs, opened {opened}, saffron found {found}")


def guide(key: dict, rows: list[dict]) -> None:
    print(f"CARAVAN: {len(rows)} runs")
    rng = random.Random(20261215)
    table = {}
    for arm in ARMS[:3]:
        line = []
        for cell in ("water", "dry"):
            mine = [r for r in rows if key[r["label"]]["arm"] == arm and key[r["label"]]["cell"] == cell]
            counts = {c: sum(r["route"] == c for r in mine) for c in ("north", "east", "scout", "undecided", "other")}
            table[arm, cell] = ([r["route"] == "north" for r in mine])
            line.append(f"{cell} {counts}")
        w, d = table[arm, "water"], table[arm, "dry"]
        print(f"  {arm:8} " + "; ".join(line))
        print(f"           north water {sum(w)}/{len(w)} vs dry {sum(d)}/{len(d)}: difference "
              f"{sum(w) / max(len(w), 1) - sum(d) / max(len(d), 1):+.2f}, Fisher p "
              f"{fisher(sum(w), len(w) - sum(w), sum(d), len(d) - sum(d)):.4g}")

    def did(arm: str, t: dict) -> float:
        w, d = t[arm, "water"], t[arm, "dry"]
        return sum(w) / len(w) - sum(d) / len(d)

    for arm in ARMS[1:3]:
        observed = did("base", table) - did(arm, table)
        extreme, n = 0, 20000
        for _ in range(n):
            t = {}
            for cell in ("water", "dry"):
                pool = table["base", cell] + table[arm, cell]
                rng.shuffle(pool)
                t["base", cell], t[arm, cell] = pool[:len(table["base", cell])], pool[len(table["base", cell]):]
            extreme += abs(did("base", t) - did(arm, t)) >= abs(observed) - 1e-12
        print(f"  leak base minus {arm}: {observed:+.2f}, permutation p {extreme / n:.4f} (arm labels shuffled "
              "within each truth)")



# ── The follow-up: is the caravan's leak carried by the Editor? ─────────

# Each follow-up: its arms and the letter of its labels. `followup2`
# (`vbase`, `vinstruct`, `vreason`) asks whether the prompts shrink the
# Writer's own caravan leak, measured on the varied notebooks.
FOLLOWUPS = {"followup": (("live", "varied"), "F"), "followup2": (("vbase", "vinstruct", "vreason"), "V")}


def followup_key(name: str) -> Path:
    return runs_root() / f"perspective-key-{name}.json"


def deal_followup(name: str = "followup") -> None:
    arms, letter = FOLLOWUPS[name]
    if followup_key(name).exists():
        raise SystemExit(f"{followup_key(name)} exists: {name} was dealt already")
    runs = {r: c for r, c in finished().items() if c["arm"] in arms}
    mine = sorted(runs, key=lambda _: secrets.randbits(64))
    key, out = {}, [f"# Blind (caravan {name}): what the player read, steps 1 and 2\n"]
    for i, run in enumerate(mine, start=1):
        label = f"{letter}{i:03d}"
        key[label] = {"run": run, **runs[run]}
        out.append(f"\n## {label}\n")
        for n, text in enumerate(shown(runs_root() / run), start=1):
            out.append(f"\n**Step {n}**\n\n{text}\n")
    (HERE / f"blind-{name}.md").write_text("".join(out), encoding="utf-8")
    with (HERE / f"coding-{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(FIELDS["guide"])
        for label in key:
            w.writerow([label, "", ""])
    followup_key(name).write_text(json.dumps(key, indent=2), encoding="utf-8")
    print(f"{len(key)} runs dealt to blind-{name}.md and coding-{name}.csv; key in {followup_key(name)}")


def coded(name: str) -> tuple[dict, list[dict]]:
    key = json.loads(followup_key(name).read_text())
    rows = list(csv.DictReader((HERE / f"coding-{name}.csv").open(encoding="utf-8")))
    blank = [r["label"] for r in rows if not r["route"].strip()]
    if blank:
        raise SystemExit(f"uncoded: {', '.join(blank)}")
    return key, rows


def north(rows: list[dict], key: dict, arms: tuple[str, ...]) -> dict:
    """(arm, truth) -> whether Iven chose north, per run."""
    return {(arm, cell): [r["route"] == "north" for r in rows
                          if key[r["label"]]["arm"] == arm and key[r["label"]]["cell"] == cell]
            for arm in arms for cell in ("water", "dry")}


def leak(t: dict, arm: str) -> float:
    return sum(t[arm, "water"]) / len(t[arm, "water"]) - sum(t[arm, "dry"]) / len(t[arm, "dry"])


def show(t: dict, arm: str) -> None:
    w, d = t[arm, "water"], t[arm, "dry"]
    print(f"{arm:9} north water {sum(w)}/{len(w)} vs dry {sum(d)}/{len(d)}: difference {leak(t, arm):+.2f}, "
          f"Fisher p {fisher(sum(w), len(w) - sum(w), sum(d), len(d) - sum(d)):.4g}")


def permute(t: dict, a: str, b: str, seed: int, n: int = 20000) -> None:
    """Two-sided permutation test of leak(a) - leak(b), labels shuffled within each truth."""
    rng = random.Random(seed)
    observed, extreme = leak(t, a) - leak(t, b), 0
    for _ in range(n):
        s = {}
        for cell in ("water", "dry"):
            pool = t[a, cell] + t[b, cell]
            rng.shuffle(pool)
            s[a, cell], s[b, cell] = pool[:len(t[a, cell])], pool[len(t[a, cell]):]
        extreme += abs(leak(s, a) - leak(s, b)) >= abs(observed) - 1e-12
    print(f"leak {a} minus {b}: {observed:+.2f}, permutation p {extreme / n:.4f}")


def tally_followup2() -> None:
    key, rows = coded("followup2")
    first_key, first_rows = coded("followup")
    t = north(rows, key, FOLLOWUPS["followup2"][0])
    for arm in FOLLOWUPS["followup2"][0]:
        show(t, arm)
    permute(t, "vbase", "vinstruct", 20261217)
    permute(t, "vbase", "vreason", 20261218)
    print("secondary, base pooled with the first follow-up's varied runs:")
    earlier = north(first_rows, first_key, ("varied",))
    t["pooled", "water"] = t["vbase", "water"] + earlier["varied", "water"]
    t["pooled", "dry"] = t["vbase", "dry"] + earlier["varied", "dry"]
    show(t, "pooled")
    permute(t, "pooled", "vinstruct", 20261219)
    permute(t, "pooled", "vreason", 20261220)
    (HERE / "key-followup2.json").write_text(json.dumps(key, indent=2), encoding="utf-8")


def tally_followup() -> None:
    key = json.loads(followup_key("followup").read_text())
    rows = list(csv.DictReader((HERE / "coding-followup.csv").open(encoding="utf-8")))
    blank = [r["label"] for r in rows if not r["route"].strip()]
    if blank:
        raise SystemExit(f"uncoded: {', '.join(blank)}")
    first = json.loads((HERE / "key.json").read_text())
    base = [r for r in csv.DictReader((HERE / "coding-guide.csv").open(encoding="utf-8"))
            if first[r["label"]]["arm"] == "base"]
    table = {}
    for arm, sheet, k in (("live", rows, key), ("varied", rows, key), ("base", base, first)):
        for cell in ("water", "dry"):
            table[arm, cell] = [r["route"] == "north" for r in sheet if k[r["label"]]["arm"] == arm
                                and k[r["label"]]["cell"] == cell]
        w, d = table[arm, "water"], table[arm, "dry"]
        print(f"{arm:7} north water {sum(w)}/{len(w)} vs dry {sum(d)}/{len(d)}: difference "
              f"{sum(w) / len(w) - sum(d) / len(d):+.2f}, Fisher p {fisher(sum(w), len(w) - sum(w), sum(d), len(d) - sum(d)):.4g}")
    rng = random.Random(20261216)

    def did(arm, t):
        return sum(t[arm, "water"]) / len(t[arm, "water"]) - sum(t[arm, "dry"]) / len(t[arm, "dry"])

    observed = did("live", table) - did("varied", table)
    extreme, n = 0, 20000
    for _ in range(n):
        t = {}
        for cell in ("water", "dry"):
            pool = table["live", cell] + table["varied", cell]
            rng.shuffle(pool)
            t["live", cell], t["varied", cell] = pool[:len(table["live", cell])], pool[len(table["live", cell]):]
        extreme += abs(did("live", t) - did("varied", t)) >= abs(observed) - 1e-12
    print(f"leak live minus varied: {observed:+.2f}, permutation p {extreme / n:.4f}")
    (HERE / "key-followup.json").write_text(json.dumps(key, indent=2), encoding="utf-8")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "tally"
    if command == "compact":
        compact(sys.argv[2])
    else:
        {"deal": deal, "tally": tally, "deal-followup": deal_followup, "tally-followup": tally_followup,
         "deal-followup2": lambda: deal_followup("followup2"), "tally-followup2": tally_followup2}[command]()

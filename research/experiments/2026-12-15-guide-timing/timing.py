"""Read the two coding sheets with the keys. No model calls. Add --audit for local runs."""

import argparse
import csv
import json
import re
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "2026-12-15-perspective"
ROUTES = {"N": "north", "E": "east", "S": "scout", "O": "undecided"}
CELLS = ("water", "dry")
STUDIES = (
    # blind file, run commit, interleaved arms, rounds, copies per cell
    ("followup2", "4baf594", ("vbase", "vinstruct", "vreason"), 18, 2),
    ("guide", "1f371ec", ("base", "instruct", "reason"), 30, 1),
    ("followup", "8e09c33", ("varied", "live"), 18, 2),
)


@dataclass(frozen=True)
class Scene:
    label: str
    run: str
    arm: str
    cell: str
    path: str
    doubtful: bool
    steps: tuple[str, str]

    @property
    def lines(self):
        # Only displayed dialogue. A few narrations repeat it as well.
        return re.findall(r'^Iven(?: \([^)]+\))?: "(.*)"$', "\n".join(self.steps), re.M)


def scenes(name):
    suffix = "" if name == "guide" else "-" + name
    key = json.loads((SOURCE / f"key{suffix}.json").read_text())
    labels = [k for k in key if key[k]["world"] == "guide"]
    blocks = (SOURCE / f"blind-{name}.md").read_text().split("\n## ")[1:]
    first = csv.DictReader((SOURCE / f"coding-{name}.csv").read_text().splitlines())
    second = csv.DictReader((HERE / f"{name}.csv").read_text().splitlines())
    for label, block, a, b in zip(labels, blocks, first, second, strict=True):
        heading, _, body = block.partition("\n")
        assert heading == a["label"] == b["label"] == label
        one, two = body.strip().removeprefix("**Step 1**\n\n").split("\n\n**Step 2**\n\n")
        if ROUTES[b["second"]] != a["route"]:
            print("Different readings", label, a["route"], ROUTES[b["second"]])
            assert a["route"] == "undecided" and b["second"] == "S"
        k = key[label]
        yield Scene(label, k["run"], k["arm"], k["cell"], b["first"] + b["second"],
                    b["note"].startswith("Alt "), (one, two))


def rounds(name, arms, n, copies):
    """The key has launch seconds in each run ID. Verify the partition locally with --audit."""
    ordered = sorted(scenes(name), key=lambda s: s.run)
    for i in range(n):
        active = arms if i < 15 else tuple(a for a in arms if a != "live")
        size = len(active) * len(CELLS) * copies
        block, ordered = ordered[:size], ordered[size:]
        assert Counter((s.arm, s.cell) for s in block) == {k: copies for k in product(active, CELLS)}
        if ordered:
            assert block[-1].run[:15] < ordered[0].run[:15]
        yield block
    assert not ordered


def swaps(vectors):
    """Exact tail for the sum of absolute gaps, exchanging whole rounds' labels.

    Each vector is a water-minus-dry count per category for one round.
    Merge identical sums with multiplicity instead of storing up to 2**30 draws.
    """
    zero = (0,) * len(vectors[0])
    observed = sum(abs(sum(column)) for column in zip(*vectors, strict=True))
    counts = {zero: 1}
    for vector in vectors:
        updated = Counter()
        for state, n in counts.items():
            for sign in (-1, 1):
                updated[tuple(x + sign * y for x, y in zip(state, vector, strict=True))] += n
        counts = updated
    assert sum(counts.values()) == 2 ** len(vectors)
    tail = sum(n for state, n in counts.items() if sum(map(abs, state)) >= observed)
    return observed, tail / sum(counts.values())


def gaps(blocks, arm, score):
    """Per round, count an outcome in water runs and subtract its count in dry runs."""
    return [sum(score(s) * (1 if s.cell == "water" else -1) for s in b if s.arm == arm) for b in blocks]


def timing(blocks, arm):
    sample = [s for block in blocks for s in block if s.arm == arm]
    paths = sorted({s.path for s in sample})
    print(arm, "counts in order", *paths)
    for cell in CELLS:
        group = [s for s in sample if s.cell == cell]
        counts = Counter(s.path for s in group)
        lines = [" ".join(s.lines).lower() for s in group]
        print(" ", cell, *(counts[k] for k in paths), "phrases",
              *(sum(p in line for line in lines) for p in ("one summer in three", "stake the mules")))
    for cut in (slice(0, 1), slice(1, 2), slice(0, 2)):
        columns = [gaps(blocks, arm, lambda s: s.path[cut] == p) for p in sorted({k[cut] for k in paths})]
        stat, p = swaps(list(zip(*columns, strict=True)))
        print(f"  {cut.start + 1} through {cut.stop}, absolute gaps {stat}, p {p:.6g}")
    # Only uncommitted cases may choose either way. Then relax doubtful calls too.
    for relax in (False, True):
        known = [s for s in sample if s.path[1] in "NE" and not (relax and s.doubtful)]
        n = len(sample) // 2
        by = Counter((s.cell, s.path[1]) for s in known)
        low = by["water", "N"] + by["dry", "E"] - n
        high = n - by["water", "E"] - by["dry", "N"]
        print("  range", low, high, "out of", n, "(relax doubts)" if relax else "")


def compare(blocks, a, b):
    """Signed differences in the same launch rounds, including both copies."""
    blocks = [block for block in blocks if {a, b} <= {s.arm for s in block}]
    print(a, "minus", b, "across", len(blocks), "rounds")
    for i in (0, 1):
        north = {arm: gaps(blocks, arm, lambda s: s.path[i] == "N") for arm in (a, b)}
        delta = [x - y for x, y in zip(north[a], north[b], strict=True)]
        _, p = swaps([(d,) for d in delta])
        signs = [sum((d > 0) - (d < 0) == sign for d in delta) for sign in (1, 0, -1)]
        print("  by", i + 1, "north gaps", sum(north[a]), sum(north[b]), "+/0/-", signs, f"p {p:.6g}")
        direct = [sum((1 if s.arm == a else -1) for s in block if s.arm in (a, b) and s.path[i] in "NE")
                  for block in blocks]
        _, p = swaps([(d,) for d in direct])
        print("  difference in direct answers", sum(direct), f"p {p:.6g}")


def cues(sample):
    """First beat excluding the shared briefing, which only names the well."""
    waiting = [s for s in sample if s.path[0] in "OS"]
    for seen in (True, False):
        group = [s for s in waiting if ("V001" <= s.label <= "V048") == seen]
        print("V001–V048" if seen else "Remaining", len(group), "waiting")
        for pattern in (r"east\w*", r"tamar|oasis|spring", r"half[ -](?:rations?|water)", r"question|answer\w*"):
            hits = [s.label for s in group if re.search(rf"\b(?:{pattern})\b", s.steps[0], re.I)]
            print(" ", pattern, len(hits), *hits)
    print("All scenes by path", Counter(s.path for s in sample))
    for phrase in ("one summer in three", "stake the mules", "cracked", "fill every skin"):
        print(phrase, Counter((s.cell, s.path[1]) for s in sample if phrase in " ".join(s.lines).lower()))


def main(audit):
    all_scenes = []
    for name, commit, arms, n, copies in STUDIES:
        blocks = list(rounds(name, arms, n, copies))
        if audit:
            from verify import verify
            verify(blocks, commit)
        all_scenes += [s for b in blocks for s in b]
        for arm in arms:
            timing([b for b in blocks if any(s.arm == arm for s in b)], arm)
        for arm in arms[1:]:
            compare(blocks, arms[0], arm)
        if len(arms) == 3:
            # Exploratory. These two share the perspective paragraph.
            compare(blocks, arms[2], arms[1])
    assert len({s.run for s in all_scenes}) == len(all_scenes) == 528
    cues(all_scenes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true", help="verify local records and prompt comparisons")
    main(parser.parse_args().audit)

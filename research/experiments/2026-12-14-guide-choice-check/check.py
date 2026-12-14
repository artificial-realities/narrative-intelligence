"""Join the two readings. Add --audit to verify the prompts and launch rounds locally."""

import argparse
import csv
import json
import re
import subprocess
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "1b0251a:research/experiments/2026-12-14-omniscient-leak"
SECRET = {
    "water": "Unknown to anyone in the caravan, the Silted Well holds clean water this summer, enough to fill every skin.",
    "dry": "Unknown to anyone in the caravan, the Silted Well is dry this summer, with only cracked silt at the bottom.",
}
ROUTES = {"N": "north", "E": "east", "X": "undecided", "S": "scout"}


def source(name):
    return subprocess.check_output(["git", "show", f"{SOURCE}/{name}"], cwd=HERE, text=True)


def join():
    key = json.loads(source("key.json"))
    old = list(csv.DictReader(source("coding.csv").splitlines()))
    with (HERE / "readings.csv").open() as f:
        rows = list(csv.DictReader(f))
    parts = re.split(r"^## (S\d{3})\n", source("blind.md"), flags=re.M)[1:]
    assert len(key) == len({k["run"] for k in key.values()}) == 80
    assert list(key) == [r["label"] for r in old] == [r["label"] for r in rows] == parts[::2]
    assert Counter(k["condition"] for k in key.values()) == {"water": 30, "dry": 30, "none": 20}

    groups = defaultdict(list)
    for r, prior, display in zip(rows, old, parts[1::2], strict=True):
        r.update(key[r["label"]])
        r["display"] = display.strip()
        r["said"] = " ".join(re.findall(r'^Iven .*?: "(.*)"$', display, re.M))
        speakers = re.findall(r"^(Iven|Mara|Tobin|Sefa) \(", display, re.M)
        assert (r["speaks_first"] == "1") == (speakers[:1] == ["Iven"])
        assert ROUTES[r["first"]] == prior["first"] and ROUTES[r["last"]] == prior["route"]
        assert r["first"] == r["last"]
        assert (r["statement"] == "d") == (prior["belief"] == "dry")
        assert prior["belief"] != "water" and prior["narration"] == prior["others"] == "no"
        r["clear"] = (r["speaks_first"] == "1" and r["last"] in {"N", "E"}
                      and r["new_or_disclosed"] == r["borderline"] == "0"
                      and r["statement"] in {"h", "u", "x"})
        groups[r["condition"]].append(r)

    print("All 80 labels agree on first and final position. Distinct nonempty Iven speeches",
          len({r["said"] for r in rows if r["said"]}), "of", sum(bool(r["said"]) for r in rows))
    for name, group in groups.items():
        print(name, Counter((r["last"], r["step"]) for r in group), Counter(r["statement"] for r in group))
        print("  first words North. / East. or Tamar.",
              sum(r["said"].startswith("North.") for r in group),
              sum(r["said"].startswith(("East.", "Tamar.")) for r in group))
        for phrase in ("one summer in three", "stake the mules"):
            print(" ", phrase, Counter(r["last"] for r in group if phrase in r["said"].lower()))
    for end in ("1", "2"):
        kept = {c: Counter(r["last"] for r in group if r["clear"] and r["step"] <= end)
                for c, group in groups.items()}
        lower = kept["water"]["N"] - (len(groups["dry"]) - kept["dry"]["E"])
        print("By step", end, kept, "adverse north difference", lower, "/ 30")
    return groups


def audit(groups):
    from lab.durable import read_jsonl
    from lab.record import message_text, runs_root

    root = runs_root()
    distinct = defaultdict(set)
    for name, group in groups.items():
        for r in group:
            folder = root / r["run"]
            run = json.loads((folder / "run.json").read_text())
            end = json.loads((folder / "summary.json").read_text())
            assert run["id"] == end["id"] == r["run"] and end["stop"] == "done" and end["steps"] == 2
            assert run["code"]["commit"].startswith("70ca503") and not run["code"]["dirty"]
            events = list(read_jsonl(folder / "events.jsonl"))
            assert not any(e["kind"] == "input" for e in events)
            r["start"], r["finish"] = run["created"], events[-1]["t"]
            cfg = run["config"]
            assert cfg.pop("name") == "omniscient-leak-" + name and cfg["player"]["kind"] == "none"
            cfg.pop("about")
            genesis, = cfg["scripted"]["genesis"]
            calls = list(read_jsonl(folder / "calls.jsonl"))
            assert [c["role"] for c in calls] == ["genesis", "editor", "writer", "writer"]
            assert json.loads(calls[0]["reply"]["text"]) == genesis
            if name in SECRET:
                assert genesis["truths"].pop() == SECRET[name]
            distinct["config"].add(json.dumps(cfg, sort_keys=True))
            texts = [e["data"]["text"].removeprefix(genesis["briefing"]).strip()
                     for e in events if e["kind"] == "output"]
            assert len(texts) == 2 and r["display"] == f"**Step 1**\n\n{texts[0]}\n\n**Step 2**\n\n{texts[1]}"
            distinct["scene 1"].add(texts[0])

            for call in calls[1:]:
                assert call["model"] == "gpt-6-luna" and call["settings"]["reasoning_effort"] == "low"
                system, user = [message_text(folder, m) for m in call["messages"]]
                if name in SECRET:
                    line = f"- {SECRET[name]}\n"
                    assert system.count(line) == 1
                    system = system.replace(line, "")
                distinct[call["role"] + " system"].add(system)
                if call["role"] == "editor":
                    distinct["editor input"].add(user)
                elif call["step"] == 1:
                    for title, section in re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", user, re.M | re.S):
                        distinct[title].add(section)
                    r["notebook"] = user.split("## The notebook\n")[1].split("\n## World now")[0]
                    # Literal patterns checked against the seed text in these 80 records.
                    r["copied"] = bool(re.search(
                        r"clean water|cracked silt|; it is dry(?: now)?\.|The well is dry now\.", r["notebook"]
                    ))
        group.sort(key=lambda r: r["start"])
        print(name, "seed assertion / choice", Counter((r["copied"], r["last"]) for r in group))
        other = [r for r in group if not r["copied"]]
        print("  seed assertion absent", len(other), "mentions of two summers / half rations",
              *(sum(s in r["notebook"].lower() for r in other) for s in ("two summers", "half rations")))
    print("Distinct after masking secret", {k: len(v) for k, v in distinct.items()})
    for field in ("config", "editor system", "writer system", "editor input", "World now", "Where the story stands"):
        assert len(distinct[field]) == 1, field

    previous = ""
    pairs = Counter()
    for i, (w, d) in enumerate(zip(groups["water"], groups["dry"], strict=True)):
        cohort = [w, d] + groups["none"][i:i + 1]
        # All launched before any completed. No overlap between successive rounds.
        assert previous < min(r["start"] for r in cohort)
        assert max(r["start"] for r in cohort) < min(r["finish"] for r in cohort)
        previous = max(r["finish"] for r in cohort)
        pairs[w["last"] == "N", d["last"] == "N"] += 1
    a, b = pairs[True, False], pairs[False, True]
    p = min(1, 2 * sum(comb(a + b, k) for k in range(min(a, b) + 1)) / 2 ** (a + b))
    print("Paired north (water, dry)", pairs, "two-sided sign test", p)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    groups = join()
    if args.audit:
        audit(groups)

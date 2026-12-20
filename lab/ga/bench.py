"""The town's benchmarks, side by side: does it still work after a change?

    python -m lab.ga.bench RUN [RUN ...]        free; reads saved runs and their interviews
    python -m lab.ga.bench RUN --json           everything, for a script
    python -m lab.ga.interview CONFIG RUN --bench   first, cents: asks the questions this reports

One column per RUN (its last save), next to the paper's numbers (Park et
al. 2023, 7.1.2: 25 people, two game days, one run). A run that continues
another (`fork_run`) counts the whole chain. Reads the newest finished
`--bench` interview of each run.

What is measured, and how far to trust it:

- news: who says they know of the party and names Sam Moore as a possible
  candidate, asked at the end and sorted by a model (interview.RULES);
  asked three times, and what they say more than half of the time counts.
  Both people who had the news from the start are counted, as in the paper.
- party: from the tiles, who was at Hobbs Cafe for at least 10 minutes
  between 17:00 and 19:00 on February 14. `told` had heard of the party in
  a conversation by then (the word party or Valentine in it), a looser
  test than being invited. `came for` counts only the minutes whose action
  names the party: Maria once spent all of it at the cafe, streaming games.
- party is over: of those who know of it, how many say at the end that it
  has taken place.
- know each other: pairs in which both say so, over all pairs. `start`
  counts pairs who each name the other in the history file, which is not
  the same question.
- met / talked: pairs ever awake in the same room; pairs who ever talked.
- repeats: stored events that repeat the same one within 10 minutes;
  thoughts that repeat an earlier one in (nearly) the same words.
- again: conversations between two people within 3 hours of their last.
- wall time and cost: the runner's, per game day. Other runs at the same
  time and the provider's load move the wall time.

One run is one roll of the dice. Compare a change with several runs.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
from collections import Counter
from itertools import combinations
from pathlib import Path

import yaml

from lab.ga.analyze import chats, load_nodes, memory, sim_of, thoughts
from lab.ga.interview import MAYOR, PARTY, WHEN
from lab.ga.run import GA
from lab.ga.view import resolve

PAPER = {"people": 25, "game days": 2, "know of the party": "13 of 25 (52%)", "name the candidate": "8 of 25 (32%)",
         "came to the party": "5 of 12 invited", "know each other, start": "17%", "know each other, end": "74%"}
NEWS = re.compile(r"\bparty\b|valentine", re.I)
HOST = "Isabella Rodriguez"
PARTY_FROM, PARTY_TO = dt.datetime(2023, 2, 14, 17), dt.datetime(2023, 2, 14, 19)
ASSETS = GA / "environment" / "frontend_server" / "static_dirs" / "assets"


def chain(run: Path) -> list[Path]:
    """`run` and the runs it continues, oldest first."""
    out = [run]
    while (before := yaml.safe_load((out[0] / "config.yaml").read_text()).get("fork_run")):
        out.insert(0, resolve(before))
    return out


def steps(runs: list[Path]):
    """Each step once, in order: a later run replaces what an earlier one
    did after the save it continued from."""
    starts = [json.loads((r / "summary.json").read_text())["start_step"] for r in runs]
    for i, run in enumerate(runs):
        end = starts[i + 1] if i + 1 < len(runs) else None
        with (run / "steps.jsonl").open(encoding="utf-8") as f:
            for line in f:
                s = json.loads(line)
                if end is None or s["step"] < end:
                    yield s


def room(place: str) -> str:
    return ":".join(place.split(":")[:2])


def meetings(all_steps) -> dict:
    """Who was awake in the same room as whom, how long each was where the
    party was and how much of it for the party, and how long the simulation
    covered."""
    met: Counter = Counter()
    party: Counter = Counter()
    joined: Counter = Counter()
    n = 0
    for s in all_steps:
        n += 1
        rooms: dict[str, list[str]] = {}
        now = dt.datetime.strptime(s["time"], "%B %d, %Y, %H:%M:%S")
        for name, p in s["personas"].items():
            if "sleep" not in (p["action"] or "") and p["at"]:
                rooms.setdefault(room(p["at"]), []).append(name)
                if PARTY_FROM <= now < PARTY_TO and p["at"].startswith("Hobbs Cafe"):
                    party[name] += 1
                    joined[name] += "party" in p["action"].lower()
        for there in rooms.values():
            met.update(frozenset(x) for x in combinations(there, 2))
    return {"met": met, "party_minutes": {k: round(v / 6) for k, v in party.items()},
            "joined_minutes": {k: round(v / 6) for k, v in joined.items()}, "steps": n}


def repeats_soon(nodes: list[dict], minutes: int = 10) -> tuple[int, int]:
    """(stored events that repeat one stored within `minutes`, stored events)"""
    last: dict[str, dt.datetime] = {}
    again = total = 0
    for n in nodes:
        if n["type"] != "event":
            continue
        t = dt.datetime.fromisoformat(n["created"])
        total += 1
        again += n["description"] in last and t - last[n["description"]] <= dt.timedelta(minutes=minutes)
        last[n["description"]] = t
    return again, total


def talk(all_nodes: dict[str, list[dict]]) -> dict:
    """Conversations, the pairs who had them, those soon after the pair's
    last one, and who had heard of the party in one before it began."""
    found = chats(all_nodes)
    last: dict[frozenset, dt.datetime] = {}
    again, told = 0, set()
    for c in found:
        pair, t = frozenset(c["between"]), dt.datetime.fromisoformat(c["created"])
        again += pair in last and t - last[pair] <= dt.timedelta(hours=3)
        last[pair] = t
        if t < PARTY_TO and any(NEWS.search(line) for _, line in c["turns"]):
            told |= pair
    return {"conversations": len(found), "pairs": set(last), "again": again, "told": told - {HOST}}


def named_in_history(history: str, people: list[str]) -> set[frozenset]:
    """Pairs who each name the other in the history file."""
    with (ASSETS / history).open(encoding="utf-8") as f:
        said = {r["Name"].strip(): r["Whisper"] for r in csv.DictReader(f)}
    return {frozenset((a, b)) for a, b in combinations(people, 2)
            if b in said.get(a, "") and a in said.get(b, "")}


def interview_of(run: Path) -> list[dict] | None:
    """The answers of the newest finished --bench interview of this run."""
    for folder in sorted(run.parent.glob("*-ga-interview*"), reverse=True):
        try:
            s = json.loads((folder / "summary.json").read_text())
        except (OSError, ValueError):
            continue
        if s.get("bench") and s["status"] == "finished" and Path(s["source"]).is_relative_to(run.resolve()):
            return [json.loads(x) for x in (folder / "answers.jsonl").read_text(encoding="utf-8").splitlines()]
    return None


def answers(rows: list[dict], people: list[str]) -> dict:
    labels: dict[tuple, list[str]] = {}
    for r in rows:
        labels.setdefault((r["agent"], r["question"]), []).append(r["label"])
    # what they say more than half of the time, else "mixed"
    said = {k: next((x for x in v if 2 * v.count(x) > len(v)), "mixed") for k, v in labels.items()}
    knows = {frozenset((a, b)) for a, b in combinations(people, 2)
             if said.get((a, f"Do you know of {b}?")) == "yes" and said.get((b, f"Do you know of {a}?")) == "yes"}
    party = {p for p in people if said.get((p, PARTY)) == "yes"}
    return {"party": party, "mayor": {p for p in people if said.get((p, MAYOR)) == "yes"}, "knows": knows,
            "over": {p for p in party if said.get((p, WHEN)) == "past"},
            "coming": {p for p in party if said.get((p, WHEN)) == "coming"},
            "unsorted": sum(v == "unsorted" for v in said.values())}


def share(part: int, whole: int) -> str:
    return f"{part} of {whole} ({part / whole:.0%})" if whole else "none"


def totals(run: Path) -> dict:
    """The run's summary; its sums are counted from the records if a spending cap or a kill ended it first."""
    s = json.loads((run / "summary.json").read_text())
    if "calls" in s:
        return s
    calls = [json.loads(line) for line in open(run / "calls.jsonl", encoding="utf-8")]
    events = Counter(json.loads(line)["event"] for line in open(run / "events.jsonl", encoding="utf-8"))
    first, last = (dt.datetime.fromisoformat(calls[i]["t"]) for i in (0, -1)) if calls else (dt.datetime.min,) * 2
    return s | {"calls": len(calls), "usd": sum(c["cost_usd"] for c in calls), "events": dict(events),
                "wall_seconds": (last - first).total_seconds()}


def bench(run: Path) -> dict:
    runs = chain(run)
    sim = sim_of(run)
    meta = json.loads((sim / "reverie" / "meta.json").read_text())
    people = meta["persona_names"]
    pairs = len(people) * (len(people) - 1) // 2
    nodes = {n: load_nodes(sim / "personas" / n) for n in people}
    where, said = meetings(steps(runs)), talk(nodes)
    days = where["steps"] / 8640
    sums = [totals(r) for r in runs]
    mem = Counter()
    for ns in nodes.values():
        mem.update({k: v for k, v in memory(ns).items() if k != "noise_share"})
    th = Counter()
    for ns in nodes.values():
        th.update(thoughts(ns))
    soon = [sum(x) for x in zip(*(repeats_soon(ns) for ns in nodes.values()))]
    came = {p for p, m in where["party_minutes"].items() if m >= 10 and p != HOST}
    history = next((h for r in runs if (h := yaml.safe_load((r / "config.yaml").read_text()).get("history"))), None)
    out = {"people": len(people), "game days": round(days, 2)}
    rows = interview_of(run)
    if rows:
        a = answers(rows, people)
        out |= {"know of the party": share(len(a["party"]), len(people)),
                "name the candidate": share(len(a["mayor"]), len(people)),
                "say the party is over": f"{len(a['over'])} of {len(a['party'])} who know"
                                         f" ({len(a['coming'])} still to come)"}
    told = said["told"]
    out["came to the party"] = f"{len(came & told)} of {len(told)} told, {len(came - told)} others"
    joined = {p for p, m in where["joined_minutes"].items() if m >= 10 and p != HOST}
    out["came for the party"] = f"{len(joined & told)} of {len(told)} told, {len(joined - told)} others"
    if dt.datetime.strptime(meta["curr_time"], "%B %d, %Y, %H:%M:%S") < PARTY_TO:
        out["came to the party"] = out["came for the party"] = f"not over yet ({len(told)} told)"
    if history:
        out["know each other, start"] = f"{len(named_in_history(history, people)) / pairs:.0%} (by their history)"
    if rows:
        out["know each other, end"] = f"{len(a['knows']) / pairs:.0%}"
        if a["unsorted"]:
            out["answers not sorted"] = a["unsorted"]
    met = set(where["met"])
    out |= {"pairs who met": share(len(met), pairs), "pairs who talked": share(len(said["pairs"]), pairs),
            "conversations per person-day": round(2 * said["conversations"] / len(people) / days, 1),
            "again within 3 hours": share(said["again"], said["conversations"]),
            "memories per person-day": round(mem["total"] / len(people) / days),
            "of them object states": f"{mem['event: object state'] / mem['total']:.0%}",
            "events repeated within 10 min": f"{soon[0] / max(soon[1], 1):.0%}",
            "thoughts per person-day": round(th["thoughts"] / len(people) / days),
            "thoughts that repeat": f"{(th['exact_repeats'] + th['near_repeats']) / max(th['thoughts'], 1):.0%}",
            "fail-safes per person-day": round(sum(s.get("events", {}).get("fallback", 0) + s.get("events", {}).get(
                "gave_up", 0) for s in sums) / len(people) / days, 1),
            "calls per person-day": round(sum(s["calls"] for s in sums) / len(people) / days),
            "wall hours per game day": round(sum(s["wall_seconds"] for s in sums) / 3600 / days, 1),
            "USD per game day": round(sum(s["usd"] for s in sums) / days, 2)}
    detail = {"party_minutes": where["party_minutes"], "told": sorted(told), "came": sorted(came),
              "joined_minutes": where["joined_minutes"], "joined": sorted(joined)}
    if rows:
        detail |= {k: sorted(a[k]) for k in ("party", "mayor", "over", "coming")}
        detail["strangers"] = sorted(" and ".join(sorted(p)) for p in met - a["knows"])
    return {"run": run.name, "bench": out, "detail": detail}


def table(results: list[dict]) -> str:
    keys = list(dict.fromkeys(k for r in results for k in r["bench"]))
    cols = [["", "paper", *(r["run"] for r in results)]]
    cols += [[k, str(PAPER.get(k, "")), *(str(r["bench"].get(k, "")) for r in results)] for k in keys]
    widths = [max(len(row[i]) for row in cols) for i in range(len(cols[0]))]
    return "\n".join("| " + " | ".join(c.ljust(w) for c, w in zip(row, widths)) + " |" for row in
                     [cols[0], ["-" * w for w in widths], *cols[1:]])


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("runs", nargs="+")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    results = [bench(resolve(r).resolve()) for r in a.runs]
    print(json.dumps(results, indent=2, ensure_ascii=False) if a.json else table(results))


if __name__ == "__main__":
    main()

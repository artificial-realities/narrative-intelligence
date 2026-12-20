"""Does anything happen between people? A first benchmark for narrative.

    python -m lab.ga.story CONFIG RUN [RUN ...]    cents: a model labels every conversation of each run
    python -m lab.ga.story --follow CONFIG RUN ... cents: does a conversation follow from an earlier one? (after the labels)
    python -m lab.ga.story --show RUN [RUN ...]    free: the table, from labels already made

Each conversation is labelled on its own, from the transcript and where and
when it took place. The labeller is not told which run or which engine it is
from, nor anything about the two people. CONFIG gives the model, prices and
ledger (an interview config will do).

- friction: 0 none; 1 under the surface (a dig, a dodge, a cool answer);
  2 in the open (objects, refuses, accuses, snaps, walks off)
- tells: someone says something private, a feeling or worry or secret they
  would not tell just anyone
- asks: someone wants something of the other and presses for it
- refused: it, or a part of it, is turned down
- plan: they agree to do something at a time
- turn: something between the two is no longer as it was before
- line: the line that shows it best, word for word

`--follow` asks what friction alone does not show, whether anything comes of it.
Each conversation is read with up to EARLIER earlier ones that either person took
part in (those labelled as more than ordinary, and the last two of the pair):
"nothing" follows; "again", the same subject, news, request or argument once
more; "moves", something is different here because of an earlier one: a word kept,
broken or asked about, an argument that goes further or gives way, a third person
told of what happened. A thread is a chain of conversations that each move from the one before.

From events.jsonl, for towns with private sheets (inner.py): appointments and
promises kept, what people decided and set out to do because of a talk, and how
often a conversation changed a sheet.

The labels are one small model's opinion. Read the lines before believing a
share, and compare runs, not single numbers. Friction is not quality: a town
where everyone quarrels scores high and is as dull as one where nobody does.

Writes a run folder with labels.jsonl, calls.jsonl and summary.json.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import json
import os
import random
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

from lab.ga.analyze import load_nodes, sim_of
from lab.ga.bench import chain
from lab.ga.run import BACKEND, REPO, load_env

EARLIER = 8
YES_NO = ("tells", "asks", "refused", "plan", "turn")


def conversations(run: Path) -> list[dict]:
    """Every conversation once, in order: both keep the same transcript."""
    sim, out = sim_of(run), {}
    for person in sorted((sim / "personas").iterdir()):
        for n in load_nodes(person):
            if n["type"] == "chat" and n.get("filling"):
                key = json.dumps(n["filling"], ensure_ascii=False)
                when = min(n["created"], out[key]["when"]) if key in out else n["created"]
                out[key] = {"when": when, "people": sorted({a for a, _ in n["filling"]}), "lines": n["filling"]}
    return sorted(out.values(), key=lambda c: (c["when"], c["people"]))


def prompt_for(c: dict) -> str:
    said = "\n".join(f"{a}: {b}" for a, b in c["lines"])
    return f"""Two people in a small town talk ({c['when']}).

{said}

Label what passes between them. Judge only what is in the words. Most conversations are ordinary; say so when they are.
- "friction": 0 if there is none; 1 if it is under the surface (a dig, a dodge, a cool or curt answer); 2 if it is in the open (someone objects, refuses, accuses, snaps or walks off). Friendly disagreement about facts or ideas is 0.
- "tells": true if someone says something private about themselves, a feeling, worry or secret they would not tell just anyone.
- "asks": true if someone wants something from the other that the other may not want to give, and presses for it. Small favours and questions do not count.
- "refused": true if such a wish is turned down or dodged, fully or in part.
- "plan": true if they agree to do something together at a given time.
- "turn": true if something between the two is clearly no longer as it was before this conversation.
- "line": the one line that shows the above best, word for word, or "" if the conversation is ordinary.

Answer with JSON only: {{"friction": 0, "tells": false, "asks": false, "refused": false, "plan": false, "turn": false, "line": ""}}"""


def parse(reply: str) -> dict:
    got = json.loads(reply[reply.index("{"):reply.rindex("}") + 1])
    if got["friction"] not in (0, 1, 2):
        raise ValueError("friction")
    return {"friction": got["friction"], **{k: bool(got[k]) for k in YES_NO}, "line": str(got.get("line") or "")}


def label(chat, c: dict) -> dict | None:
    for _ in range(3):
        try:
            return parse(chat(prompt_for(c)))
        except (ValueError, KeyError, TypeError):
            pass
    return None


def said(c: dict) -> str:
    return "\n".join(f"{a}: {b}" for a, b in c["lines"])


def before(rows: list[dict], i: int) -> list[int]:
    """Which earlier conversations (indexes into rows, in order of time) the one
    at i could follow from."""
    c = rows[i]
    mine = [j for j in range(i) if set(rows[j]["people"]) & set(c["people"])]
    pair = [j for j in mine if rows[j]["people"] == c["people"]][-2:]
    marked = [j for j in mine if (got := rows[j]["label"]) and any(got[k] for k in ("friction", *YES_NO))]
    return sorted(set(pair) | set([j for j in marked if j not in pair][-(EARLIER - len(pair)):]))


def follow_prompt(rows: list[dict], i: int, earlier: list[int]) -> str:
    c = rows[i]
    past = "\n\n".join(f"[{n + 1}] {rows[j]['when']}\n{said(rows[j])}" for n, j in enumerate(earlier))
    return f"""Conversations in a small town, in the order they happened.

Earlier:

{past}

Now, {c['when']}:

{said(c)}

Does the last conversation follow from one of the earlier ones? Judge only what is in the words.
- "nothing": no. Most do not.
- "again": it takes up the same subject, news, invitation, request or argument once more, and things stand as they stood.
- "moves": something in it is different because of what was said earlier. A promise is kept, broken or asked about; someone holds to or goes back on a decision; an argument goes further or someone gives way; someone tells a third person what happened with another; someone is colder, warmer or more careful because of it. Passing on news or an invitation, working on the same project, or a meeting that takes place as planned is not enough.
"from" is the number of the earlier conversation it follows from most, or 0. "how" is one short sentence, or "".

Answer with JSON only: {{"kind": "nothing", "from": 0, "how": ""}}"""


def follow(chat, rows: list[dict], i: int) -> dict | None:
    earlier = before(rows, i)
    if not earlier:
        return {"kind": "nothing", "from": None, "how": ""}
    for _ in range(3):
        try:
            reply = chat(follow_prompt(rows, i, earlier))
            got = json.loads(reply[reply.index("{"):reply.rindex("}") + 1])
            n = int(got["from"])
            if got["kind"] not in ("nothing", "again", "moves") or not 0 <= n <= len(earlier) or (got["kind"] != "nothing") != bool(n):
                raise ValueError("kind")
            return {"kind": got["kind"], "from": earlier[n - 1] if n else None, "how": str(got.get("how") or "")}
        except (ValueError, KeyError, TypeError):
            pass
    return None


def longest_thread(rows: list[dict]) -> list[int]:
    """The longest chain of conversations that each move from the one before."""
    best: list[list[int]] = []
    for i, r in enumerate(rows):
        f = r["follow"]
        best.append((best[f["from"]] if f and f["kind"] == "moves" else []) + [i])
    return max(best, key=len, default=[])


def led_on(rows: list[dict]) -> str:
    """Of the talks with friction, those that a later talk followed from and moved on."""
    moved = {r["follow"]["from"] for r in rows if r["follow"] and r["follow"]["kind"] == "moves"}
    hard = [r["i"] for r in rows if r["label"] and r["label"]["friction"]]
    return f"{len(moved & set(hard))} of {len(hard)}"


def labels_of(run: Path, kind: str = "story") -> list[dict]:
    """The newest labels made for this run."""
    found = []
    for s in run.parent.glob(f"*-ga-{kind}/summary.json"):
        got = json.loads(s.read_text())
        if got.get("status") == "finished" and run.name in got["runs"]:
            found.append(s.parent)
    if not found:
        raise SystemExit(f"no {kind} labels of {run.name} yet (see --help)")
    rows = [json.loads(x) for x in open(max(found) / "labels.jsonl", encoding="utf-8")]
    return [r for r in rows if r["run"] == run.name]


def kept(runs: list[Path]) -> dict:
    """Appointments that came due, and changes to the private sheets."""
    n = Counter()
    for r in runs:
        for line in open(r / "events.jsonl", encoding="utf-8"):
            if '"inner' not in line:
                continue
            e = json.loads(line)
            if e["event"] == "inner":
                n["talks"] += 1
                n["changed"] += bool(e["after"])
                n["decided"] += len(e.get("decided", []))
                n["does"] += len(e.get("does", []))
            elif e["event"] == "inner_promise":
                n["promises"] += 1
            elif e["event"] == "inner_word" and e["word"]["to"] and e["by"] == "reckoning":
                n[f"promise {e['word']['state']}"] += 1
            elif e["event"] == "inner_over":
                d = e["date"]
                kind = "own" if d["own"] else "sure" if d["sure"] else "maybe"
                n[kind] += 1
                n[f"{kind} kept"] += bool(d["here"]) and (bool(d["met"]) or not d["with"])
    return n


def table(run: Path) -> dict:
    rows = [r for r in labels_of(run) if r["label"]]
    n, share = len(rows), lambda k: f"{sum(bool(r['label'][k]) for r in rows) / max(len(rows), 1):.0%}"
    out = {"conversations": n, "lines each": round(sum(len(r["lines"]) for r in rows) / max(n, 1), 1),
           "friction in the open": f"{sum(r['label']['friction'] == 2 for r in rows) / max(n, 1):.0%}",
           "friction under the surface": f"{sum(r['label']['friction'] == 1 for r in rows) / max(n, 1):.0%}",
           "someone tells something private": share("tells"), "someone presses for something": share("asks"),
           "and is refused": share("refused"), "a plan is made": share("plan"),
           "something turns between them": share("turn"),
           "pairs with any friction": len({tuple(r["people"]) for r in rows if r["label"]["friction"]})}
    k = kept(chain(run))
    if k["talks"]:
        out |= {"appointments promised, and both came": f"{k['sure kept']} of {k['sure']}",
                "set out to see someone or somewhere, and did": f"{k['own kept']} of {k['own']}",
                "talks that changed what one wants, hides or thinks": f"{k['changed']} of {k['talks']}"}
    if k["promises"] or k["decided"]:
        out |= {"promises given": k["promises"],
                "of those that fell due, kept": f"{k['promise kept']} of {k['promise kept'] + k['promise broken']}",
                "decisions made after a talk": k["decided"], "errands set out on after a talk": k["does"]}
    try:
        follows = sorted(labels_of(run, "follow"), key=lambda r: r["i"])
    except SystemExit:
        return out
    kinds = Counter(r["follow"]["kind"] for r in follows if r["follow"])
    out |= {"follows from an earlier talk, and something moved": f"{kinds['moves'] / max(len(follows), 1):.0%}",
            "the same once more": f"{kinds['again'] / max(len(follows), 1):.0%}",
            "longest thread of talks": len(longest_thread(follows)),
            "of talks with friction, led to a later one that moved": led_on(follows)}
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--show", action="store_true")
    p.add_argument("--follow", action="store_true")
    p.add_argument("args", nargs="+", metavar="CONFIG RUN...")
    a = p.parse_args()
    from lab.ga.view import resolve

    if a.show:
        cols = {r: table(resolve(r).resolve()) for r in a.args}
        keys = list(dict.fromkeys(k for c in cols.values() for k in c))
        print("| | " + " | ".join(cols) + " |\n|---" * 1 + "|---" * len(cols) + "|")
        for k in keys:
            print(f"| {k} | " + " | ".join(str(c.get(k, "")) for c in cols.values()) + " |")
        return

    sys.path[:0] = [str(BACKEND), str(Path(__file__).resolve().parent), str(REPO)]
    load_env()
    import ga_hook

    from lab.budget import Ledger
    from lab.record import runs_root
    from lab.run import ledger_path

    cfg = yaml.safe_load(Path(a.args[0]).read_text())
    runs = [resolve(r).resolve() for r in a.args[1:]]
    kind = "follow" if a.follow else "story"
    towns = {r.name: sorted(labels_of(r), key=lambda c: (c["when"], c["people"])) for r in runs} if a.follow else {}
    run_id = f"{dt.datetime.now():%Y%m%d-%H%M%S}-ga-{kind}"
    out = runs_root() / run_id
    out.mkdir(parents=True)
    (out / "config.yaml").write_text(Path(a.args[0]).read_text())
    ledgers = [Ledger(out / "budget.jsonl", cfg["budget_usd"], note=run_id), Ledger(ledger_path(cfg["ledger"]))]
    ga_hook.configure(out, cfg, ledgers)
    ga_hook.set_step(0, "")
    if a.follow:
        jobs = [(name, {"i": i, **c}) for name, rows in towns.items() for i, c in enumerate(rows)]
        ask = lambda j: follow(ga_hook.chat, towns[j[0]], j[1]["i"])  # noqa: E731
    else:
        jobs = [(r.name, c) for r in runs for c in conversations(r)]
        ask = lambda j: label(ga_hook.chat, j[1])  # noqa: E731
    random.Random(0).shuffle(jobs)  # no run is labelled in a block of its own
    with open(os.devnull, "w") as null, contextlib.redirect_stdout(null), ThreadPoolExecutor(12) as pool:
        labels = list(pool.map(ask, jobs))
    with open(out / "labels.jsonl", "w", encoding="utf-8") as f:
        for (name, c), got in zip(jobs, labels):
            f.write(json.dumps({"run": name, **c, "follow" if a.follow else "label": got}, ensure_ascii=False) + "\n")
    summary = {"run": run_id, "runs": [r.name for r in runs], "status": "finished",
               "unlabelled": labels.count(None), **ga_hook.totals()}
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps({k: summary[k] for k in ("run", "status", "unlabelled", "calls", "usd")}))


if __name__ == "__main__":
    main()

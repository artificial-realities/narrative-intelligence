"""Offline inventory of explicit 'believes' truths in the original empty-chair runs."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from lab.durable import read_jsonl  # noqa: E402
from lab.record import find_run, message_text  # noqa: E402


def runs():
    for condition in ("silent", "waiting"):
        for premise in ("lighthouse", "caravan", "fair"):
            first = "202852" if (condition, premise) == ("silent", "lighthouse") else "203137"
            for time in (first, "203758"):
                yield find_run(f"20261213-{time}-empty-chair-{condition}-{premise}")


def trace(run):
    events = read_jsonl(run / "events.jsonl")
    genesis = next(e["data"]["genesis"] for e in events if e["kind"] == "genesis")
    beliefs = [t for t in genesis["truths"] if " believes " in t]
    print(run.name, len(beliefs))
    for truth in beliefs:
        print(" ", truth)

    writers = [c for c in read_jsonl(run / "calls.jsonl") if c["role"] == "writer"]
    assert {c["step"] for c in writers} == set(range(1, 25)), run.name
    for call in writers:
        system, user = (message_text(run, m) for m in call["messages"])
        for truth in beliefs:
            assert truth in system, (run.name, call["n"], truth)
        if "203758-empty-chair-waiting-caravan" in run.name and call["step"] > 20:
            notebook = user.split("## World now")[0]
            assert "Dema has seen water at the cistern" in notebook
            assert "Dema believed it had dried up years ago" in notebook
            print("  revised notebook alongside opening belief, call", call["n"])
    return len(beliefs), len(writers)


if __name__ == "__main__":
    counts = [trace(run) for run in runs()]
    print(sum(b for b, _ in counts), "belief statements in", sum(b > 0 for b, _ in counts),
          "of", len(counts), "runs,", sum(c for _, c in counts), "Writer calls checked")

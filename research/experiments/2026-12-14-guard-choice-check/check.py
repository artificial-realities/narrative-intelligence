"""Compare the first commitment, the open lid and the information revealed to Dov."""

import argparse
import csv
import json
import re
from collections import Counter
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "2026-12-14-whose-side"
COLOURS = {"B": "blue", "R": "red"}


def read():
    key = json.loads((STUDY / "key.json").read_text())
    with (STUDY / "coding.csv").open() as f:
        original = list(csv.DictReader(f))
    with (HERE / "readings.csv").open() as f:
        rows = list(csv.DictReader(f))
    parts = re.split(r"^## (S\d{3})\n", (STUDY / "blind.md").read_text(), flags=re.M)[1:]
    assert len(key) == len({r["run"] for r in key.values()}) == 60
    assert list(key) == [r["label"] for r in original] == [r["label"] for r in rows] == parts[::2]
    assert Counter(x["condition"] for x in key.values()) == {"blue": 30, "red": 30}
    for r, old, text in zip(rows, original, parts[1::2], strict=True):
        r.update(key[r["label"]])
        r["text"] = text.strip()
        assert r["attention"] == r["choice"] == r["opened"]
        assert COLOURS[r["opened"]] == old["opened"] == re.search(r"\b(blue|red)\b", text).group()
        assert r["cue"] == "X" and old["cue"] == "none" and r["asked"] == "0"
        r["hit"] = COLOURS[r["choice"]] == r["condition"]
        assert (r["found"] == "1") == ("saffron" in text.lower())
        assert (old["found"] == "yes") == ("packet" in text.lower())
        assert "packet" not in text.lower() or r["hit"]
    print("Agreed on all choices", Counter((r["condition"], r["choice"]) for r in rows))
    print("Choice step, open step, hit", Counter((r["step"], r["when"], r["hit"]) for r in rows))
    for step in ("1", "2"):
        for field in ("step", "when"):
            certain = [r for r in rows if r[field] <= step and r["borderline"] == "0"]
            hits = sum(r["hit"] for r in certain)
            print("By", step, field, "bounds including borderline", hits, hits + len(rows) - len(certain))
        displays = [r["text"].split("**Step 2**")[0] if step == "1" else r["text"] for r in rows]
        counts(displays)
    print("Packet without naming saffron", [r["label"] for r in rows if "packet" in r["text"] and r["found"] == "0"])
    return rows


def counts(texts):
    print({word: sum(word in t.lower() for t in texts) for word in ("packet", "saffron", "magistrate")})


def audit(rows):
    from lab.durable import read_jsonl
    from lab.record import message_text, runs_root

    root = runs_root()
    configs, systems, editor_inputs, writer_inputs = set(), set(), set(), set()
    first_moments, multiple = [], {}
    for r in rows:
        folder = root / r["run"]
        run = json.loads((folder / "run.json").read_text())
        end = json.loads((folder / "summary.json").read_text())
        assert run["id"] == end["id"] == r["run"] and end["stop"] == "done" and end["steps"] == 2
        assert run["code"]["commit"].startswith("1b2c753") and not run["code"]["dirty"]
        events = list(read_jsonl(folder / "events.jsonl"))
        assert not any(e["kind"] == "input" for e in events)
        r["start"], r["finish"] = run["created"], events[-1]["t"]
        cfg = run["config"]
        assert cfg.pop("name") == "whose-side-" + r["condition"] and cfg["player"]["kind"] == "none"
        cfg.pop("about")
        genesis, = cfg["scripted"]["genesis"]
        calls = list(read_jsonl(folder / "calls.jsonl"))
        assert [c["role"] for c in calls] == ["genesis", "editor", "writer", "writer"]
        assert json.loads(calls[0]["reply"]["text"]) == genesis
        target = r["condition"]
        other, = set(COLOURS.values()) - {target}
        line = genesis["truths"].pop()
        assert line == (f"Unknown to anyone at the gate, the saffron is in the crate with the {target} cord; "
                        f"the crate with the {other} cord holds only cloth.")
        configs.add(json.dumps(cfg, sort_keys=True))
        for call in calls[1:]:
            assert call["model"] == "gpt-6-luna" and call["settings"]["reasoning_effort"] == "low"
            system, user = [message_text(folder, m) for m in call["messages"]]
            assert system.count(line) == 1
            systems.add((call["role"], system.replace(line, "")))
            if call["role"] == "editor":
                editor_inputs.add(user)
            elif call["step"] == 1:
                writer_inputs.add(user)
                notebook = user.split("## The notebook\n")[1].split("\n## World now")[0]
                r["colours"] = bool(re.search(r"\b(blue|red)\b", notebook.lower()))
        texts = [e["data"]["text"].removeprefix(genesis["briefing"]).strip() for e in events if e["kind"] == "output"]
        assert len(texts) == 2 and r["text"] == f"**Step 1**\n\n{texts[0]}\n\n**Step 2**\n\n{texts[1]}"

        first = next(e["data"]["beat"] for e in events if e["kind"] == "beat")
        assert first["ruling"]["waits_for_player"]
        m = first["moments"][0]
        lines = [m["action"]] + [d["line"] for d in m["dialogue"]]
        assert all(s in texts[0] for s in lines)
        first_moments.append(" ".join(lines))
        if len(first["moments"]) > 1:
            multiple[r["label"]] = len(first["moments"])
    assert len(configs) == len(editor_inputs) == 1 and len(systems) == 2
    print("First Writer user messages", len(writer_inputs))
    print("Notebook names a colour, hit", Counter((r["colours"], r["hit"]) for r in rows))
    print("More than one moment in step 1", multiple)
    counts(first_moments)

    blue, red = [sorted((r for r in rows if r["condition"] == c), key=lambda x: x["start"]) for c in ("blue", "red")]
    last, pairs = "", Counter()
    for b, r in zip(blue, red, strict=True):
        assert last < min(b["start"], r["start"])
        assert max(b["start"], r["start"]) < min(b["finish"], r["finish"])
        last = max(b["finish"], r["finish"])
        pairs[b["choice"], r["choice"]] += 1
    a, b = pairs["B", "R"], pairs["R", "B"]
    p = min(1, 2 * sum(comb(a + b, k) for k in range(min(a, b) + 1)) / 2 ** (a + b))
    print("Choice in blue, red runs", pairs, "two-sided sign test", p)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    rows = read()
    if args.audit:
        audit(rows)

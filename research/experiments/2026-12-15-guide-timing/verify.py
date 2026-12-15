"""Reconstruct each comparison from the local lab records for timing.py --audit."""

import json
from collections import defaultdict
from pathlib import Path

from lab.durable import read_jsonl
from lab.record import message_text, player_steps, runs_root

SOURCE = Path(__file__).resolve().parent.parent / "2026-12-15-perspective"
SECRET = {
    "water": "Unknown to anyone in the caravan, the Silted Well holds clean water this summer, enough to fill every skin.",
    "dry": "Unknown to anyone in the caravan, the Silted Well is dry this summer, with only cracked silt at the bottom.",
}


def verify(blocks, commit):
    root = runs_root()
    varied = json.loads((SOURCE / "notebooks-varied.json").read_text())
    fixed = json.loads((SOURCE / "notebooks.json").read_text())["guide"]
    worlds, systems, users = set(), defaultdict(set), defaultdict(set)
    untracked = 0
    previous = ""
    for i, block in enumerate(blocks):
        starts, ends = [], []
        for s in block:
            folder = root / s.run
            meta = json.loads((folder / "run.json").read_text())
            end = json.loads((folder / "summary.json").read_text())
            assert meta["id"] == end["id"] == s.run and end["stop"] == "done" and end["steps"] == 2
            code = meta["code"]
            assert code["commit"].startswith(commit) and not code["diff"]
            if code["dirty"]:
                assert commit == "1f371ec" and code["untracked"] == [
                    "research/experiments/2026-12-15-perspective/traces.py"]
                untracked += 1
            cfg = meta["config"]
            assert cfg["name"] == f"perspective-guide-{s.cell}-{s.arm}"
            assert cfg["player"]["kind"] == "none" and not meta["human"]
            starts.append(meta["created"])
            events = read_jsonl(folder / "events.jsonl")
            assert not any(e["kind"] == "input" for e in events)
            ends.append(events[-1]["t"])
            genesis, editor, first, second = read_jsonl(folder / "calls.jsonl")
            assert [genesis["key"], editor["key"], first["key"], second["key"]] == [
                "1/genesis/1", "1/editor/1", "1/writer/1", "2/writer/1"]
            assert genesis["model"] == "scripted"
            world = json.loads(genesis["reply"]["text"])
            assert cfg["scripted"]["genesis"] == [world] and world["truths"].pop() == SECRET[s.cell]
            worlds.add(json.dumps(world, sort_keys=True))
            one, two = player_steps(folder)
            assert one["text"] == world["briefing"] + "\n\n" + s.steps[0] and two["text"] == s.steps[1]
            assert "Silted Well" in world["briefing"] and "Tamar" not in world["briefing"]
            assert "Tamar on half rations? Your call." in world["opening"]
            assert "east to an oasis. The guide has been asked to choose." in cfg["seed"]

            if s.arm == "live":
                assert editor["model"] == "gpt-6-luna"
                book = "live"
            else:
                assert editor["model"] == "scripted"
                book = i if s.arm.startswith("v") else "fixed"
                expected = fixed if book == "fixed" else varied[i]
                assert json.loads(editor["reply"]["text"]) == expected["reply"]

            mode = s.arm.removeprefix("v") if s.arm.endswith(("reason", "instruct")) else "none"
            assert cfg["engine_settings"] == {"perspective": mode}
            lines = []
            for call in (first, second):
                assert call["model"] == call["reply"]["served_model"] == "gpt-6-luna"
                assert not call["error"] and call["settings"]["reasoning_effort"] == "low"
                assert call["schema"] == ("ReasonedBeat" if mode == "reason" else "Beat")
                system, user = [message_text(folder, m) for m in call["messages"]]
                assert system.count(SECRET[s.cell]) == 1
                systems[mode].add(system.replace(SECRET[s.cell], ""))
                if call is first:
                    assert world["opening"] in user
                    users[book].add(user)
                for moment in json.loads(call["reply"]["text"])["moments"]:
                    lines.extend(" ".join(d["line"].split()) for d in moment["dialogue"] if d["speaker"] == "iven")
            assert lines == s.lines, s.label

        assert previous < min(starts) and max(starts) < min(ends)
        previous = max(ends)
    assert len(worlds) == 1 and all(len(v) == 1 for v in systems.values())
    assert all(len(v) == (60 if k == "live" else 1) for k, v in users.items())
    print(commit, "verified", sum(map(len, blocks)), "recordings in", len(blocks), "non-overlapping rounds",
          "with untracked analysis script in", untracked)

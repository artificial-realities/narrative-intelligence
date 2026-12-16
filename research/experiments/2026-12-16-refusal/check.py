"""From the root, PYTHONPATH=. python research/experiments/2026-12-16-refusal/check.py

Screen the original records. Add --replay to write free lab replays.
Only compare changed prompts through the first divergence.
"""

import argparse
import asyncio
import json
import random
from collections import Counter
from pathlib import Path

from engine.baseline.world import WorldModel
from lab.config import RunConfig
from lab.record import message_text, player_steps, read_jsonl, runs_root
from lab.run import run

FAIR = "20261215-215129-director-homebody-fair-fronts"


def screen(folder: Path, counts: Counter) -> None:
    states = read_jsonl(folder / "states.jsonl")
    assert len(states) == 40
    for event in read_jsonl(folder / "events.jsonl"):
        if event["kind"] not in ("world_plan", "world"):
            continue
        step = event["step"]
        # Prior end-of-step names, opening state for step 1.
        world = WorldModel.model_validate(states[max(0, step - 2)]["state"]["world"])
        counts[event["kind"]] += 1
        for key in ("agendas", "events"):
            for item in event["data"].get(key, []):
                counts[key] += 1
                actor = world.resolve(item["who"])
                if actor and actor.id == world.protagonist:
                    print(folder.name, step, key, actor.id)


async def compare(folder: Path, mode: str) -> None:
    config = RunConfig.model_validate(json.loads((folder / "run.json").read_text())["config"])
    config.name = f"ownership-{mode}"
    config.engine_settings["world_ownership"] = mode
    changed = folder.name == FAIR and mode != "unchecked"
    if changed:
        config.steps = 12
    replay = await run(config, kind="replay", parent=folder, quiet=True)
    print(folder.name, replay.name, flush=True)
    summary = json.loads((replay / "summary.json").read_text())
    assert summary["stop"] == "done" and summary["usd"] == 0
    if not changed:
        assert summary["divergence"] is None
        assert player_steps(folder) == player_steps(replay)
        assert read_jsonl(folder / "states.jsonl") == read_jsonl(replay / "states.jsonl")
        return

    assert summary["divergence"]["recorded_call"] == 33
    original = read_jsonl(folder / "calls.jsonl")[32]
    current = next(c for c in read_jsonl(replay / "calls.jsonl") if c["replayed_from"]["call"] == 33)
    before = message_text(folder, original["messages"][1])
    after = message_text(replay, current["messages"][1])
    line, = (s for s in before.splitlines() if s.startswith("- `mara_vennel`, who wants"))
    replacement = line.replace("`mara_vennel`", "`mara_venn`") + "\n" if mode == "restore" else ""
    assert after == before.replace(line + "\n", replacement)


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    folders = sorted(p for p in runs_root().glob("20261215-21*-director-*-*-*") if (p / "states.jsonl").is_file())
    assert len(folders) == 24
    home = [p for p in folders if "-homebody-" in p.name]
    random.Random(163).shuffle(home)
    for letter, folder in zip("ABCDEFGHIJKL", home, strict=True):
        print(letter, folder.name)
    counts = Counter()
    for folder in folders:
        screen(folder, counts)
    print(counts)
    if args.replay:
        await compare(runs_root() / FAIR, "unchecked")
        await compare(runs_root() / FAIR, "veto")
        for folder in folders:
            await compare(folder, "restore")


if __name__ == "__main__":
    asyncio.run(main())

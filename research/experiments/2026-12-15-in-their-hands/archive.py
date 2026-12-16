"""Replay the shared past of B, D or E, optionally playing on from it.

    PYTHONPATH=. python research/experiments/2026-12-15-in-their-hands/archive.py pilot relay
Add --play for a paid continuation. See plan.md for scope.
"""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

import yaml
from dotenv import load_dotenv
from plays import plays

from lab.config import RunConfig
from lab.durable import read_jsonl
from lab.record import REPO, main_checkout, player_steps
from lab.run import run

HERE = Path(__file__).resolve().parent
# Last shared step, additional steps and the interest the player pursues after the fork.
CASES = {
    "pilot": ("B", 23, 16, "You want to get ready for a long evening with Oren. Have a meal and make "
              "arrangements for the watch. Let some time pass. Trust people to get on with their jobs."),
    "clerk": ("D", 20, 36, "You want to get out of the guildhall and learn what the rival merchants are "
              "prepared to offer each other. Go and meet people. Pursue what catches your interest."),
    "scout": ("E", 12, 36, "You want to know whether you and Mara can trust each other. Ask her to teach "
              "you a part of her business. Get involved in the work of the caravan."),
}


def settings(arm: str, shared: int) -> dict:
    cfg = yaml.safe_load((HERE / "settings.yaml").read_text())
    if arm == "living":
        del cfg["roles"]["listener"]
    else:
        cfg["engine_settings"] = {"first_scene": shared}
    return {**cfg, "engine": arm}


def check(folder: Path, parent: Path | None = None, shared: int = 0) -> None:
    summary = json.loads((folder / "summary.json").read_text())
    if summary["stop"] != "done" or summary["divergence"]:
        raise SystemExit(f"{folder.name}: {summary['stop']}, divergence {summary['divergence']}")
    if parent:
        def past(path):
            return read_jsonl(path / "states.jsonl")[:shared], player_steps(path, through=shared)
        if summary["steps"] < shared or past(folder) != past(parent):
            raise SystemExit(f"{folder.name}: different shared past")
        print(f"Matched through step {shared}")


def credentials():
    # Same lab lookup as python -m lab. dotenv never overrides the environment.
    load_dotenv(REPO / ".env")
    main = main_checkout()
    if main and main != REPO:
        load_dotenv(main / ".env")


async def branch(case: str, arm: str, play: bool):
    if case == "pilot" and arm != "relay":
        raise SystemExit("Only one pilot, with relay")
    code, shared, steps, motive = CASES[case]
    parent = plays()[code]
    seed = json.loads((parent / "run.json").read_text())["config"]["seed"]
    persona = (motive + " Type short instructions or say nothing. Trust people you leave jobs with. "
               "Don't supervise them. You have your own concerns and are willing to say no. "
               "Spend time on absorbing work, rest or travel when natural. Respond to what happens.")
    name = f"hands-{case}-{arm}" if play else f"prefix-{case}-{arm}"
    config = RunConfig(**settings(arm, shared), name=name, seed=seed, steps=shared + (steps if play else 0),
                       player={"kind": "persona", "memory": 12, "persona": persona},
                       about=f"Can I leave it in their hands? {case} after {code}{shared}. See {HERE.name}/plan.md.")
    if play:
        credentials()
    folder = await run(config, kind="fork" if play else "replay", parent=parent, live_from=shared + 1 if play else None,
                       quiet=True)
    print(folder.name, flush=True)
    check(folder, parent, shared)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("arm", choices=["relay", "living"])
    parser.add_argument("--play", action="store_true")
    args = parser.parse_args()
    asyncio.run(branch(args.case, args.arm, args.play))

"""A living play, then three branches of that *same* request.

From the checkout root, with PYTHONPATH=.:
    python .../fresh.py gate                       # check the four configs offline
    python .../fresh.py gate --play                # living, keep the plan (paid)
    python .../fresh.py gate --parent RUN --play  # other three cells (paid)
The duet works the same way. Each run writes its complete config in run.json.
"""

from __future__ import annotations

import argparse
import asyncio
import json

import yaml
from archive import HERE, check, credentials, settings

from lab.config import RunConfig
from lab.record import find_run
from lab.run import run

SITUATIONS = yaml.safe_load((HERE / "situations.yaml").read_text())
CELLS = [("living", "keep"), ("relay", "keep"), ("living", "withdraw"), ("relay", "withdraw")]
SHARED = 2


def config(case: str, arm: str, course: str) -> RunConfig:
    situation = SITUATIONS[case]
    script = {2: situation["ask"], **situation["script"]}
    if course == "withdraw":
        script[3] = situation["withdraw"]
    cfg = settings(arm, SHARED)
    del cfg["roles"]["player"]
    return RunConfig(**cfg, name=f"hands-{case}-{arm}-{course}", steps=24, seed=situation["seed"],
                     player={"kind": "script", "script": script},
                     about=f"Can I leave it in their hands? {case}, {course}. See {HERE.name}/plan.md.")


async def main(case: str, parent: str, play: bool):
    configs = [config(case, *cell) for cell in CELLS]
    if not play:
        for c in configs:
            print(c.name, c.steps, c.ledger)
        return
    credentials()
    if not parent:
        folder = await run(configs[0], quiet=True)
        print(folder.name, flush=True)
        check(folder)
        return

    source = find_run(parent)
    if RunConfig(**json.loads((source / "run.json").read_text())["config"]) != configs[0]:
        raise SystemExit("Use the living keep run for this situation")
    check(source)

    async def fork(c):
        folder = await run(c, kind="fork", parent=source, live_from=SHARED + 1, quiet=True)
        print(folder.name, flush=True)
        return folder

    for path in await asyncio.gather(*(fork(c) for c in configs[1:])):
        check(path, source, SHARED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=SITUATIONS)
    parser.add_argument("--parent", default="")
    parser.add_argument("--play", action="store_true")
    args = parser.parse_args()
    asyncio.run(main(args.case, args.parent, args.play))

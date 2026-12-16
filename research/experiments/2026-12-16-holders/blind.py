"""Write blinded copies of runs for reading: each run under a random code,
with the truths Genesis fixed (which do not reveal the arm) and the player's
view, each beat clipped. The key goes to a separate file. Free.

    PYTHONPATH=. python research/experiments/2026-12-16-holders/blind.py OUT_DIR RUN_FOLDER... [--clip N]
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

from lab.record import player_view


def truths(folder: Path) -> list[str]:
    last = None
    for line in (folder / "states.jsonl").open():
        last = line
    return json.loads(last)["state"]["world"]["canon"]["truths"] if last else []


def clipped(view: str, clip: int) -> str:
    out = []
    for block in ("\n" + view).split("\n## Step ")[1:]:
        head, _, body = block.partition("\n")
        player = [ln for ln in body.splitlines() if ln.startswith("> **Player:**")]
        story = " ".join(ln for ln in body.splitlines() if ln.strip() and not ln.startswith(">"))
        text = story if len(story) <= clip else story[:clip] + " […]"
        out.append(f"## {head}\n" + "".join(p + "\n" for p in player) + text)
    return "\n\n".join(out)


def main(out: Path, runs: list[Path], clip: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261216)
    codes = rng.sample(range(100, 1000), len(runs))
    key = {}
    for code, run in zip(codes, sorted(runs)):
        key[f"R{code}"] = run.name
        body = ("# Truths\n" + "\n".join(f"{i}. {t}" for i, t in enumerate(truths(run), 1)) + "\n\n# Player's view\n\n"
                + clipped(player_view(run), clip))
        (out / f"R{code}.md").write_text(body, encoding="utf-8")
    (out.parent / f"{out.name}-key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"{len(runs)} runs to {out}; key in {out.parent / (out.name + '-key.json')}")


if __name__ == "__main__":
    args = sys.argv[1:]
    clip = 600
    if "--clip" in args:
        i = args.index("--clip")
        clip = int(args[i + 1])
        del args[i:i + 2]
    main(Path(args[0]), [Path(a) for a in args[1:]], clip)

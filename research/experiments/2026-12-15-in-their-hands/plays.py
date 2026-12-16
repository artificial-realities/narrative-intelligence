"""Full player views of the six previous plays. Run with PYTHONPATH=. and a letter, or 'key'."""

import random
import sys
from pathlib import Path

from lab.record import find_run, player_view


def plays() -> dict[str, Path]:
    runs = [
        find_run(f"20261215-174758-living-playing-{place}-{engine}")
        for place in ("caravan", "fair", "lighthouse")
        for engine in ("baseline", "living")
    ]
    random.Random(5614).shuffle(runs)
    return dict(zip("ABCDEF", runs, strict=True))


if __name__ == "__main__":
    choice, = sys.argv[1:]
    if choice == "key":
        for code, path in plays().items():
            print(code, path.name)
    else:
        print(player_view(plays()[choice]))

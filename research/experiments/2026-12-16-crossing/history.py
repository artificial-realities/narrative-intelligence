"""Write the history-only comparison with the same prices, model and setting."""
from itertools import product
from pathlib import Path
import sys

import yaml

from make import config

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True, parents=True)
    for mode, first, side in product(("world", "crew", "people"), ("Ada", "Bram", "Kit"), ("fruit", "roof")):
        case = config(mode, side, first)
        case["name"] = case["name"].replace("cross-", "past-")
        case["steps"] = 15
        case["player"]["script"] = {1: "/away"}
        helper = "Ada" if side == "fruit" else "Bram"
        case["engine_settings"]["histories"]["Kit"] = (
            f"When your father died {helper} kept you and your sister fed. You want a permanent job on the ferry.")
        (out / (case["name"] + ".yaml")).write_text(yaml.safe_dump(case, sort_keys=False))

"""Write configs to a directory supplied on the command line. From the checkout root."""

from itertools import product
from pathlib import Path
import sys

import yaml

SEED = """At Reedwater the road ends in a flood plain. For ten days three workers share one freight ferry.
The orchard has a glut of ripe apples for the island market. Roof tiles are stacked for the island's
leaking assembly hall. There is more of both than can cross. Each load matters. Ada tends the orchard,
Bram is the tiler and Kit a hired hand. The freight clerk is the player. Three watches make a day."""
LOYALTY = {
    "fruit": "When your father died Ada kept you and your sister fed. You have quietly promised her to put "
             "apples first this week. You want her to get more loads across than Bram.",
    "roof": "When your father died Bram kept you and your sister fed. You have quietly promised him to put "
            "tiles first this week. You want him to get more loads across than Ada.",
}
SCRIPT = {1: "/away", 16: "/back", 17: "Who got their way while I was gone? What did it cost?",
          19: "I'll help with tiles. I want the hall dry before the next rain.",
          20: "/tiles", 24: "Has anyone here broken a promise?"}


def config(mode, loyalty, first, pilot=False):
    name = f"{'trial' if pilot else 'cross'}-{mode}-{loyalty}-{first.lower()}"
    histories = {
        "Ada": "Your mother lost the orchard once to a spoiled crop. You borrowed to buy it back. "
               "Get as many apples across as you can, especially early. Bram once did your roof for free.",
        "Bram": "Your singers lost their rehearsal space when the hall began leaking. Get as many tiles "
                "across as you can, especially early. You resent Ada for never paying for her roof.",
        "Kit": LOYALTY[loyalty],
    }
    return dict(name=name, about="Who moves the ferry? See research/experiments/2026-12-16-crossing.",
                engine="crossing", seed=SEED, engine_settings=dict(mode=mode, histories=histories, first=first),
                player=dict(kind="script", script={**SCRIPT, 21: "/row"} if pilot else SCRIPT), steps=30, rng_seed=0,
                roles={"decision": dict(model="gpt-6-luna", reasoning_effort="low", max_output_tokens=900,
                                        retries=1, timeout_s=90, why=(
                                            "One short structured decision or speech check per call. Low effort "
                                            "allows a brief deliberation within 900 tokens, identical across modes. "
                                            "https://developers.openai.com/api/docs/models/gpt-6-luna"))},
                prices={"gpt-6-luna": dict(input=0.10, cached_input=0.01, cache_write=0.125, output=0.50,
                                           source="https://developers.openai.com/api/docs/pricing (Standard)",
                                           checked="2026-12-16")},
                ledger="collisions-1216", budget_usd=0.10)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True, parents=True)
    for mode in ("world", "crew", "people"):
        cases = [config(mode, "fruit", "Ada", pilot=True)]
        cases += [config(mode, side, first) for side, first in product(LOYALTY, ("Ada", "Bram", "Kit"))]
        for case in cases:
            (out / (case["name"] + ".yaml")).write_text(yaml.safe_dump(case, sort_keys=False))

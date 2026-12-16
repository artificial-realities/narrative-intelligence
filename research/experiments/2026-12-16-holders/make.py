"""Write the 12 run configs: the holders engine x three premises x two
simulated players x two runs, 40 steps each. Seeds, personas, models and
settings are the director test's (prices rechecked 2026-12-16, unchanged).
Run from the checkout root:
    python research/experiments/2026-12-16-holders/make.py
"""

from __future__ import annotations

from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
DIRECTOR = HERE.parent / "2026-12-15-director" / "configs"
WHY_READER = ("gpt-6-luna at low effort, as every other role, so that the comparison is the architecture; it reads "
              "only the player's view, about once every five quiet steps.")
CHECKED = ("https://developers.openai.com/api/docs/pricing (Standard, short context <=272K: input $0.10, cached "
           "$0.01, 30m write $0.125, output $0.50 per 1M), unchanged since 2026-12-15")


def main() -> None:
    (HERE / "configs").mkdir(exist_ok=True)
    for player in ("curious", "homebody"):
        for premise in ("lighthouse", "caravan", "fair"):
            base = yaml.safe_load((DIRECTOR / f"{player}-{premise}-both.yaml").read_text())
            roles = {r: c for r, c in base["roles"].items() if r != "director"}
            roles["reader"] = {**roles["world"], "why": WHY_READER}
            prices = {"gpt-6-luna": {**base["prices"]["gpt-6-luna"], "source": CHECKED, "checked": "2026-12-16"}}
            for n in (1, 2):
                name = f"holders-{player}-{premise}-{n}"
                config = {
                    "name": name,
                    "about": f"Holders test, {player} player, run {n}: do secrets with tellers who want them out, "
                             "a timer and rest skips in place of the Director bring what matters to the player? "
                             "research/experiments/2026-12-16-holders.",
                    "engine": "holders", "seed": base["seed"], "engine_settings": {}, "steps": base["steps"],
                    "rng_seed": n - 1, "player": base["player"], "roles": roles, "prices": prices,
                    "budget_usd": 0.4, "ledger": "holders",
                }
                (HERE / "configs" / f"{player}-{premise}-{n}.yaml").write_text(
                    yaml.safe_dump(config, sort_keys=False, width=110, allow_unicode=True))


if __name__ == "__main__":
    main()

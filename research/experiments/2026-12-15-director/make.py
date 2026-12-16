"""Write the 24 run configs: World (plain, fronts) x Director (off, on) x
three premises x two simulated players, 40 steps each.

Seeds, models and prices are the living-world test's (prices checked
2026-12-15). Run from the checkout root:
    python research/experiments/2026-12-15-director/make.py
"""

from __future__ import annotations

from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
LIVING = HERE.parent / "2026-12-15-living-world"
STEPS = 40
PERSONAS = {
    # The living-world test's player, unchanged.
    "curious": yaml.safe_load((LIVING / "playing-caravan-living.yaml").read_text())["player"]["persona"],
    # A player who does not go looking: does the story reach them anyway, and is it forced on them?
    "homebody": ("A player who keeps to the protagonist's own small concerns: their work, a meal, a walk, an "
                 "ordinary conversation. They do not go looking for trouble, mysteries or other people's quarrels, "
                 "and take up what the world brings only when it is put to them directly; then they answer as the "
                 "protagonist would, and sometimes say no. Types short instructions."),
}
ARMS = {  # name: engine settings
    "plain": {"direct": False, "world": "plain"},
    "fronts": {"direct": False, "world": "fronts"},
    "director": {"direct": True, "world": "plain"},
    "both": {"direct": True, "world": "fronts"},
}
WHY_DIRECTOR = ("gpt-6-luna at low effort, as every other role here, so that the comparison isolates the Director's "
                "moves rather than a stronger model; one call per step from step 2.")


def main() -> None:
    template = yaml.safe_load((LIVING / "playing-caravan-living.yaml").read_text())
    roles = template["roles"]
    roles["director"] = {**roles["world"], "why": WHY_DIRECTOR}
    for premise in ("lighthouse", "caravan", "fair"):
        seed = yaml.safe_load((LIVING / f"playing-{premise}-living.yaml").read_text())["seed"]
        for player, persona in PERSONAS.items():
            for arm, settings in ARMS.items():
                name = f"director-{player}-{premise}-{arm}"
                config = {
                    "name": name,
                    "about": f"Director test, {player} player, arm {arm}: where does the drama come from, the "
                             "World's fronts or a Director who paces what reaches the player? "
                             "research/experiments/2026-12-15-director.",
                    "engine": "director", "seed": seed, "engine_settings": settings, "steps": STEPS, "rng_seed": 0,
                    "player": {"kind": "persona", "persona": persona, "memory": 12},
                    "roles": roles, "prices": template["prices"], "budget_usd": 0.4, "ledger": "director",
                }
                (HERE / "configs").mkdir(exist_ok=True)
                (HERE / "configs" / f"{player}-{premise}-{arm}.yaml").write_text(
                    yaml.safe_dump(config, sort_keys=False, width=110, allow_unicode=True))


if __name__ == "__main__":
    main()

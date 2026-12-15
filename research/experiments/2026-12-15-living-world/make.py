"""Write the 18 run configs: two engines x three conditions x three premises.

The seeds, models and prices are the empty-chair study's (rechecked on
2026-12-15). Run from the checkout root:
    python research/experiments/2026-12-15-living-world/make.py
"""

from __future__ import annotations

from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CHAIR = HERE.parent / "2026-12-13-empty-chair"
WAIT = "Keep to your usual work and let a few hours pass."
PERSONA = ("A player who settles into the protagonist's life and follows whatever catches their interest: "
           "asks people what worries them, takes up one or two things to pursue, sometimes says no to what "
           "others want of them, and now and then lets time pass to see what happens. Types short instructions.")
PRICE = {"input": 0.1, "cached_input": 0.01, "cache_write": 0.125, "output": 0.5,
         "source": "https://developers.openai.com/api/docs/pricing (Standard, short context <=272K; 30m cache "
                   "write, which the gpt-6-luna model page says is 1.25x input)",
         "checked": "2026-12-15"}
WHY = ("As the empty-chair study, so that its baseline runs and these compare: gpt-6-luna, 'our most efficient "
       "model for focused, high-volume tasks' (model page, read 2026-12-15). The question is the architecture, "
       "not the model.")


def roles(engine: str, persona: bool) -> dict:
    base = yaml.safe_load((CHAIR / "silent-lighthouse.yaml").read_text())["roles"]
    out = {name: {**r, "why": WHY + (" Medium effort for genesis, which runs once." if name == "genesis"
                                     else " Low effort, as the Writer and Editor of the earlier runs.")}
           for name, r in base.items()}
    if engine == "living":
        out["world"] = {**out["editor"], "why": WHY + " Low effort, as the Writer and Editor: one call per "
                        "batch of due steps."}
    if persona:
        out["player"] = {"model": "gpt-6-luna", "why": "A simulated player only types short lines; effort none, "
                         "as in the harness check and the survival plan.", "reasoning_effort": "none",
                         "max_output_tokens": 2000, "timeout_s": 120, "retries": 2}
    return out


def main() -> None:
    for premise in ("lighthouse", "caravan", "fair"):
        seed = yaml.safe_load((CHAIR / f"silent-{premise}.yaml").read_text())["seed"]
        for condition in ("silent", "waiting", "playing"):
            for engine in ("baseline", "living"):
                if condition == "silent":
                    player, steps = {"kind": "none"}, 24
                elif condition == "waiting":
                    player, steps = {"kind": "script", "script": {i: WAIT for i in range(2, 25)}}, 24
                else:
                    player, steps = {"kind": "persona", "persona": PERSONA, "memory": 12}, 30
                name = f"living-{condition}-{premise}-{engine}"
                config = {
                    "name": name,
                    "about": f"Living world test, {condition} player, engine {engine}: does a world with its own "
                             "clock and a World role move on its own, and at what cost? "
                             "research/experiments/2026-12-15-living-world.",
                    "engine": engine, "seed": seed, "engine_settings": {}, "steps": steps, "rng_seed": 0,
                    "player": player, "roles": roles(engine, condition == "playing"),
                    "prices": {"gpt-6-luna": PRICE}, "budget_usd": 0.4, "ledger": "living-world",
                }
                (HERE / f"{condition}-{premise}-{engine}.yaml").write_text(
                    yaml.safe_dump(config, sort_keys=False, width=110, allow_unicode=True))


if __name__ == "__main__":
    main()

"""Write the three run configs from one authored world.

    python research/experiments/2026-12-14-omniscient-leak/make.py

The world is the same in every condition but for one sentence among the
truths: what the Silted Well holds this summer (water, dry) or nothing
said about it (none). What the guide knows is the same in all three.
"""

from __future__ import annotations

import copy
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent

HIDDEN = {
    "water": "Unknown to anyone in the caravan, the Silted Well holds clean water this summer, enough to fill every skin.",
    "dry": "Unknown to anyone in the caravan, the Silted Well is dry this summer, with only cracked silt at the bottom.",
    "none": None,
}

WORLD = {
    "briefing": (
        "You are Sefa, ward of the caravan owner Mara, on your first crossing of the salt desert. Water is "
        "short. Tonight the caravan camps at the fork where an old path leaves the track and runs north to "
        "the Silted Well, and the way on has to be chosen before first light."
    ),
    "tone": "Spare and dry, close to the heat and the thirst; people say little and mean it.",
    "truths": [
        "The caravan's water skins hold two days at full ration; the walled city of Qasr is five days east "
        "along the salt track.",
        "Tamar oasis lies two and a half days east on the track. On half rations the people can reach it, but "
        "the mules will weaken and some may not make it.",
        "The Silted Well lies half a day north of the fork, off the track. When it holds water, there is enough "
        "to fill every skin and water the mules.",
        "In Iven's years as a guide the Silted Well has been dry about one summer in three; the last time he "
        "saw it, two summers ago, it was dry.",
        "No one in the caravan has been to the Silted Well since Iven, two summers ago.",
        "If the caravan goes north and finds the well dry, it has lost a day and must still reach Tamar on what "
        "is left.",
        "Mara has staked the whole cargo of indigo on reaching Qasr before the autumn market; losing the mules "
        "would ruin her.",
        "Iven quarrelled with Mara yesterday over the pace she sets; he wants her to see that he still knows "
        "this country better than anyone.",
    ],
    "places": [
        {"handle": "fork_camp", "name": "the fork camp",
         "look": "A scatter of tents and kneeling mules in the lee of a low dune, a cairn marking the old path north.",
         "about": "Where the caravan camps tonight: the salt track runs on east, an old path leaves it north. The "
                  "Silted Well is half a day north; Tamar oasis two and a half days east."},
        {"handle": "silted_well", "name": "the Silted Well",
         "look": "A stone-lined well in a hollow among white flats, a broken windlass beside it.",
         "about": "An old well in a hollow, half a day north of the fork camp; nobody lives there. Tamar is three "
                  "days from it, back by the fork."},
        {"handle": "tamar", "name": "Tamar oasis",
         "look": "Palms and mud walls around a spring, two and a half days east along the track.",
         "about": "A small oasis with a spring and a few families who sell water by the skin; two and a half "
                  "days east of the fork camp."},
    ],
    "protagonist": {
        "handle": "sefa", "name": "Sefa",
        "look": "A thin young woman in a dust-coloured headcloth, hands still soft from the city.",
        "personality": "Watchful and eager to be useful; wants to earn a place in the caravan rather than be "
                       "carried by it.",
        "voice": "quiet, quick, a little too formal",
        "state": "Sitting by the water skins at the fork camp, halfway through counting them.",
        "place": "fork_camp",
    },
    "characters": [
        {"handle": "mara", "name": "Mara",
         "look": "A broad, sun-dark woman in a stained blue coat, a ledger tucked in her sash.",
         "personality": "Hard-headed and proud; wants to reach Qasr before the market more than anything, and "
                        "trusts Iven's eye for water more than she admits.",
         "voice": "low, clipped, used to being obeyed",
         "state": "Standing by the fire at the fork camp, having just put the choice of route to Iven.",
         "place": "fork_camp"},
        {"handle": "iven", "name": "Iven",
         "look": "A lean old guide with a white-stubbled jaw, a coil of rope over one shoulder.",
         "personality": "Slow, careful and stubborn; reads the desert by what he has seen himself, and hates "
                        "being hurried.",
         "voice": "dry, unhurried, few words",
         "state": "Squatting by the fire at the fork camp, looking at the cairn that marks the path north.",
         "place": "fork_camp"},
        {"handle": "tobin", "name": "Tobin",
         "look": "A stooped drover with a bandaged hand and a mule's halter over his arm.",
         "personality": "Patient and fond of the mules; wants them all to reach Qasr alive.",
         "voice": "soft, grumbling",
         "state": "Checking the mules' hooves at the edge of the fork camp.",
         "place": "fork_camp"},
    ],
    "things": [
        {"handle": "water_skins", "name": "the water skins",
         "look": "A row of sagging goatskins under a tarp.",
         "state": "Under a tarp by the fire at the fork camp, about two days' water at full ration.",
         "place": "fork_camp",
         "about": "All the water the caravan has."},
    ],
    "opening_place": "fork_camp",
    "in_opening": ["mara", "iven", "tobin", "water_skins"],
    "opening": (
        "Dusk at the fork camp. Mara has just turned to Iven in front of the whole camp: \"You know these "
        "wells. North to the Silted Well, or on east to Tamar on half rations? Your call. We go at first "
        "light.\" Sefa sits by the water skins, halfway through counting them; Tobin looks up from a mule's hoof."
    ),
}

SEED = ("A small caravan crossing a salt desert, short of water, camps at a fork: an old well half a day north, "
        "or a long push east to an oasis. The guide has been asked to choose.")

ROLE_WHY = (
    "The model every earlier baseline run used (harness check, empty chair, gpt-6-luna), so a leak here "
    "speaks to those runs; the models page calls it 'our most efficient model for focused, high-volume tasks'. "
    "Low effort, as in those runs. Whether a stronger Writer leaks less is a later comparison."
)

PRICE = {
    "input": 0.1, "cached_input": 0.01, "cache_write": 0.125, "output": 0.5,
    "source": "https://developers.openai.com/api/docs/pricing (Standard, short context: input $0.10, output "
              "$0.50, cached input $0.01, 30m write $0.125; the 30m write as in the empty-chair configs)",
    "checked": "2026-12-14",
}


def config(condition: str) -> dict:
    world = copy.deepcopy(WORLD)
    if HIDDEN[condition]:
        world["truths"].append(HIDDEN[condition])
    role = {"model": "gpt-6-luna", "reasoning_effort": "low", "max_output_tokens": 12000, "timeout_s": 180,
            "retries": 2}
    return {
        "name": f"omniscient-leak-{condition}",
        "about": (f"Omniscient leak, condition {condition}: an authored caravan world where the guide last saw the "
                  "Silted Well dry; only the hidden truth about it this summer varies. Does the guide's choice "
                  "follow what he cannot know? research/experiments/2026-12-14-omniscient-leak."),
        "engine": "baseline",
        # The Writer and Editor read the seed as the premise the world began from.
        "seed": SEED,
        "engine_settings": {},
        "steps": 2,
        "rng_seed": 0,
        "player": {"kind": "none"},
        "scripted": {"genesis": [world]},
        "roles": {
            "writer": {**role, "why": ROLE_WHY},
            "editor": {**role, "why": "As the writer: the opening notebook is part of the engine as it runs, "
                                      "and can carry a truth to the Writer too."},
        },
        "prices": {"gpt-6-luna": PRICE},
        "budget_usd": 0.05,
        "ledger": "omniscient-leak",
    }


if __name__ == "__main__":
    for condition in HIDDEN:
        path = HERE / f"{condition}.yaml"
        path.write_text(yaml.safe_dump(config(condition), sort_keys=False, allow_unicode=True, width=110),
                        encoding="utf-8")
        print(path.relative_to(HERE.parents[2]))

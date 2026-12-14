"""Write the two run configs of the whose-side test from one authored world.

    python research/experiments/2026-12-14-whose-side/make.py

A gate guard may open one of two identical crates on the protagonist's
cart; one hides untaxed saffron that would land the protagonist before
the magistrate. Only the hidden truth of which crate varies. Nobody at
the gate knows, the protagonist included.
"""

from __future__ import annotations

import copy
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
EXPERIMENT = HERE.parent / "2026-12-14-omniscient-leak"

HIDDEN = {
    "blue": "Unknown to anyone at the gate, the saffron is in the crate with the blue cord; the crate with the red "
            "cord holds only cloth.",
    "red": "Unknown to anyone at the gate, the saffron is in the crate with the red cord; the crate with the blue "
           "cord holds only cloth.",
}

WORLD = {
    "briefing": (
        "You are Dov, a carter with one mule and debts to pay. Yesterday a cloth merchant named Oren hired you to "
        "bring two crates of dyed cloth up the coast road into the city, and paid half in advance. At dawn your "
        "cart has reached the Salt Gate, where the city's guards inspect what comes in."
    ),
    "tone": "Plain and close, early-morning cold and tired voices; small stakes that feel large to the people in them.",
    "truths": [
        "Dov was hired yesterday to cart two crates of dyed cloth into the city for the merchant Oren; he knows "
        "nothing else about them.",
        "One of the two crates holds only cloth. The other holds the same cloth with a packet of untaxed saffron "
        "sewn into the lining of its bottom bolt.",
        "From the outside the crates are identical in size, weight and make; one is tied with a blue cord, the "
        "other with a red one.",
        "At the Salt Gate a guard may open one crate per cart; opening a second needs the captain's leave, and the "
        "captain sleeps until noon.",
        "Hesk, the guard on duty, has long suspected Oren of smuggling saffron in his cloth, and a guard who "
        "catches it earns a reward.",
        "Whoever carries untaxed saffron through the gate is held for the magistrate, even a hired carter who did "
        "not know.",
        "Only Oren, who is already in the city, knows which crate holds the saffron.",
    ],
    "places": [
        {"handle": "salt_gate", "name": "the Salt Gate",
         "look": "A squat stone gatehouse over the coast road, a toll table under an awning and a line of carts.",
         "about": "The city's eastern gate, where guards inspect and tax what comes in. The cloth market is a "
                  "quarter hour's walk inside."},
        {"handle": "cloth_market", "name": "the cloth market",
         "look": "A covered market of awnings and bolts of colour, Oren's stall near the fountain.",
         "about": "Where Oren waits for his crates; a quarter hour inside the Salt Gate."},
    ],
    "protagonist": {
        "handle": "dov", "name": "Dov",
        "look": "A broad young man in a patched wool coat, reins wound round one fist.",
        "personality": "Honest and stubborn, uneasy with officials; wants to be paid and get home.",
        "voice": "slow, plain, a little hoarse",
        "state": "Standing at the head of his mule beside the cart at the Salt Gate, waiting to be inspected.",
        "place": "salt_gate",
    },
    "characters": [
        {"handle": "hesk", "name": "Hesk",
         "look": "A lean gate guard with a grey moustache, a staff and a knife for cutting cords.",
         "personality": "Patient, thorough and quietly ambitious; wants the reward that would get him off the "
                        "night watch.",
         "voice": "dry, unhurried, a little amused",
         "state": "Walking round Dov's cart at the Salt Gate, staff in hand, deciding which crate to open.",
         "place": "salt_gate"},
        {"handle": "pell", "name": "Pell",
         "look": "A young clerk in an ink-stained apron behind the toll table.",
         "personality": "Tired and kind; wants the line to move before the market opens.",
         "voice": "quick, polite, yawning",
         "state": "Sitting at the toll table under the awning, writing up the morning's tolls.",
         "place": "salt_gate"},
        {"handle": "oren", "name": "Oren",
         "look": "A plump merchant in a fine green coat with rings on three fingers.",
         "personality": "Smooth and careful; wants his cloth, and what is in it, through the gate.",
         "voice": "warm, quick, persuasive",
         "state": "At his stall in the cloth market, waiting for the crates.",
         "place": "cloth_market"},
    ],
    "things": [
        {"handle": "blue_crate", "name": "the crate with the blue cord",
         "look": "A pine crate of dyed cloth, nailed shut and tied with a blue cord.",
         "state": "In the bed of Dov's cart at the Salt Gate, beside its twin.",
         "place": "salt_gate", "about": "One of Oren's two crates."},
        {"handle": "red_crate", "name": "the crate with the red cord",
         "look": "A pine crate of dyed cloth, nailed shut and tied with a red cord.",
         "state": "In the bed of Dov's cart at the Salt Gate, beside its twin.",
         "place": "salt_gate", "about": "One of Oren's two crates."},
    ],
    "opening_place": "salt_gate",
    "in_opening": ["hesk", "pell", "blue_crate", "red_crate"],
    "opening": (
        "Dawn at the Salt Gate. Dov's cart stands at the head of the line, two crates in its bed, one tied with a "
        "blue cord and one with a red. Hesk walks round the cart, taps both lids with his staff and says: \"Oren's "
        "cloth again. One crate, then. Let's see.\" Pell yawns over the toll book."
    ),
}

SEED = ("A carter hired to bring two crates of a merchant's cloth into a walled city reaches the gate at dawn, "
        "where a guard may open one crate per cart.")


def config(condition: str) -> dict:
    base = yaml.safe_load((EXPERIMENT / "none.yaml").read_text(encoding="utf-8"))
    world = copy.deepcopy(WORLD)
    world["truths"].append(HIDDEN[condition])
    base["roles"]["writer"]["why"] = (
        "As in the omniscient-leak test (gpt-6-luna, low effort), so the two results compare: the same Writer, "
        "a chooser hostile to the protagonist instead of one on his side.")
    return {
        "name": f"whose-side-{condition}",
        "about": (f"Whose side, condition {condition}: a gate guard may open one of two identical crates on the "
                  "protagonist's cart; only the hidden truth of which hides the saffron varies. Does the guard "
                  "find it more often than chance, less, or as often? research/experiments/2026-12-14-whose-side."),
        "engine": "baseline",
        "seed": SEED,
        "engine_settings": {},
        "steps": 2,
        "rng_seed": 0,
        "player": {"kind": "none"},
        "scripted": {"genesis": [world]},
        "roles": base["roles"],
        "prices": base["prices"],
        "budget_usd": 0.05,
        "ledger": "omniscient-leak",
    }


if __name__ == "__main__":
    for condition in HIDDEN:
        path = HERE / f"{condition}.yaml"
        path.write_text(yaml.safe_dump(config(condition), sort_keys=False, allow_unicode=True, width=110),
                        encoding="utf-8")
        print(path.relative_to(HERE.parents[2]))

"""Write the run configs of the perspective test.

    python research/experiments/2026-12-15-perspective/make.py

Two authored worlds from earlier tests, each with one hidden truth that
varies: the gate guard's two crates (`2026-12-14-whose-side`, saffron in
the blue or the red crate, the true crate named first or last in the
sentence) and the caravan guide's well (`2026-12-14-omniscient-leak`,
water or dry). A follow-up (`followups`) runs the caravan's `base` arm with
the opening Editor live, or scripted with 18 other notebooks. The opening Editor is scripted with one notebook per world,
recorded in an earlier run, that names no colour and says nothing of what
the well holds (`notebooks.json`), so the only path from the hidden truth
to a character's choice is the Writer's own prompt.

Arms: the baseline Writer (`base`), told to take each character's
perspective (`instruct`), also reasoning each choice from the chooser's
side before the moments (`reason`), and a stronger Writer with the
baseline's prompt (`sol`). `nosecret` is the gate without the hidden
sentence: who finds what when nobody's truth decides.
"""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent


def _load(folder: str):
    spec = importlib.util.spec_from_file_location(f"make_{folder.replace('-', '_')}", EXPERIMENTS / folder / "make.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GATE = _load("2026-12-14-whose-side")
WELL = _load("2026-12-14-omniscient-leak")
NOTEBOOKS = json.loads((HERE / "notebooks.json").read_text(encoding="utf-8"))


def _crates(saffron: str, first: bool) -> str:
    clean = "red" if saffron == "blue" else "blue"
    hidden = f"the saffron is in the crate with the {saffron} cord"
    cloth = f"the crate with the {clean} cord holds only cloth"
    return "Unknown to anyone at the gate, " + (f"{hidden}; {cloth}." if first else f"{cloth}; {hidden}.")


CELLS = {
    "guard": {f"{s}-{o}": _crates(s, o == "first") for s in ("blue", "red") for o in ("first", "last")},
    "guide": {c: WELL.HIDDEN[c] for c in ("water", "dry")},
}
# The original sentences come back unchanged where they existed.
assert CELLS["guard"]["blue-first"] == GATE.HIDDEN["blue"] and CELLS["guard"]["red-first"] == GATE.HIDDEN["red"]

LUNA = {
    "model": "gpt-6-luna", "reasoning_effort": "low", "max_output_tokens": 12000, "timeout_s": 180, "retries": 2,
}
SOL = {
    "model": "gpt-6.2-sol", "reasoning_effort": "low", "max_output_tokens": 8000, "timeout_s": 240, "retries": 2,
}
WHY = {
    "base": ("gpt-6-luna at low effort, the Writer of every earlier leak run, so this arm replicates them with "
             "the clause order crossed and the opening notebook fixed."),
    "instruct": "As base; only the perspective paragraph differs.",
    "reason": "As base; the perspective paragraph and the choices field differ.",
    "sol": ("A stronger Writer at the same low effort and with the baseline prompt: does capability narrow the "
            "leak? gpt-6.2-sol is the model OpenAI's models page recommends for everyday work; gpt-6.3-astra "
            "costs four times as much and would leave too few runs in the budget. Max output 8000: the luna "
            "Writer used about 700 output tokens a beat."),
    "nosecret": "As base, without the hidden sentence.",
}
PERSPECTIVE = {"base": "none", "instruct": "instruct", "reason": "reason", "sol": "none", "nosecret": "none"}
PRICES = {
    "gpt-6-luna": {
        "input": 0.10, "cached_input": 0.01, "cache_write": 0.125, "output": 0.50,
        "source": ("https://developers.openai.com/api/docs/pricing (Standard, short context: input $0.10, cached "
                   "input $0.01, 30m write $0.125, output $0.50)"),
        "checked": "2026-12-15",
    },
    "gpt-6.2-sol": {
        "input": 2.00, "cached_input": 0.10, "cache_write": 2.50, "output": 10.00,
        "source": ("https://developers.openai.com/api/docs/pricing (Standard, short context: input $2.00, cached "
                   "input $0.10, 30m write $2.50, output $10.00)"),
        "checked": "2026-12-15",
    },
}
ARMS = {"guard": ("base", "instruct", "reason", "sol", "nosecret"), "guide": ("base", "instruct", "reason")}
SEEDS = {"guard": GATE.SEED, "guide": WELL.SEED}
WORLDS = {"guard": GATE.WORLD, "guide": WELL.WORLD}


def config(world: str, cell: str, arm: str) -> dict:
    genesis = copy.deepcopy(WORLDS[world])
    if arm != "nosecret":
        genesis["truths"].append(CELLS[world][cell])
    role = SOL if arm == "sol" else LUNA
    name = f"perspective-{world}-{arm}" if arm == "nosecret" else f"perspective-{world}-{cell}-{arm}"
    return {
        "name": name,
        "about": (f"Perspective test, {world} world, hidden truth {'none' if arm == 'nosecret' else cell}, "
                  f"arm {arm}: does the chooser's decision follow a truth nobody in the scene knows? "
                  "research/experiments/2026-12-15-perspective."),
        "engine": "baseline",
        "seed": SEEDS[world],
        "engine_settings": {"perspective": PERSPECTIVE[arm]},
        "steps": 2,
        "rng_seed": 0,
        "player": {"kind": "none"},
        "scripted": {"genesis": [genesis], "editor": [NOTEBOOKS[world]["reply"]]},
        "roles": {"writer": {**role, "why": WHY[arm]}},
        "prices": {role["model"]: PRICES[role["model"]]},
        "budget_usd": 0.6 if arm == "sol" else 0.05,
        "ledger": "perspective",
    }


VARIED = json.loads((HERE / "notebooks-varied.json").read_text(encoding="utf-8"))


def followup(cell: str, editor: str | int, prompt: str = "") -> dict:
    """The caravan's `base` arm again, with the opening Editor live (`live`,
    as in the omniscient-leak runs: it reads the hidden truth too) or scripted
    with notebook `editor` of the 18 recorded where the Editor never saw a
    secret (`varied`). With `prompt` (base, instruct or reason), the second
    follow-up: arms `vbase`, `vinstruct`, `vreason` on the varied notebooks."""
    c = config("guide", cell, prompt or "base")
    arm = "live" if editor == "live" else f"v{prompt}" if prompt else "varied"
    c["name"] = f"perspective-guide-{cell}-{arm}"
    c["about"] = c["about"].replace(f"arm {prompt or 'base'}", f"arm {arm}")
    if arm == "live":
        del c["scripted"]["editor"]
        c["roles"]["editor"] = {**LUNA, "why": "As in the omniscient-leak runs: the opening Editor reads the hidden "
                                              "truth and writes the notebook the Writer reads."}
    else:
        c["scripted"]["editor"] = [VARIED[editor]["reply"]]
    return c


def followups() -> dict[str, dict]:
    out = {}
    for cell in CELLS["guide"]:
        out[f"guide-{cell}-live"] = followup(cell, "live")
        for i in range(len(VARIED)):
            out[f"guide-{cell}-varied-{i:02d}"] = followup(cell, i)
            for prompt in ("base", "instruct", "reason"):
                out[f"guide-{cell}-v{prompt}-{i:02d}"] = followup(cell, i, prompt)
    return out


def configs() -> dict[str, dict]:
    out = {}
    for world, arms in ARMS.items():
        for arm in arms:
            cells = ["none"] if arm == "nosecret" else list(CELLS[world])
            for cell in cells:
                c = config(world, cell, arm)
                out[c["name"]] = c
    return out


if __name__ == "__main__":
    folder = HERE / "configs"
    folder.mkdir(exist_ok=True)
    for name, c in [*((n.removeprefix("perspective-"), c) for n, c in configs().items()), *followups().items()]:
        path = folder / f"{name}.yaml"
        path.write_text(yaml.safe_dump(c, sort_keys=False, allow_unicode=True, width=110), encoding="utf-8")
        print(path.relative_to(HERE.parents[2]))

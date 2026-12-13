"""Genesis: the baseline's way to begin a reality from a premise.

The seed is free text written by whoever starts the run: a premise. One
call turns it into the reality's first state (`schemas.Genesis`): what the
player is told, the tone, the truths, the places, people and things, the
protagonist and the opening scene. A Genesis the validator refuses earns
one re-ask with the problems spelled out; if that fails too, the run
cannot begin.
"""

from __future__ import annotations

from engine.baseline.prompts import ask, policy, prompt
from engine.baseline.schemas import Genesis
from engine.baseline.validator import check_genesis
from engine.baseline.world import WorldModel


class GenesisFailed(RuntimeError):
    """No world could be made from the premise; the message says why."""


async def run(premise: str, llm, trace) -> WorldModel:
    system = prompt("genesis.system", policy=policy())
    user = prompt("genesis.user", premise=premise.strip() or "(no premise: invent one)")
    genesis, why = await ask(llm, "genesis", system, user, Genesis)
    problems = check_genesis(genesis) if genesis is not None else [why]
    if problems:
        trace.event("genesis_rejected", problems=problems)
        retry = (user + "\n\n## Corrections required\n\nYour previous answer could not become a world:\n"
                 + "\n".join(f"- {p}" for p in problems) + "\n\nReturn a corrected one as a single JSON object.")
        genesis, why = await ask(llm, "genesis", system, retry, Genesis)
        problems = check_genesis(genesis) if genesis is not None else [why]
        if problems:
            raise GenesisFailed("Genesis could not make a world: " + "; ".join(problems))
    world = WorldModel.from_genesis(genesis, premise)
    trace.event("genesis", genesis=genesis.model_dump(), entities=sorted(world.entities))
    return world

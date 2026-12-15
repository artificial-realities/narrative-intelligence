"""Writer: one call per step, the beat.

Reads the assembled context (notebook, world, the player and the Editor's
understanding of them, the past, the recent beats, where the story stands)
and returns a `Beat`: a ruling on what the protagonist attempts, then one
to a few moments. A call that fails (refused, cut off, not a beat) is made
once more; when that fails too, `WriterFailed` stops the run rather than
invent a beat. The validator checks the beat; a hard violation earns
exactly one re-ask with the violations spelled out, and the better of the
two is used, its invalid parts dropped.

`perspective` (a setting, `none` by default) adds a discipline to the
system prompt: `instruct` tells the Writer that characters choose only from
what they know; `reason` also asks for each other character's choice to be
thought through from their side (`ReasonedBeat.choices`) before the
moments. With `none` the prompt and the schema are the baseline's.
"""

from __future__ import annotations

from engine.baseline.context import (
    PAST_FOR_WRITER,
    SUMMARIES_FOR_WRITER,
    coming_back,
    format_canon,
    format_memory,
    format_notebook,
    format_player,
    format_recent,
    format_world_now,
    in_play,
    named_now,
    recalled,
)
from engine.baseline.history import History
from engine.baseline.player import PlayerMemory
from engine.baseline.prompts import ask, policy, prompt
from engine.baseline.schemas import Beat, ReasonedBeat
from engine.baseline.validator import check
from engine.baseline.world import WorldModel

ATTEMPTS = 2
PERSPECTIVES = ("none", "instruct", "reason")


class WriterFailed(RuntimeError):
    """No attempt gave a beat; the message says why."""


async def run(*, world: WorldModel, history: History, memory: PlayerMemory, text: str, llm,
              max_moments: int, recent_beats: int, status: str,
              perspective: str = "none") -> tuple[Beat, list[str]]:
    """The beat for `world.step`, answering `text` (the player's input, "" for
    none), with notes on what went wrong on the way."""
    system = system_prompt(world, max_moments, perspective)
    schema = ReasonedBeat if perspective == "reason" else Beat
    named = named_now(world, text, recent_beats, memory)
    recall = recalled(world, named)
    back = coming_back(world, history, in_play(world, named, recall), shown=SUMMARIES_FOR_WRITER)
    user = prompt(
        "writer.user",
        step=world.step,
        notebook=format_notebook(world),
        world_now=format_world_now(world, recall),
        player=format_player(world, memory, text, recall=recall),
        past=format_memory(world, history, back, recent=SUMMARIES_FOR_WRITER, caps=PAST_FOR_WRITER),
        recent=format_recent(world, recent_beats),
        status=status,
    )

    notes: list[str] = []
    failures: list[str] = []
    beat = None
    for attempt in range(1, ATTEMPTS + 1):
        beat, why = await ask(llm, "writer", system, user, schema)
        if beat is not None:
            break
        failures.append(why)
        notes.append(f"writer call {attempt} failed: {why}")
    if beat is None:
        raise WriterFailed("the Writer could not write the beat: " + "; then ".join(failures))

    report = check(beat, world, max_moments=max_moments)
    if report.violations:
        notes.append("first beat rejected: " + "; ".join(report.violations))
        retry = (user + "\n\n## Corrections required\n\nYour previous beat was rejected:\n"
                 + "\n".join(f"- {v}" for v in report.violations)
                 + "\n\nReturn a corrected beat as a single JSON object.")
        second, why = await ask(llm, "writer", system, retry, schema)
        if second is None:
            notes.append(f"re-ask failed ({why}); the first beat is used, its invalid parts dropped")
        else:
            again = check(second, world, max_moments=max_moments)
            if len(again.violations) <= len(report.violations):
                beat, report = second, again
            notes.append("re-ask accepted" if not again.violations else
                         "re-ask still had violations (invalid parts dropped): " + "; ".join(again.violations))
    notes += [f"warning: {w}" for w in report.warnings]
    beat.moments = beat.moments[:max_moments]
    return beat, notes


def system_prompt(world: WorldModel, max_moments: int, perspective: str = "none") -> str:
    """The Writer's system prompt; `perspective` as in the module docstring."""
    if perspective not in PERSPECTIVES:
        raise ValueError(f"perspective must be one of {', '.join(PERSPECTIVES)}, not {perspective!r}")
    extra = "\n\n" + prompt("writer.perspective") if perspective != "none" else ""
    choices = "\n" + prompt("writer.choices") if perspective == "reason" else ""
    return prompt("writer.system", policy=policy(), world=format_canon(world), max_moments=max_moments,
                  perspective=extra, choices=choices)

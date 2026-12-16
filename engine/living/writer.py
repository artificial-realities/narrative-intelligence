"""The living version's Writer: the baseline's, told the time and what the
World decided off screen, and asked how much story time each beat covers.

The context, the check and the one re-ask are the baseline's. The system
prompt is the baseline's with these changes: the world beyond the scene is
the World's (Off screen) rather than the notebook's; the Editor guesses at
the world's next moves rather than deciding them; a skip never runs past
the next thing due; the beat returns `minutes`; and, with the setting
`silence: pass`, a protagonist who only waits lets time pass to the next
thing that happens (`silence: wait` keeps the baseline's lingering).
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
from engine.baseline.validator import check
from engine.baseline.world import WorldModel
from engine.living.prompts import ask, policy, prompt
from engine.living.schemas import TimedBeat

ATTEMPTS = 2
SILENCES = ("pass", "wait")
BASELINE_MOVES = "**The world's next moves** (on their own, whether or not the protagonist is there)"
LIVING_MOVES = "**The Editor's guesses at the world's next moves** (Off screen, below, holds what is actually under way)"


class WriterFailed(RuntimeError):
    """No attempt gave a beat; the message says why."""


def notebook(world: WorldModel) -> str:
    """The Editor's notebook, its world moves labelled as guesses."""
    return format_notebook(world).replace(BASELINE_MOVES, LIVING_MOVES)


async def run(*, world: WorldModel, history: History, memory: PlayerMemory, text: str, llm,
              max_moments: int, recent_beats: int, status: str, clock: str, offscreen: str,
              silence: str, extra: str = "", schema: type[TimedBeat] = TimedBeat) -> tuple[TimedBeat, list[str]]:
    """The beat for `world.step`, answering `text` ("" for none), with notes
    on what went wrong on the way. `extra` is added to the system prompt and
    `schema` (a `TimedBeat` with more fields) replaces the beat's, for a
    version that builds on this one."""
    system = system_prompt(world, max_moments, silence)
    if extra:
        system = insert_section(system, extra)
    named = named_now(world, text, recent_beats, memory)
    recall = recalled(world, named)
    back = coming_back(world, history, in_play(world, named, recall), shown=SUMMARIES_FOR_WRITER)
    user = prompt(
        "writer.user",
        step=world.step,
        notebook=notebook(world),
        world_now=format_world_now(world, recall),
        player=format_player(world, memory, text, recall=recall),
        past=format_memory(world, history, back, recent=SUMMARIES_FOR_WRITER, caps=PAST_FOR_WRITER),
        recent=format_recent(world, recent_beats),
        clock=clock,
        offscreen=offscreen,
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


def insert_section(system: str, section: str) -> str:
    """`section` placed as the last part of the storytelling guidance, just
    before *Reading the context*."""
    marker = "\n\n# Reading the context\n"
    if system.count(marker) != 1:
        raise ValueError("the Writer's prompt has no single 'Reading the context' section")
    return system.replace(marker, "\n\n" + section.strip() + marker)


def system_prompt(world: WorldModel, max_moments: int, silence: str) -> str:
    if silence not in SILENCES:
        raise ValueError(f"silence must be one of {', '.join(SILENCES)}, not {silence!r}")
    return prompt("writer.system", policy=policy(), world=format_canon(world), max_moments=max_moments,
                  waiting=prompt(f"writer.{silence}"))

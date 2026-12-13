"""Writer: the one LLM call on the critical path, once per beat.

Reads the assembled context (notebook, world, the player and Editor's
understanding of them, summaries, recent clips, where the picture is)
and returns a `BeatPlan`: one action or state of the story as one to a
few clips, each with its picture, its lines and the world changes that
happen in it, plus how it takes the player's input. A call that fails
(it timed out, was refused, came back cut off or not as a beat) is made
once more; when that fails too, `WriterFailed` says why, and the film stops
rather than show a clip nobody wrote. The world validator checks the
proposal; a hard violation earns exactly one re-ask with the violations
spelled out.
"""

from __future__ import annotations

import logging
from pathlib import Path

from pydantic import ValidationError

from src.agents._common import call_llm_structured
from src.i2v.shape import seconds_label
from src.llm.base import LLMBackend
from src.models.config import Config
from src.models.quest import Quest
from src.story.context import (
    PAST_FOR_WRITER,
    SUMMARIES_FOR_WRITER,
    coming_back,
    format_memory,
    format_notebook,
    format_policy,
    format_quest,
    format_recent,
    format_scoreboard,
    format_player,
    format_world_now,
    in_play,
    named_now,
    recalled,
)
from src.story.history import History
from src.story.schemas import BeatPlan
from src.story.validator import check
from src.story.player_memory import PlayerMemory
from src.story.world import WorldModel
from src.util.prompt_loader import load_prompt, prompt_path

logger = logging.getLogger(__name__)

SYSTEM_PATH: Path = prompt_path("writer.system.md")
USER_PATH: Path = prompt_path("writer.user.md")
# A failed call is made once more before the film stops: past about 10 s
# the picture holds anyway, and two timeouts are already a long wait.
ATTEMPTS = 2


NEXT_TASK = "Continue the story now, starting at clip {clip}, as a single JSON object."
EPILOGUE_TASK = (
    "The quest is over. Write its epilogue now, starting at clip {clip}: one beat of two to {max_clips} clips "
    "that closes the story from where the picture is, in the quest's tone, showing what the ending means for "
    "the protagonist and the world. Rule `nothing attempted`, claim nothing (no objectives, deeds or ending), and take "
    "no input. Return it as a single JSON object."
)


class WriterFailed(RuntimeError):
    """Writer could not write the beat: every attempt failed; the message says why."""


def clip_cap(config: Config, text: str) -> int:
    if (text or "").strip():
        return max(1, min(config.answer_max_clips, config.max_clips_per_beat))
    return config.max_clips_per_beat


async def _call(system_prompt: str, user_prompt: str, llm: LLMBackend, config: Config,
                clip_no: int) -> tuple[BeatPlan | None, str]:
    parsed, why = await call_llm_structured(
        agent="writer",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        llm=llm,
        clip_no=clip_no,
        schema=BeatPlan,
        max_tokens=config.max_tokens_writer,
    )
    if parsed is None:
        return None, why
    try:
        return BeatPlan(**parsed), ""
    except ValidationError as exc:
        logger.warning("Writer beat validation failed at clip %s: %s", clip_no, exc)
        return None, f"the reply was not a beat ({exc.error_count()} errors)"


async def run(
    *,
    world: WorldModel,
    history: History,
    memory: PlayerMemory,
    quest: Quest,
    text: str,
    llm: LLMBackend,
    config: Config,
    beat_status: str,
    clip_seconds: float,
    epilogue: bool = False,
) -> tuple[BeatPlan, list[str], int]:
    """Return (beat, notes, calls): `calls` is how many LLM calls it took
    (a failed attempt and the validator's re-ask each add one). Raises
    `WriterFailed` when no attempt gave a beat. `text` is the player's input
    this beat answers ("" for none), `clip_seconds` the delivered length of
    the run's clip shape, and `epilogue` that the quest is won or lost and
    this beat closes it."""
    system_prompt = load_prompt(
        SYSTEM_PATH,
        policy=format_policy(),
        quest=format_quest(quest),
        clip_seconds=seconds_label(clip_seconds),
        beat_seconds=seconds_label(round(clip_seconds * config.max_clips_per_beat)),
        typical_seconds=f"{round(2 * clip_seconds)} to {round(3 * clip_seconds)}",
        max_clips=config.max_clips_per_beat,
        # What can be said in a clip: about two and a half words a second.
        clip_words=round(2.5 * clip_seconds),
    )
    named = named_now(world, text, config.recent_clips, memory)
    recall = recalled(world, named)
    back = coming_back(world, history, in_play(world, named, recall), shown=SUMMARIES_FOR_WRITER)
    user_prompt = load_prompt(
        USER_PATH,
        clip=world.clip,
        scoreboard=format_scoreboard(world, quest),
        notebook=format_notebook(world),
        world_now=format_world_now(world, recall),
        player=format_player(world, memory, text, answer_clips=config.answer_max_clips, recall=recall),
        summaries=format_memory(world, history, back, recent=SUMMARIES_FOR_WRITER, caps=PAST_FOR_WRITER),
        recent=format_recent(world, config.recent_clips, quest.clock),
        beat_status=beat_status,
        task=(EPILOGUE_TASK if epilogue else NEXT_TASK).format(clip=world.clip, max_clips=config.max_clips_per_beat),
    )

    notes: list[str] = []
    failures: list[str] = []
    beat = None
    calls = 0
    while beat is None and calls < ATTEMPTS:
        calls += 1
        beat, why = await _call(system_prompt, user_prompt, llm, config, world.clip)
        if beat is None:
            failures.append(why)
            notes.append(f"writer: call {calls} failed ({why})")
    if beat is None:
        raise WriterFailed("Writer could not write the next beat: "
                        + (f"{failures[0]}, twice" if len(set(failures)) == 1 else "; then ".join(failures)))

    report = check(beat, world, max_clips=clip_cap(config, text), quest=quest, clip_seconds=clip_seconds)
    if report.violations:
        calls += 1
        notes.append("writer: first proposal rejected: " + "; ".join(report.violations))
        retry_prompt = (
            user_prompt
            + "\n\n## Corrections required\n\n"
            "Your previous beat was rejected by the world validator:\n"
            + "\n".join(f"- {v}" for v in report.violations)
            + "\n\nReturn a corrected beat as a single JSON object."
        )
        second, why = await _call(system_prompt, retry_prompt, llm, config, world.clip)
        if second is None:
            notes.append(f"writer: retry failed ({why}); the first beat is used, its invalid ops dropped")
        else:
            report2 = check(second, world, max_clips=clip_cap(config, text), quest=quest, clip_seconds=clip_seconds)
            if len(report2.violations) <= len(report.violations):
                beat = second
            if report2.violations:
                notes.append(
                    "writer: retry still had violations (invalid ops dropped): "
                    + "; ".join(report2.violations),
                )
            else:
                notes.append("writer: retry accepted")
    return beat, notes, calls

"""Editor: the slow-clock LLM call, off the critical path.

Runs once before the playthrough's first clip and then every
`editor_every` clips, and does it all in one call: summarises the clips
since its last run, rewrites the notebook (characters, seeds, the world's
next moves when the quest's world does not wait, intentions), notes which
of the quest's hints the player has seen or missed, rewrites its
understanding of the player and notes their new marks on the story, and
may name a checkpoint where the story turned. Its update is applied
deterministically at the first plan that finds it finished.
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
    PAST_FOR_EDITOR,
    SUMMARIES_FOR_EDITOR,
    coming_back,
    format_checkpoints,
    format_clips,
    format_memory,
    format_notebook,
    format_policy,
    format_player_editor,
    format_quest,
    format_scoreboard,
    format_world_now,
    in_play,
    named_now,
    recalled,
)
from src.story.history import History
from src.story.schemas import EditorUpdate
from src.story.player_memory import PlayerMemory
from src.story.world import WorldModel
from src.util.prompt_loader import load_prompt, prompt_path

logger = logging.getLogger(__name__)

SYSTEM_PATH: Path = prompt_path("editor.system.md")
USER_PATH: Path = prompt_path("editor.user.md")

INSTRUCTIONS = {
    "opening": (
        "The playthrough has not started; there is nothing to summarize. The "
        "player takes over on this picture: {scene}. Write the opening "
        "notebook: for each character in the scene and each of the quest's "
        "cast who matters from the start, an empty `personality` (it keeps the "
        "one World now gives it) and a `lately` from where they are when the "
        "quest begins and nothing more, since nothing has happened yet; your "
        "initial sense of what is alive; any seeds you notice; the world's "
        "first moves, if the quest says the world does not wait; and your "
        "opening intentions. No hint has been shown and the player has said "
        "nothing yet: no hints, no readings and no marks. There is no past yet "
        "either: leave `summary`, `story_so_far` and `since_checkpoint` empty, "
        "and `checkpoint` null."
    ),
    "summary": (
        "Summarise the clips since your last run into `summary`. Name a "
        "checkpoint only if a new part of the story has begun since the last "
        "one, which most runs it has not, and then rewrite the story so far. "
        "Rewrite the story since the last checkpoint and the notebook "
        "(the world's next moves included, if the world does not wait), note "
        "any hint whose standing with the player has changed, rewrite your "
        "understanding of the player, and record any new mark they have put "
        "on the story."
    ),
}


async def run(
    *,
    world: WorldModel,
    history: History,
    memory: PlayerMemory,
    quest: Quest,
    upto: int,
    llm: LLMBackend,
    config: Config,
    mode: str,
    clip_seconds: float,
) -> EditorUpdate | None:
    """`memory` is the player's memory and `upto` how many of its records
    this run reads (what came after is for the next); `mode` is "opening"
    for the run before the playthrough's first clip, "summary" for every
    other."""
    system_prompt = load_prompt(SYSTEM_PATH, policy=format_policy(), quest=format_quest(quest))
    scene = " ".join(quest.start.scene.split()).rstrip(".")
    named = named_now(world, recent=config.recent_clips, memory=memory)
    recall = recalled(world, named)
    back = coming_back(world, history, in_play(world, named, recall), shown=SUMMARIES_FOR_EDITOR)
    user_prompt = load_prompt(
        USER_PATH,
        clip=world.clip,
        clip_seconds=seconds_label(clip_seconds),
        scoreboard=format_scoreboard(world, quest),
        notebook=format_notebook(world),
        summaries=format_memory(world, history, back, recent=SUMMARIES_FOR_EDITOR, caps=PAST_FOR_EDITOR),
        clips=format_clips(world, world.last_summary, quest.clock),
        world_now=format_world_now(world, recall),
        player=format_player_editor(world, memory, upto=upto, recall=recall),
        checkpoints=format_checkpoints(world, history),
        instruction=INSTRUCTIONS.get(mode, INSTRUCTIONS["summary"]).format(scene=scene),
    )
    parsed, _ = await call_llm_structured(
        agent="editor",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        llm=llm,
        clip_no=world.clip,
        schema=EditorUpdate,
        max_tokens=config.max_tokens_editor,
    )
    if parsed is None:
        return None
    try:
        return EditorUpdate(**parsed)
    except ValidationError as exc:
        logger.warning("Editor update validation failed at clip %s: %s", world.clip, exc)
        return None

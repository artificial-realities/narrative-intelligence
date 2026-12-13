"""Editor: memory, every few steps.

Runs once after Genesis ("opening") and then every few steps, sooner after
the player speaks, all in one call: summarises the steps since its last
run, rewrites the notebook (characters, what is alive, seeds, the world's
next moves, intentions), rewrites its understanding of the player and notes
their new marks, and may name a checkpoint where the story turned.

In the baseline it runs in line, after the step's beat, so a run is the
same given the same replies; its update shapes the next beat.
"""

from __future__ import annotations

from engine.baseline.context import (
    PAST_FOR_EDITOR,
    SUMMARIES_FOR_EDITOR,
    coming_back,
    format_beats_since,
    format_canon,
    format_checkpoints,
    format_memory,
    format_notebook,
    format_player_editor,
    format_world_now,
    in_play,
    named_now,
    recalled,
)
from engine.baseline.history import History
from engine.baseline.player import PlayerMemory
from engine.baseline.prompts import ask, policy, prompt
from engine.baseline.schemas import EditorUpdate
from engine.baseline.world import WorldModel

INSTRUCTIONS = {
    "opening": (
        "The story has not started; there is nothing to summarize. The player takes over in this scene: "
        "{scene} Write the opening notebook: for each character in the scene and each who matters from the "
        "start, an empty `personality` (it keeps the one World now gives it) and a `lately` from where they "
        "are as the story begins and nothing more; your first sense of what is alive; any seeds you notice; "
        "what the world's people will do next on their own; and your opening intentions. The player has said "
        "nothing yet: no readings and no marks. There is no past yet either: leave `summary`, "
        "`story_so_far` and `since_checkpoint` empty, and `checkpoint` null."
    ),
    "summary": (
        "Summarise the steps since your last run into `summary`. Name a checkpoint only if a new part of the "
        "story has begun since the last one, which most runs it has not, and then rewrite the story so far. "
        "Rewrite the story since the last checkpoint and the notebook, rewrite your understanding of the "
        "player, and record any new mark they have put on the story."
    ),
}


async def run(*, world: WorldModel, history: History, memory: PlayerMemory, llm, mode: str,
              recent_beats: int) -> tuple[EditorUpdate | None, str]:
    """The Editor's update and "", or None and why there is none. `mode` is
    "opening" for the run before the first beat, "summary" for every other."""
    system = prompt("editor.system", policy=policy(), world=format_canon(world))
    named = named_now(world, recent=recent_beats, memory=memory)
    recall = recalled(world, named)
    back = coming_back(world, history, in_play(world, named, recall), shown=SUMMARIES_FOR_EDITOR)
    user = prompt(
        "editor.user",
        step=world.step,
        notebook=format_notebook(world),
        past=format_memory(world, history, back, recent=SUMMARIES_FOR_EDITOR, caps=PAST_FOR_EDITOR),
        beats=format_beats_since(world, world.last_summary),
        world_now=format_world_now(world, recall),
        player=format_player_editor(world, memory, upto=len(memory.records), recall=recall),
        checkpoints=format_checkpoints(world, history),
        instruction=INSTRUCTIONS[mode].format(scene=world.canon.opening),
    )
    return await ask(llm, "editor", system, user, EditorUpdate)

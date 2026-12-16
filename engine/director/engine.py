"""The director engine: the living engine with a Director that reads the
whole story for what matters to the player and paces it, and a World that
can plan fronts.

Everything is the living version's except:

1. after the player's input is heard and before the World advances, the
   **Director** (`director.py`) reads the story, keeps its threads and makes
   one move: hold, cut (skip story time; the World decides what came due on
   the way) or press (add a step to someone's agenda, for their own
   reasons), with a note for the Writer (`direct: true`);
2. the Writer's system prompt gains a short section on the Director, and its
   *Where the story stands* the Director's cut and note;
3. with `world: fronts`, the World's system prompt plans the premise's
   dangers and ambitions as fronts that escalate, with secrets that press
   and people who want something from the protagonist, in place of
   "Ordinary is fine".

`direct: false, world: plain` is the living engine (one role unused).
See README.md for what this version is for.
"""

from __future__ import annotations

from typing import Literal

from engine.director import director
from engine.director.prompts import prompt
from engine.interface import Context
from engine.living import world as offscreen
from engine.living.engine import Living
from engine.living.engine import Settings as LivingSettings

ORDINARY = ("**Ordinary is fine.** Most steps are small and plain. A world where every hour brings a crisis is "
            "as false as one where nothing happens.")


class Settings(LivingSettings):
    """The living version's options, and: `direct` (whether the Director
    runs), `direct_every` (every how many steps), `world` (`plain`: the
    living World; `fronts`: the World plans fronts), `longest_cut` (minutes)
    and `press_gap` (the fewest steps between two presses)."""

    direct: bool = True
    direct_every: int = 1
    world: Literal["plain", "fronts"] = "plain"
    longest_cut: int = 24 * 60
    press_gap: int = 3
    # Make the Director's proposed press when this many steps have passed
    # since the last turn or press, and no pressed step is still to come
    # (0: only when it chooses to press).
    press_after: int = 5


def fronts_prompt(world) -> str:
    plain = offscreen.system_prompt(world)
    if plain.count(ORDINARY) != 1:
        raise ValueError("the World's prompt no longer has the 'Ordinary is fine' paragraph to replace")
    return plain.replace(ORDINARY, prompt("world.fronts"))


class Directed(Living):
    def __init__(self, premise: str, settings: Settings, ctx: Context) -> None:
        super().__init__(premise, settings, ctx)
        self.notes = director.Notes()

    def _world_prompt(self) -> str | None:
        return fronts_prompt(self.world) if self.settings.world == "fronts" else None

    def _writer_extra(self) -> str:
        return prompt("writer.director") if self.settings.direct else ""

    async def _direct(self, text: str) -> str:
        s, world = self.settings, self.world
        # Not at the opening: there is nothing to read yet.
        if not s.direct or world.step < 2 or (world.step - 2) % s.direct_every:
            return ""
        status = self._status(text)
        d = await director.direct(world, self.off, self.notes, self.ctx.llm, self.ctx.trace, text=text,
                                  status=status, recent_beats=s.recent_beats)
        if d is None:
            return ""
        began = self.off.label()
        done, refused, note = director.apply(d, world, self.off, self.notes, longest_cut=s.longest_cut,
                                             press_gap=s.press_gap, press_after=s.press_after)
        self.ctx.trace.event("director", now=began, reading=d.reading, reading_why=d.reading_why, last_turn=d.last_turn, move=d.move, done=done, refused=refused,
                             why=d.why, frame=d.frame, cut_to=d.cut_to,
                             press=[p.model_dump() for p in d.press],
                             threads=[t.model_dump() for t in d.threads])
        return note

    def state(self) -> dict:
        return {**super().state(), "director": self.notes.model_dump(mode="json")}

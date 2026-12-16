"""The living engine: the baseline's storyteller over a world that keeps its
own time.

Genesis, the Editor and the world model are the baseline's. Added: a clock
the engine holds, and the **World**, a role that plans what each person and
force does next and when, and decides what actually happens off screen when
a step comes due (`world.py`). Every step:

1. the player's inputs go into their memory, as in the baseline;
2. the World decides the agenda steps due by now, off screen;
3. the Writer writes the beat, told the time and what the World decided,
   and says how much story time it covers;
4. code applies it moment by moment (the baseline's validator) and moves
   the clock, never past the next step due;
5. the Editor runs when due, as in the baseline.

See README.md for what this version is for and what it leaves open.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict

from engine.baseline import genesis
from engine.baseline.engine import Baseline
from engine.baseline.player import Outcome
from engine.baseline.validator import apply_moment
from engine.baseline.world import BeatRecord, MomentRecord
from engine.interface import Context
from engine.living import world as offscreen
from engine.living import writer
from engine.living.schemas import TimedBeat


class Settings(BaseModel):
    """The living version's options (`engine_settings` in a run config)."""

    model_config = ConfigDict(extra="forbid")

    max_moments: int = 4
    recent_beats: int = 4
    editor_every: int = 4
    editor_min_gap: int = 2
    # What a protagonist with nothing to do does: `pass` lets time pass to the
    # next thing that happens; `wait` lingers in one short moment, as the
    # baseline does.
    silence: Literal["pass", "wait"] = "pass"
    # The most story time one beat may cover, in minutes.
    longest_beat: int = 12 * 60
    # Put the day and time above each beat the player reads.
    show_clock: bool = False
    # What to do when the World names the protagonist as an autonomous actor.
    world_ownership: offscreen.Ownership = "unchecked"


class Living(Baseline):
    def __init__(self, premise: str, settings: Settings, ctx: Context) -> None:
        super().__init__(premise, settings, ctx)  # the Editor reads the settings it shares
        self.off = offscreen.Offscreen()

    async def step(self, inputs: list[str]) -> str:
        trace, llm, s = self.ctx.trace, self.ctx.llm, self.settings
        first = self.world is None
        if first:
            self.world = await genesis.run(self.premise, llm, trace)
            await offscreen.plan(self.world, self.off, llm, trace, system=self._world_prompt(),
                                 ownership=s.world_ownership)
            await self._editor("opening", "the story opens")
        world = self.world
        world.step += 1
        step = world.step

        text = " ".join(" ".join(i.split()) for i in inputs if i.strip())
        if text:
            last = world.beats[-1] if world.beats else None
            during = " ".join(m.action for m in last.moments) if last else world.canon.opening
            seen = {e for m in last.moments for e in m.in_scene} if last else set()
            line = self.memory.hear(text, step=step - 1, during=during, entities=seen | world.mentions(text))
            world.add_input(step, text, [line.id])

        note = await self._direct(text)
        fresh = await offscreen.advance(world, self.off, llm, trace, recent_beats=s.recent_beats,
                                        system=self._world_prompt(), ownership=s.world_ownership)
        clock = self.off.label()
        beat, notes = await writer.run(world=world, history=self.history, memory=self.memory, text=text, llm=llm,
                                       max_moments=s.max_moments, recent_beats=s.recent_beats,
                                       status=self._status(text) + note, clock=clock,
                                       offscreen=offscreen.format_offscreen(world, self.off, fresh),
                                       silence=s.silence, extra=self._writer_extra(), schema=self._beat_schema())
        trace.event("beat", beat=beat.model_dump(mode="json"), notes=notes)

        outcomes: list[tuple[list[int], str, str]] = []
        moments: list[MomentRecord] = []
        for i, moment in enumerate(beat.moments):
            report = apply_moment(beat, i, world, step=step)
            if report.applied or report.warnings:
                trace.event("applied", moment=i + 1, applied=report.applied, warnings=report.warnings)
            moments.append(MomentRecord(action=" ".join(moment.action.split()), dialogue=self._lines(moment),
                                        in_scene=list(moment.in_scene), changes=list(report.applied)))
            outcomes += report.outcomes
        world.beats.append(BeatRecord(
            step=step, intent=beat.intent, input=text, taken=beat.input if text else "none",
            taken_why=beat.input_reason if text else "", ruling=beat.ruling.text(),
            waits=beat.ruling.waits_for_player, moments=moments, ends_on=" ".join(beat.ends_on.split()),
            here=world.here,
        ))
        world.trim_beats()
        for ids, how, why in outcomes:
            if ids:
                self.memory.add(Outcome(inputs=ids, step=step, outcome=how, reason=why, beat=beat.intent))

        moved = self._elapse(beat.minutes, beat)
        trace.event("clock", began=clock, asked=beat.minutes, moved=moved, now=self.off.label())

        reason = self._editor_due()
        if reason:
            await self._editor("summary", reason)
        text_out = self._render(beat, first=first)
        return f"[{clock}]\n\n{text_out}" if s.show_clock else text_out

    # Hooks for versions that build on this one; here they change nothing.

    def _world_prompt(self) -> str | None:
        """The World's system prompt, or None for this version's."""
        return None

    async def _direct(self, text: str) -> str:
        """Runs after the player's input is heard and before the World
        advances; returns what to add to the Writer's *Where the story
        stands*."""
        return ""

    def _writer_extra(self) -> str:
        """A section added to the Writer's system prompt."""
        return ""

    def _beat_schema(self) -> type[TimedBeat]:
        """The Writer's beat schema."""
        return TimedBeat

    def _elapse(self, asked: int, beat: TimedBeat | None = None) -> int:
        """Move the clock by what the beat covered: at least a minute, at most
        `longest_beat`, never past the next step due."""
        limit = self.settings.longest_beat
        nxt = self.off.next_due()
        if nxt is not None and nxt > self.off.now:
            limit = min(limit, nxt - self.off.now)
        moved = max(1, min(asked, limit))
        self.off.now += moved
        return moved

    def _status(self, text: str) -> str:
        status = super()._status(text)
        nxt = self.off.next_due()
        if nxt is not None and nxt > self.off.now:
            status += f" The next thing due off screen is at {self.off.label(nxt)}, in {offscreen.span(nxt - self.off.now)}."
        return status

    def state(self) -> dict:
        return {**super().state(), "offscreen": self.off.model_dump(mode="json")}

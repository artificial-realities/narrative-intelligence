"""The baseline engine: Genesis, a Writer and an Editor over a typed world.

Each step is one **beat**. The first step begins the reality: Genesis turns
the premise into a world, and the Editor writes its opening notebook. Then
every step:

1. what the player typed since the last step goes into their memory and
   becomes the input this beat answers (or owes);
2. the Writer rules on what the protagonist attempts and writes the beat;
3. code applies it moment by moment (`validator.apply_moment`): only
   validated changes reach the world;
4. every few steps, or soon after the player speaks, the Editor rewrites
   the notebook and the story's memory, in line.

It returns the beat as the player reads it. Everything it decided goes to
the trace: the Genesis, each beat as proposed, what was applied and what
was dropped, the Editor's updates and what landed.

This is the quest-era engine without the quest and without video: a
starting point to measure against, not the answer.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict

from engine.baseline import editor, genesis, writer
from engine.baseline.history import History
from engine.baseline.player import Outcome, PlayerMemory
from engine.baseline.schemas import Beat
from engine.baseline.validator import apply_editor, apply_moment
from engine.baseline.world import BeatRecord, MomentRecord, WorldModel
from engine.interface import Context


class Settings(BaseModel):
    """The baseline's own options (`engine_settings` in a run config)."""

    model_config = ConfigDict(extra="forbid")

    # The most moments a beat may have.
    max_moments: int = 4
    # The beats the roles read word for word.
    recent_beats: int = 4
    # The Editor runs every this many steps, and after the player speaks, but
    # never sooner than `editor_min_gap` steps after its last run.
    editor_every: int = 4
    editor_min_gap: int = 2
    # What the Writer is told about characters' knowledge (`writer.py`):
    # `none` (the baseline), `instruct` (characters choose only from what they
    # know) or `reason` (that, and each other character's choice reasoned from
    # their side before the moments).
    perspective: Literal["none", "instruct", "reason"] = "none"


class Baseline:
    def __init__(self, premise: str, settings: Settings, ctx: Context) -> None:
        self.premise = premise
        self.settings = settings
        self.ctx = ctx
        self.world: WorldModel | None = None
        self.history = History()
        self.memory = PlayerMemory()

    async def step(self, inputs: list[str]) -> str:
        trace = self.ctx.trace
        first = self.world is None
        if first:
            self.world = await genesis.run(self.premise, self.ctx.llm, trace)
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

        beat, notes = await writer.run(world=world, history=self.history, memory=self.memory, text=text,
                                       llm=self.ctx.llm, max_moments=self.settings.max_moments,
                                       recent_beats=self.settings.recent_beats, status=self._status(text),
                                       perspective=self.settings.perspective)
        trace.event("beat", beat=beat.model_dump(mode="json"), notes=notes)

        moments: list[MomentRecord] = []
        outcomes: list[tuple[list[int], str, str]] = []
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

        reason = self._editor_due()
        if reason:
            await self._editor("summary", reason)
        return self._render(beat, first=first)

    def state(self) -> dict:
        return {
            "world": self.world.model_dump(mode="json") if self.world is not None else None,
            "history": self.history.dump(),
            "player": self.memory.model_dump(mode="json")["records"],
        }

    # ── The Editor ──────────────────────────────────────────────────

    def _editor_due(self) -> str:
        world, s = self.world, self.settings
        if world.step - world.last_editor < s.editor_min_gap:
            return ""
        if world.step - world.last_summary >= s.editor_every:
            return f"every {s.editor_every} steps"
        u = self.memory.understanding()
        if any(r.kind == "input" for r in self.memory.records[u.seen if u else 0:]):
            return "the player spoke"
        return ""

    async def _editor(self, mode: str, reason: str) -> None:
        world = self.world
        update, why = await editor.run(world=world, history=self.history, memory=self.memory, llm=self.ctx.llm,
                                       mode=mode, recent_beats=self.settings.recent_beats)
        if update is None:
            # Not again before the minimum gap: a failing Editor is not called every step.
            world.last_editor = world.step
            self.ctx.trace.event("editor_failed", mode=mode, reason=reason, why=why)
            return
        seen = len(self.memory.records)
        landed = apply_editor(world, self.history, update, at_step=world.step)
        landed += self.memory.land(update, world, at_step=world.step, seen=seen)
        self.ctx.trace.event("editor", mode=mode, reason=reason, update=update.model_dump(mode="json"),
                             landed=landed)

    # ── What the Writer and the player read ─────────────────────────

    def _status(self, text: str) -> str:
        """Where the story stands, for the Writer."""
        world = self.world
        if not world.beats:
            return ("The story opens: the player takes over in this scene: "
                    f"{world.canon.opening} Open from exactly there. Until the player says something, the "
                    "protagonist waits in the moment, as a person waits.")
        last = world.beats[-1]
        status = f'The previous beat "{last.intent}" ended on: {last.ends_on or last.moments[-1].action}'
        if not text:
            row = []
            for b in reversed(world.beats):
                if not b.waits:
                    break
                row.append(b)
                if b.input:
                    break
            if len(row) > 1:
                status += (f" The protagonist has waited for the player through {len(row) - 1} "
                           f"beat{'s' if len(row) > 2 else ''}, since step {row[-1].step}.")
        return status

    def _lines(self, moment) -> list[str]:
        out = []
        for d in moment.dialogue:
            speaker = self.world.resolve(d.speaker)
            out.append(f"{speaker.name if speaker else d.speaker}: {' '.join(d.line.split())}")
        return out

    def _render(self, beat: Beat, *, first: bool) -> str:
        """The beat as the player reads it."""
        parts = [self.world.canon.briefing] if first and self.world.canon.briefing else []
        for moment in beat.moments:
            lines = [" ".join(moment.action.split())]
            for d in moment.dialogue:
                speaker = self.world.resolve(d.speaker)
                how = f" ({' '.join(d.delivery.split())})" if d.delivery.strip() else ""
                lines.append(f'{speaker.name if speaker else d.speaker}{how}: "{" ".join(d.line.split())}"')
            parts.append("\n".join(lines))
        return "\n\n".join(p for p in parts if p)

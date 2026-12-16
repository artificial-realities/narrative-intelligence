"""The holders engine: the living engine with the fronts World, secrets that
want out, and two rules in place of the director version's Director.

Everything is the living version's except:

1. the World plans fronts (the director version's `world: fronts`);
2. **secrets** (`secrets: true`): after its plan, the World names the truths
   that would matter to the protagonist and that the player was not told,
   each with a *teller* who wants it out, a reason, a cost and what holds
   them back; their first steps join the agendas, and the World's system
   prompt carries the ledger from then on (`secrets.py`). The Writer's
   prompt gains a short section on people who come to tell;
3. **a timer** (`press_after`): when that many steps have passed with
   nobody arriving where the protagonist is and no press, the **Reader**
   (who sees only what the player saw) says how much of each secret the
   player knows; if nothing came out since its last reading, the engine
   sends the teller of a buried secret to the protagonist now, and the
   World decides what happens. One at a time: not while the last teller
   sent has not yet reached the scene (for up to twice `press_after`
   steps). No model judges when;
4. **rest** (`rest: true`): the Writer says how much longer the protagonist
   would sleep or wait after a beat (`rest`), and the engine skips that
   time, at most `longest_rest` minutes; the World decides what came due
   on the way, at the next step.

See README.md for what this version is for.
"""

from __future__ import annotations

from engine.director.engine import fronts_prompt
from engine.holders import secrets as ledger_
from engine.holders.prompts import prompt
from engine.holders.schemas import RestingBeat
from engine.interface import Context
from engine.living import world as offscreen
from engine.living.engine import Living
from engine.living.engine import Settings as LivingSettings
from engine.living.schemas import TimedBeat

CONTRACT = "\n\n---\n\n# Technical contract\n"


class Settings(LivingSettings):
    """The living version's options, and: `secrets` (the ledger and its
    presses), `most_secrets`, `press_after` (steps without an arrival or a
    press before the timer reads and presses; 0: never), `most_presses`
    (per secret), `rest` (skip sleep and long waits) and `longest_rest`
    (minutes)."""

    secrets: bool = True
    most_secrets: int = 6
    press_after: int = 5
    most_presses: int = 2
    rest: bool = True
    longest_rest: int = 12 * 60


class Holders(Living):
    def __init__(self, premise: str, settings: Settings, ctx: Context) -> None:
        super().__init__(premise, settings, ctx)
        self.ledger = ledger_.Ledger()
        self.chosen = False
        self.last_arrival = 0
        self.last_press = 0
        self.skipped = ""  # the note for the Writer after a rest skip
        self.here_before = ""
        # The teller last sent, until they reach the protagonist's scene.
        self.awaiting = ""

    # ── The World ───────────────────────────────────────────────────

    def _world_prompt(self) -> str | None:
        system = fronts_prompt(self.world)
        if not self.chosen or not self.ledger.held:
            return system
        if system.count(CONTRACT) != 1:
            raise ValueError("the World's prompt has no single Technical contract section")
        section = ledger_.world_section(self.world, self.ledger)
        return system.replace(CONTRACT, "\n\n---\n\n" + section + CONTRACT)

    # ── The Writer ──────────────────────────────────────────────────

    def _writer_extra(self) -> str:
        parts = []
        if self.settings.secrets:
            parts.append(prompt("writer.holders"))
        if self.settings.rest:
            parts.append(prompt("writer.rest"))
        return "\n\n".join(parts)

    def _beat_schema(self) -> type[TimedBeat]:
        return RestingBeat if self.settings.rest else TimedBeat

    def _elapse(self, asked: int, beat: TimedBeat | None = None) -> int:
        moved = super()._elapse(asked, beat)
        rest = getattr(beat, "rest", 0) if self.settings.rest else 0
        if rest > 0:
            began = self.off.label()
            skip = min(rest, self.settings.longest_rest)
            self.off.now += skip
            self.skipped = (f" **The story has skipped ahead** {offscreen.span(skip)} while the protagonist "
                            f"rested, from {began} to {self.off.label()}.")
            self.ctx.trace.event("rest", began=began, asked=rest, skipped=skip, now=self.off.label())
        return moved

    # ── Each step, before the World advances ────────────────────────

    async def _direct(self, text: str) -> str:
        s, world, trace = self.settings, self.world, self.ctx.trace
        note, self.skipped = self.skipped, ""
        self.here_before = world.here
        if s.secrets and not self.chosen:
            self.chosen = True
            await ledger_.choose(world, self.off, self.ledger, self.ctx.llm, trace,
                                 system=fronts_prompt(world), most=s.most_secrets)
        if not s.secrets or s.press_after <= 0 or not self.ledger.held:
            return note
        quiet = world.step - max(self.last_arrival, self.last_press)
        if quiet < s.press_after:
            return note
        if self.awaiting and quiet < 2 * s.press_after:
            # One at a time: the last teller sent has not reached the scene yet.
            return note
        rose = await ledger_.read(world, self.ledger, self.ctx.llm, trace)
        if rose:
            # Something came out since the last reading: that was a turn.
            self.last_press = world.step - 1
            return note
        h = ledger_.target(world, self.off, self.ledger, most_presses=s.most_presses)
        if h is None:
            trace.event("press", done=False, why="no buried secret with a teller left")
            self.last_press = world.step
            return note
        step = ledger_.press(world, self.off, h)
        self.last_press = world.step
        self.awaiting = h.secret.teller
        trace.event("press", done=True, secret=h.secret.truth, teller=h.secret.teller, quiet=quiet,
                    step=step.model_dump())
        return note

    async def step(self, inputs: list[str]) -> str:
        out = await super().step(inputs)
        world = self.world
        here = self.here_before or world.here
        for h in self.off.chronicle:
            if h.step == world.step and any(c.endswith((f"location={here}", f" at {here}")) or
                                            f"location={here}," in c for c in h.changes):
                self.last_arrival = world.step
        if not self.settings.secrets:
            return out
        if self.awaiting and world.beats and any(self.awaiting in m.in_scene for m in world.beats[-1].moments):
            self.awaiting = ""
        said = " / ".join(i.text for i in world.inputs if i.step == world.step and i.text.strip())
        self.ledger.unread.append(f"### Step {world.step}\n" + (f"The player typed: {said}\n\n" if said else "")
                                  + out)
        return out

    def state(self) -> dict:
        return {**super().state(), "secrets": self.ledger.model_dump(mode="json"),
                "timer": {"last_arrival": self.last_arrival, "last_press": self.last_press,
                          "awaiting": self.awaiting}}

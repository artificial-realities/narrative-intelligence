"""What the living version's roles return, beyond the baseline's.

- The **Writer** returns a `TimedBeat`: the baseline's beat with `minutes`,
  the story time it covers, so that the engine can keep the clock.
- The **World** returns a `WorldPlan` when the reality begins (the time of
  day it opens, and an agenda for each person and force) and a
  `WorldAdvance` when agenda steps come due (what actually happened, and
  the agendas rewritten).

Times are whole minutes since the story began.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from engine.baseline.schemas import EntityOp, Moment, OwedOutcome, Ruling


class TimedBeat(BaseModel):
    """The baseline's `Beat` with `minutes`, after `ends_on`: the story time
    from its first moment to its end."""

    ruling: Ruling
    intent: str
    moments: list[Moment]
    ends_on: str
    minutes: int
    input: Literal["none", "absorbed", "deferred", "declined"] = "none"
    input_reason: str = ""
    owed: list[OwedOutcome] = Field(default_factory=list)


class AgendaStep(BaseModel):
    """`at` the minute it is due, `where` a place id, `what` happens if
    nothing intervenes, `unless` what would stop or change it."""

    at: int
    where: str
    what: str
    unless: str


class Agenda(BaseModel):
    """`who` is a character id or the name of a force (a boat, the weather)."""

    who: str
    wants: str
    steps: list[AgendaStep]


class WorldPlan(BaseModel):
    """`opens_at`: the time of day the story opens, minutes after midnight."""

    opens_at: int
    agendas: list[Agenda]


class WorldEvent(BaseModel):
    """What actually happened: when, who, where, what, who knows of it, and
    the lasting changes it made off screen."""

    at: int
    who: str
    where: str
    what: str
    known_by: list[str]
    ops: list[EntityOp] = Field(default_factory=list)


class WorldAdvance(BaseModel):
    events: list[WorldEvent]
    agendas: list[Agenda]

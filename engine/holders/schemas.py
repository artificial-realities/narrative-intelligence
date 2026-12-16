"""What the holders version's roles return, beyond the living version's.

- The **World**, once after its plan, returns `Secrets`: for each truth
  that would matter to the protagonist and that they do not know, who
  holds it and someone who wants it out, why, what telling would cost
  them, what holds them back now, and their first step towards telling.
- The **Writer** returns a `RestingBeat`: the living beat with `rest`, the
  minutes the protagonist would go on sleeping or waiting after it if
  nothing happened. The engine skips that time.
- The **Reader**, who sees only what the player saw, returns a `Reading`:
  how much the player knows of each secret.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

from engine.living.schemas import AgendaStep, TimedBeat

Known = Literal["nothing", "a hint", "part", "all"]
KNOWN: tuple[str, ...] = ("nothing", "a hint", "part", "all")


class Secret(BaseModel):
    """`truth`: the number of the truth (1 for the first); `about`: what the
    protagonist does not know, in one sentence; `holders`: who knows it;
    `teller`: the holder who wants it out; `why`: the teller's own reason;
    `cost`: what telling costs them; `holding_back`: what keeps them from
    telling now; `first`: their next step towards getting it out."""

    truth: int
    about: str
    holders: list[str]
    teller: str
    why: str
    cost: str
    holding_back: str
    first: AgendaStep


class Secrets(BaseModel):
    secrets: list[Secret]


class RestingBeat(TimedBeat):
    """`rest`: when the beat ends with the protagonist asleep, or waiting with
    nothing they mean to do until something comes, how many more minutes
    they would stay so if nothing happened; otherwise 0."""

    rest: int = 0


class Known1(BaseModel):
    """How much the player knows of secret `secret` (its number), and the
    step that showed the most of it (0 if none)."""

    secret: int
    knows: Known
    step: int


class Reading(BaseModel):
    secrets: list[Known1]

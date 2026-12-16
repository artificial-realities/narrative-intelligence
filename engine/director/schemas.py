"""What the Director returns: its reading of the story, the threads that
matter, and one move.

- `hold`: let the scene play.
- `cut`: skip story time to `cut_to` (a minute); the World decides what
  came due meanwhile, and the Writer opens the beat there.
- `press`: add one step to a person's or force's agenda (`press`), so
  that a thread reaches the protagonist sooner, for that person's own
  reasons. The World still decides what actually happens when it is due.

`reading` is how the story stands for a player; `last_turn` the step of
the latest beat in which something that matters to the protagonist
changed that the player did not start. The Director always proposes the
press it would make (`press`, one candidate) even when it holds: the
engine makes it when no turn has come for some steps, so that the timing
is code's and the content the Director's.

`frame` is a note for the Writer on what this beat could turn on, with any
move or none.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class Thread(BaseModel):
    """A dramatic question the story holds open, what rides on it for the
    protagonist, who carries it, how much the player knows of it, and how
    close it is to coming to a head (0 cold, 3 boiling)."""

    question: str
    stakes: str
    who: list[str]
    player_knows: Literal["nothing", "a hint", "part", "all"]
    heat: int


class Press(BaseModel):
    """An agenda step for `who`, as the World's (`at` a minute, `where` a
    place id, `what` happens if nothing intervenes, `unless`), with `wants`
    (used only when `who` has no agenda yet) and `why_now`: why this person
    or force would do it now, from its own want and what has happened."""

    who: str
    wants: str
    at: int
    where: str
    what: str
    unless: str
    why_now: str


class Direction(BaseModel):
    reading: Literal["alive", "building", "flat", "circling", "crowded"]
    reading_why: str
    last_turn: int
    threads: list[Thread]
    move: Literal["hold", "cut", "press"]
    cut_to: int
    press: list[Press]
    why: str
    frame: str

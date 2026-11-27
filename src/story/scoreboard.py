"""The quest's scoreboard: how the quest stands, owned by code.

The Writer claims; code checks the mechanics and keeps the record
(`validator.apply_clip`). The scoreboard holds:

- **the story clock**: story seconds since the quest began. Every clip
  adds its own length, so a protagonist who lingers costs little story time, and
  a clip may skip time at its start (`minutes_pass`), as a cut to later
  does. When the clock reaches the quest's deadline the quest is lost, by
  itself, whatever is happening.
- **the objectives done**, each with the clip and the evidence on screen
  the Writer gave.
- **the deed log**: each deed the Writer claimed, with the size it picked
  against the quest's scoring guide, the fixed points code gave that size
  and the clip it happened in. The same deed counts once.
- **the outcome**: ongoing, won or lost, at which clip and why. No win
  while a required objective is not done; a finished quest stays finished.
  After it comes the epilogue; once its last clip is emitted the
  playthrough is `finished`.

Code never judges whether a deed was good or a claim deserved: that is the
Writer's ruling. The scoreboard lives in the world model, so a clip that
never reaches the screen takes its claims back with it.
"""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field

from src.models.quest import Quest, span

Outcome = Literal["ongoing", "won", "lost"]
DeedKind = Literal["good", "bad"]
DeedSize = Literal["small", "large", "huge"]

# The most story time one clip may skip: a day. More is a slip of the
# pen, not a cut to later.
MAX_SKIP_MINUTES = 24 * 60
_FILLER = frozenset({"a", "an", "the", "his", "her", "their", "its"})


def deed_words(text: str) -> str:
    """A deed as plain words, so the same deed written twice is found: case,
    punctuation and articles do not make it new."""
    return " ".join(w for w in re.sub(r"[^a-z0-9]+", " ", text.lower()).split() if w not in _FILLER)


class Done(BaseModel):
    """An objective done at `clip`, as the Writer showed it."""

    objective: str
    clip: int
    evidence: str = ""


class Deed(BaseModel):
    """A scored deed: what it was (as the player sees it), its kind and size,
    the points code gave it and the clip it happened in."""

    clip: int
    deed: str
    kind: DeedKind
    size: DeedSize
    points: int
    evidence: str = ""

    def label(self) -> str:
        return f"{self.points:+d} {self.deed}"


class Scoreboard(BaseModel):
    """`seconds` is the story clock; `outcome_at` the story time the quest
    ended at, for the end card; `finished` that the epilogue has been
    emitted, after which nothing more is played."""

    seconds: int = 0
    done: list[Done] = Field(default_factory=list)
    deeds: list[Deed] = Field(default_factory=list)
    outcome: Outcome = "ongoing"
    outcome_clip: int = 0
    outcome_at: int = 0
    outcome_why: str = ""
    finished: bool = False

    @property
    def ended(self) -> bool:
        return self.outcome != "ongoing"

    def is_done(self, objective: str) -> bool:
        return any(d.objective == objective for d in self.done)

    def unmet(self, quest: Quest) -> list[str]:
        """The required objectives not done yet: no win while there are any."""
        return [o.id for o in quest.required() if not self.is_done(o.id)]

    def counted(self, deed: str) -> Deed | None:
        """The logged deed this one repeats, if any."""
        said = deed_words(deed)
        return next((d for d in self.deeds if deed_words(d.deed) == said), None)

    def deed_points(self) -> int:
        return sum(d.points for d in self.deeds)

    def score(self, quest: Quest) -> int:
        """Every deed's points, and the win's if the quest was won. A loss
        keeps its points."""
        return self.deed_points() + (quest.scoring.win if self.outcome == "won" else 0)

    def end(self, outcome: Outcome, *, clip: int, why: str) -> None:
        self.outcome, self.outcome_clip, self.outcome_at = outcome, clip, self.seconds
        self.outcome_why = sentence(why)


def sentence(text: str) -> str:
    """Text as a sentence: capitalised, ending on a full stop."""
    text = " ".join(text.split())
    if text and text[-1] not in ".!?":
        text += "."
    return text[:1].upper() + text[1:]


def left_label(seconds: int | None) -> str:
    """The time left before a deadline, rounded up to the minute, so the
    clock never reads as further along than it is."""
    if seconds is None:
        return ""
    return span(-(-seconds // 60) * 60) + " left" if seconds > 0 else "time is up"


class Overlay(BaseModel):
    """What the page shows over a clip: the clock (when the quest has a
    deadline) and how much time is left, the score, the deeds this clip
    scored, and the outcome."""

    clock: str = ""
    left: str = ""
    score_name: str = ""
    score: int = 0
    deeds: list[str] = Field(default_factory=list)
    outcome: Outcome = "ongoing"


def overlay(board: Scoreboard, quest: Quest, deeds: list[Deed] = ()) -> Overlay:
    left = quest.clock.left(board.seconds)
    return Overlay(
        clock=quest.clock.label(board.seconds) if left is not None else "",
        left=left_label(left),
        score_name=quest.scoring.name, score=board.score(quest),
        deeds=[d.label() for d in deeds], outcome=board.outcome,
    )

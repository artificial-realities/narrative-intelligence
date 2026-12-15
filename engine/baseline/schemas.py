"""What the three roles return, as strict structured outputs.

The schemas stay inside OpenAI's strict subset: every field a plain type,
a list or a nested model, no free-form dicts. Checking them against the
world happens in `validator.py`, not here.

- **Genesis** turns the premise into the reality's first state: what the
  player is told, the tone, the world's truths, its places, people and
  things, the protagonist the player guides and the scene they take over.
- **Writer** writes a **beat** each step: first a `ruling` on what the
  protagonist attempts and whether it works, then one to a few
  **moments**, each with what happens, what is said, who and what is in
  the scene, and the world changes it makes. Moments have no fixed
  length: a beat lasts as long as its action does.
- **Editor** writes a memory update every few steps: a summary, the
  rewritten notebook, its understanding of the player, the player's marks
  on the story, and, where the story turned, a checkpoint.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

EntityKind = Literal["character", "thing", "location"]


# ── Genesis ──────────────────────────────────────────────────────────

class GenesisPlace(BaseModel):
    """`handle` is the id the place goes by (lowercase words joined by
    underscores); `about` is for the roles: what is there and how far it is
    to the other places."""

    handle: str
    name: str
    look: str
    about: str


class GenesisCharacter(BaseModel):
    handle: str
    name: str
    look: str
    personality: str
    voice: str
    state: str
    place: str


class GenesisThing(BaseModel):
    handle: str
    name: str
    look: str
    state: str
    place: str
    about: str


class Genesis(BaseModel):
    """The reality as it begins. `opening_place` is the handle of the place
    the player takes over in, `in_opening` the handles of whoever and
    whatever is in that scene besides the protagonist, and `opening` the
    scene itself, as the player first finds it."""

    briefing: str
    tone: str
    truths: list[str]
    places: list[GenesisPlace]
    protagonist: GenesisCharacter
    characters: list[GenesisCharacter]
    things: list[GenesisThing]
    opening_place: str
    in_opening: list[str]
    opening: str


# ── Writer ───────────────────────────────────────────────────────────

class EntityOp(BaseModel):
    """One world change, in the moment it happens.

    `entity` is an existing id for `update`/`remove`, or a handle for
    `introduce` (the id is made from it; `name`, when given, is what it is
    called). Empty strings mean "unchanged". `look` is how a new entity
    looks, or the whole new look of one whose appearance changes for good;
    a new character also gives its `personality` and `voice`. `state` is
    the entity at the end of the moment, in prose, replacing its last one.
    `location` moves it to another place. `present: true` brings back one
    that left the story; a `name` on an update renames it (its id stays,
    and its earlier names still find it)."""

    op: Literal["introduce", "update", "remove"]
    entity: str
    name: str = ""
    kind: EntityKind = "thing"
    look: str = ""
    personality: str = ""
    voice: str = ""
    state: str = ""
    location: str = ""
    present: bool | None = None


class DialogueLine(BaseModel):
    speaker: str
    line: str
    delivery: str = ""


class Moment(BaseModel):
    """One moment of a beat. `action` is what happens, as the player reads
    it; `in_scene` the ids of everyone and everything in the scene during
    it, what they carry or wear included."""

    action: str
    dialogue: list[DialogueLine] = Field(default_factory=list)
    in_scene: list[str] = Field(default_factory=list)
    ops: list[EntityOp] = Field(default_factory=list)


class OwedOutcome(BaseModel):
    """An owed input this beat resolves, by its id: `delivered`, or `let go`
    (the story has moved past it, or the player changed their mind)."""

    input: int
    outcome: Literal["delivered", "let go"]
    reason: str


class Ruling(BaseModel):
    """What the Writer decides before it writes: what the protagonist
    `attempt`s, whether it works, and which of the world's truths decide
    it. `waits_for_player`: by the beat's end the protagonist has done what
    they were told, or reached a moment that needs the player, and waits."""

    attempt: str
    verdict: Literal["works", "partly", "fails", "nothing attempted"]
    because: str
    waits_for_player: bool

    def text(self) -> str:
        attempt = " ".join(self.attempt.split()).rstrip(".")
        because = " ".join(self.because.split()).rstrip(".")
        head = f"{attempt}: {self.verdict}" if attempt else self.verdict
        return head + (f" ({because})" if because else "") + ("; then waits for the player" if self.waits_for_player else "")


class Beat(BaseModel):
    """The Writer's whole output for one step. `ends_on` is where things
    stand when the beat is over; `input` how it takes the player's input,
    and `owed` the owed inputs it resolves."""

    ruling: Ruling
    intent: str
    moments: list[Moment]
    ends_on: str
    input: Literal["none", "absorbed", "deferred", "declined"] = "none"
    input_reason: str = ""
    owed: list[OwedOutcome] = Field(default_factory=list)



class Choice(BaseModel):
    """A decision someone other than the protagonist makes in a beat,
    thought through from their side before the moments show it: what they
    choose between, what they are `aware` of that bears on it, what bears on
    it that they are `unaware` of (truths the Writer knows included), and
    what they choose from what they are aware of alone, and why."""

    who: str
    options: str
    aware: str
    unaware: str
    chooses: str


class ReasonedBeat(BaseModel):
    """A `Beat` with the other characters' `choices` reasoned before its
    moments (the setting `perspective: reason`). The fields are a Beat's,
    in its order, with `choices` before `moments` so that the reasoning is
    written before the moments that show it."""

    ruling: Ruling
    intent: str
    choices: list[Choice] = Field(default_factory=list)
    moments: list[Moment]
    ends_on: str
    input: Literal["none", "absorbed", "deferred", "declined"] = "none"
    input_reason: str = ""
    owed: list[OwedOutcome] = Field(default_factory=list)

# ── Editor ───────────────────────────────────────────────────────────

class CharacterPortrait(BaseModel):
    """`personality` is who the character is at heart and changes slowly:
    empty keeps the one it has, and a new one needs `because`, what in the
    story changed it. `lately` is how it has been behaving and why."""

    entity: str
    personality: str
    because: str
    lately: str


class Seed(BaseModel):
    seed: str
    potential: str


class Notebook(BaseModel):
    """`world_moves` is what the world's people do next on their own,
    whether or not the protagonist is there."""

    characters: list[CharacterPortrait] = Field(default_factory=list)
    alive: str = ""
    seeds: list[Seed] = Field(default_factory=list)
    world_moves: str = ""
    intentions: str = ""


class Reading(BaseModel):
    """One thing the Editor reads in the player, and the ids of the inputs
    (`#n`) it rests on."""

    reading: str
    grounds: list[int]


class PlayerUnderstanding(BaseModel):
    readings: list[Reading] = Field(default_factory=list)
    lately: str = ""
    unknown: str = ""


class NewMark(BaseModel):
    """Something the player put into the story, the inputs it came from, and
    the id of a recorded mark it replaces (0: none)."""

    mark: str
    inputs: list[int]
    replaces: int


class CheckpointOut(BaseModel):
    """Where the story turned: the step `at`, a `name` for it, and a
    `summary` of the story from the checkpoint before up to there."""

    at: int
    name: str
    summary: str


class EditorUpdate(BaseModel):
    """In the order the Editor writes it: a `summary` of the steps since its
    last run; a `checkpoint` where the story turned, with `story_so_far`
    rewritten (only then); `since_checkpoint` rewritten ("": keep it); the
    notebook; its understanding of the player; the player's new marks."""

    summary: str = ""
    checkpoint: CheckpointOut | None = None
    story_so_far: str = ""
    since_checkpoint: str = ""
    notebook: Notebook
    player: PlayerUnderstanding = Field(default_factory=PlayerUnderstanding)
    marks: list[NewMark] = Field(default_factory=list)
    rationale: str = ""

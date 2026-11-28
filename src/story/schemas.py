"""Structured outputs for the Writer and Editor calls.

Both schemas are consumed through OpenAI strict structured outputs, so
they stay inside the strict subset: no free-form dicts, every field a
plain type, list or nested model. Validation against the world happens
in `src/story/validator.py`, not here.

Writer writes a **beat**: one action or state of the story that lasts a
few clips. It rules first (what the protagonist attempts, whether it works, and
which of the world's truths decide that), then writes the clips. Each
clip carries its own picture, the world changes that happen in it and
what it claims for the quest's scoreboard (time skipped, objectives done,
deeds, an ending), so a beat can be cut short by the player after any
clip and the world and the scoreboard stay true to what was rendered.

Editor writes a **notebook update**: a summary of the clips since its last
run, the story since the last checkpoint, the rewritten notebook
(characters, seeds, intentions), its understanding of the player with
the inputs each reading rests on, the player's new marks on the story,
and, where it sees the story turned, a checkpoint with the story so far
rewritten.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

EntityKind = Literal["character", "prop", "location"]


class EntityOp(BaseModel):
    """One world change proposed by Writer, in the clip where it happens.

    `entity` is an existing entity id for `update`/`remove`, or a handle
    for a new thing for `introduce` (its id is made from it, and `name`,
    when given, is what it is called). Empty strings mean "unchanged".
    `look` is how a new thing looks (introduce), or the whole new look of
    an existing character, prop or place whose appearance changes for good
    (update); a new character also gives its `personality`, as the quest
    gives its cast, and how its `voice` sounds, so it is registered
    once and stays the same. An update may give a character the voice it
    lacks, or a new one; personality is Editor's to rewrite. `state` is the
    entity at the end of the clip, in prose, replacing its last one. An
    update with `present: true` brings back one that left the story, and
    one with a `name` renames it: the name it goes by from now on (its id
    stays, and its earlier names still find it).
    """

    op: Literal["introduce", "update", "remove"]
    entity: str
    name: str = ""
    kind: EntityKind = "prop"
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


class ObjectiveClaim(BaseModel):
    """An objective of the quest done in this clip (its id), and what on
    screen shows it."""

    objective: str
    evidence: str


class DeedClaim(BaseModel):
    """A deed the protagonist does in this clip, judged against the quest's
    scoring guide: `deed` is how the player sees it ("saved the miller's
    chicken"), `kind` good or bad, `size` the guide's tier (code turns it
    into points), `evidence` what on screen shows it."""

    deed: str
    kind: Literal["good", "bad"]
    size: Literal["small", "large", "huge"]
    evidence: str


class InFrame(BaseModel):
    """A character in a clip's final image, and where it stands in the
    frame. The video model tells people apart by where they are, so the
    next clip names each one by its place."""

    entity: str
    side: Literal["left", "centre", "right"]
    depth: Literal["foreground", "background"]

    def place(self) -> str:
        side = {"left": "on the left", "centre": "in the middle", "right": "on the right"}[self.side]
        return side + (", in the background" if self.depth == "background" else "")


class ClipSpec(BaseModel):
    """One clip of a beat: the next few seconds of continuous picture.
    `action` is the only prose the story has; the transcript, the page and
    Editor's log all read it. `in_frame`: the characters in its final
    image and where each stands; one who leaves the picture during the
    clip is in `on_screen` but not here.

    `cut_to` ("" = the clip continues the shot): the shot the clip cuts
    to, at its start; the clip's action, end state and camera move then
    belong to that shot, which holds after the clip until a camera move or
    another cut. `minutes_pass`: story minutes skipped at the clip's start,
    beyond its own few seconds (a cut to later).

    For the scoreboard: `objectives_done` and `deeds` in this clip, and
    `ending` when the quest is won or lost in it, with `ending_why` (how
    the goal was reached, or which way it was lost) and, for a loss,
    `ending_loss`: the id of the quest's way to lose that it shows."""

    cut_to: str = ""
    minutes_pass: int = 0
    action: str
    end_state: str
    camera_motion: str = "static"
    ambient_sound: str = ""
    on_screen: list[str] = Field(default_factory=list)
    in_frame: list[InFrame] = Field(default_factory=list)
    dialogue: list[DialogueLine] = Field(default_factory=list)
    entity_ops: list[EntityOp] = Field(default_factory=list)
    objectives_done: list[ObjectiveClaim] = Field(default_factory=list)
    deeds: list[DeedClaim] = Field(default_factory=list)
    ending: Literal["none", "won", "lost"] = "none"
    ending_why: str = ""
    ending_loss: str = ""

    def action_text(self) -> str:
        text = " ".join(self.action.split())
        if text and text[-1] not in ".!?":
            text += "."
        cut = " ".join(self.cut_to.split()).rstrip(".")
        if cut:
            text = f"Cut to {cut}. {text}".strip()
        return text


class OwedOutcome(BaseModel):
    """An owed input this beat resolves, by its id: `delivered` (this beat
    delivers it) or `let go` (the story has moved past it, or the player
    changed their mind), and why."""

    input: int
    outcome: Literal["delivered", "let go"]
    reason: str


class Ruling(BaseModel):
    """What the Writer decides before it writes a beat: what the protagonist
    `attempt`s in it (the player's instruction, or what they are still
    doing; "" when they only wait), whether it works (`verdict`), and which
    of the world's truths and rules decide that (`because`).
    `waits_for_player`: by the beat's end the protagonist has done what they were
    told, or reached a moment that needs the player's decision, and waits."""

    attempt: str
    verdict: Literal["works", "partly", "fails", "nothing attempted"]
    because: str
    waits_for_player: bool

    def text(self) -> str:
        attempt = " ".join(self.attempt.split()).rstrip(".")
        because = " ".join(self.because.split()).rstrip(".")
        head = f"{attempt}: {self.verdict}" if attempt else self.verdict
        return head + (f" ({because})" if because else "") + ("; then waits for the player" if self.waits_for_player else "")


def _no_ruling() -> Ruling:
    return Ruling(attempt="", verdict="nothing attempted", because="", waits_for_player=False)


class BeatPlan(BaseModel):
    """Writer's whole output: one beat, one to a few clips, after its
    `ruling`. `input` is how the beat takes the player's input, and `owed`
    the owed inputs it resolves."""

    ruling: Ruling = Field(default_factory=_no_ruling)
    intent: str
    framing: str
    clips: list[ClipSpec]
    input: Literal["none", "absorbed", "deferred", "declined"] = "none"
    input_reason: str = ""
    owed: list[OwedOutcome] = Field(default_factory=list)


# ── Editor schemas ────────────────────────────────────────────────────

class CharacterPortrait(BaseModel):
    """`personality` is who the character is at heart, and changes slowly:
    empty keeps the one it has, so it is not reworded on every run, and a
    new one needs `because`, what in the story changed it. `lately` is how
    it has been behaving and why, rewritten each run."""

    entity: str
    personality: str
    because: str
    lately: str


class Seed(BaseModel):
    seed: str
    potential: str


class Notebook(BaseModel):
    """`world_moves` is what the world does next on its own, when the quest
    says it does not wait for the protagonist: the move, when it comes, and how it
    shows on screen ("" when the world waits)."""

    characters: list[CharacterPortrait] = Field(default_factory=list)
    alive: str = ""
    seeds: list[Seed] = Field(default_factory=list)
    world_moves: str = ""
    intentions: str = ""


class HintNote(BaseModel):
    """Where one of the quest's hints stands with the player, as Editor
    judges it: `seen` (it reached the screen and the player could take it
    in) or `missed` (its moment came and went without reaching them), and
    a short `note` on how."""

    hint: str
    status: Literal["seen", "missed"]
    note: str


class Reading(BaseModel):
    """One thing Editor reads in the player, and the ids of the inputs
    (`#n`) it rests on."""

    reading: str
    grounds: list[int]


class PlayerUnderstanding(BaseModel):
    """Editor's understanding of the player: a few readings, what they lean
    toward `lately`, and what is `unknown`."""

    readings: list[Reading] = Field(default_factory=list)
    lately: str = ""
    unknown: str = ""


class NewMark(BaseModel):
    """Something the player put into the story, the inputs it came from,
    and the id of a recorded mark it replaces (0: none), when the player
    changed their mind."""

    mark: str
    inputs: list[int]
    replaces: int


class CheckpointOut(BaseModel):
    """Where Editor sees the story turned: the clip `at`, a `name` for it and
    a `summary` of the story from the checkpoint before up to there."""

    at: int
    name: str
    summary: str


class EditorUpdate(BaseModel):
    """Editor's output, in the order it writes it: `summary` of the clips
    since its last run; a `checkpoint` where the story turned, with
    `story_so_far`, everything up to it, rewritten (only with a
    checkpoint); `since_checkpoint`, the story since the last checkpoint
    rewritten ("": keep it); the rewritten notebook; the quest's hints
    whose standing with the player changed; its understanding of the
    player and the marks it has newly noticed."""

    summary: str = ""
    checkpoint: CheckpointOut | None = None
    story_so_far: str = ""
    since_checkpoint: str = ""
    notebook: Notebook
    hints: list[HintNote] = Field(default_factory=list)
    player: PlayerUnderstanding = Field(default_factory=PlayerUnderstanding)
    marks: list[NewMark] = Field(default_factory=list)
    rationale: str = ""

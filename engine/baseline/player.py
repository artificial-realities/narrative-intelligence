"""The player's memory: what the person has said and put into the story,
and the Editor's understanding of them.

Every record carries the step it happened at. Nothing is edited or
removed: the memory is append-only and part of the engine's state.

Facts and interpretation are kept apart. Code writes the facts: each input
as it arrives, with what the last step showed (`Input`), and what the story
did with it (`Outcome`: how a beat took it, a deferred one later delivered
or let go). The Editor writes the interpretation: its understanding of the
player, each reading citing the inputs it rests on (`Understanding`), and
the player's marks on the story (`Mark`).
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter

from engine.baseline.schemas import EditorUpdate, PlayerUnderstanding, Reading
from engine.baseline.world import WorldModel, words

# The Editor's readings of the player, as it is told: a few.
READINGS_KEPT = 6

OutcomeKind = Literal["absorbed", "deferred", "declined", "delivered", "let go"]


class Input(BaseModel):
    """An input as the player typed it, after step `step` (0: before the
    first), `during` what that step showed, `entities` who and what was in
    the scene or named by the input."""

    kind: Literal["input"] = "input"
    id: int
    step: int
    text: str
    during: str = ""
    entities: list[str] = Field(default_factory=list)


class Outcome(BaseModel):
    """What the story did with inputs (`inputs`), in the beat at `step`."""

    kind: Literal["outcome"] = "outcome"
    inputs: list[int]
    step: int
    outcome: OutcomeKind
    reason: str = ""
    beat: str = ""


class Mark(BaseModel):
    """Something the player put into the story, as the Editor noticed it: a
    name, a decision, a relationship, a change. `step` is where it entered
    the story, `entities` what it touches, and `replaces` the mark it takes
    the place of, when the player changed their mind."""

    kind: Literal["mark"] = "mark"
    id: int
    step: int
    mark: str
    inputs: list[int]
    entities: list[str] = Field(default_factory=list)
    replaces: int = 0


class Understanding(PlayerUnderstanding):
    """The Editor's understanding of the player, landed at `step`. `seen` is
    how many records the memory held when the Editor read it: whatever came
    after is new to its next run."""

    kind: Literal["understanding"] = "understanding"
    step: int
    seen: int = 0


Record = Annotated[Input | Outcome | Mark | Understanding, Field(discriminator="kind")]
RECORD = TypeAdapter(Record)


class PlayerMemory(BaseModel):
    records: list[Record] = Field(default_factory=list)

    def add(self, record: Record) -> Record:
        self.records.append(record)
        return record

    # ── Views ───────────────────────────────────────────────────────

    def inputs(self) -> list[Input]:
        return [r for r in self.records if isinstance(r, Input)]

    def outcomes(self) -> list[Outcome]:
        return [r for r in self.records if isinstance(r, Outcome)]

    def all_marks(self) -> list[Mark]:
        return [r for r in self.records if isinstance(r, Mark)]

    def marks(self) -> list[Mark]:
        """The marks that stand: not replaced by a later one."""
        marks = self.all_marks()
        replaced = {m.replaces for m in marks if m.replaces}
        return [m for m in marks if m.id not in replaced]

    def understanding(self) -> Understanding | None:
        return next((r for r in reversed(self.records) if isinstance(r, Understanding)), None)

    # ── Writing ─────────────────────────────────────────────────────

    def hear(self, text: str, *, step: int, during: str, entities: set[str]) -> Input:
        line = Input(id=max((s.id for s in self.inputs()), default=0) + 1, step=step,
                     text=" ".join(text.split()), during=during, entities=sorted(entities))
        return self.add(line)

    def land(self, update: EditorUpdate, world: WorldModel, *, at_step: int, seen: int) -> list[str]:
        """Land the Editor's understanding of the player and its new marks. A
        reading must cite an input it rests on and a mark the inputs it came
        from: ids that name no input are dropped, and a reading or mark left
        citing none is not kept. A mark already recorded is not recorded
        again; one that replaces a standing mark retires it. A mark touches
        what it and its inputs name, and what the beat that first answered
        those inputs had in the scene, when the world still holds that beat."""
        notes: list[str] = []
        inputs = {line.id: line for line in self.inputs()}
        readings: list[Reading] = []
        for r in update.player.readings:
            text = " ".join(r.reading.split())
            grounds = sorted({g for g in r.grounds if g in inputs})
            if text and grounds:
                readings.append(Reading(reading=text, grounds=grounds))
            elif text:
                notes.append(f"player reading not kept, it cites no input: {text}")
        if len(readings) > READINGS_KEPT:
            notes.append(f"{len(readings)} readings; the first {READINGS_KEPT} kept")
            del readings[READINGS_KEPT:]
        self.add(Understanding(readings=readings, lately=" ".join(update.player.lately.split()),
                               unknown=" ".join(update.player.unknown.split()), step=at_step, seen=seen))
        notes.append(f"understanding of the player: {len(readings)} reading(s)")

        recorded = {words(m.mark) for m in self.marks()}
        standing = {m.id for m in self.marks()}
        for m in update.marks:
            text = " ".join(m.mark.split())
            cited = sorted({i for i in m.inputs if i in inputs})
            if not text or words(text) in recorded:
                continue
            if not cited:
                notes.append(f"player mark not kept, it cites no input: {text}")
                continue
            entered = min((o for o in self.outcomes() if set(o.inputs) & set(cited)),
                          key=lambda o: o.step, default=None)
            entities = world.mentions(" ".join([text, *(inputs[i].text for i in cited)]))
            beat = next((b for b in world.beats if entered is not None and b.step == entered.step), None)
            if beat is not None:
                entities |= {e for m_ in beat.moments for e in m_.in_scene}
                entities |= {e.id for e in world.entities.values() if e.first_seen == beat.step}
            replaces = m.replaces if m.replaces in standing else 0
            if m.replaces and not replaces:
                notes.append(f"mark {m.replaces} is not a standing mark; nothing replaced")
            mark = self.add(Mark(
                id=max((x.id for x in self.all_marks()), default=0) + 1,
                step=entered.step if entered else at_step,
                mark=text, inputs=cited, entities=sorted(entities), replaces=replaces,
            ))
            recorded.add(words(text))
            standing.discard(replaces)
            standing.add(mark.id)
            notes.append(f"player's mark recorded: {text}" + (f" (replacing mark {replaces})" if replaces else ""))
        return notes

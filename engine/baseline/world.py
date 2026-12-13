"""Typed world model: the baseline's system of record for the reality.

Everything the story has established lives here: entities (characters,
things, places) with what code needs in structure (kind, presence,
location, whether they are gone) and their state in one line of prose;
the canon Genesis wrote (what the player was told, the tone, the truths);
the player's inputs the story has not finished with; the Editor's
notebook; the recent beats; and the Editor's two rolling summaries (the
story so far, and since the last checkpoint). The summaries and
checkpoints themselves are the story's long memory (`history.py`), and
what the player said lives in the player's memory (`player.py`).

Only validated changes mutate it (`validator.py`). The story is where the
protagonist is (`here`): who and what is there is in the scene.
"""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field

from engine.baseline.schemas import Genesis, Notebook

EntityKind = Literal["character", "thing", "location"]

# Beats kept in the world: at least the last few the prompts read, and all
# since the Editor last summarised, up to a cap. The run's event log keeps
# every beat.
KEEP_BEATS = 8
MOST_BEATS = 80


def words(text: str) -> str:
    """Text as lowercase words between single spaces, padded, so a name can
    be found in it as whole words."""
    return " " + re.sub(r"[^a-z0-9]+", " ", text.lower()).strip() + " "


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", re.sub(r"['’]", "", name.strip().lower())).strip("_")
    return slug or "entity"


class Entity(BaseModel):
    """`names` are the names it went by before its `name`, which still find
    it. A `gone` entity left the story for good; its `state` says how, and an
    update that puts it back in the scene brings it back.

    A character carries who it is on the entity, so that it outlives the
    notebook: `personality` (who it is at heart: the one it began with until
    the Editor rewrites it, at step `personality_since`, because of
    `personality_because`) and `lately` (how it has been behaving and why,
    as the Editor last wrote it, at step `lately_at`)."""

    id: str
    name: str
    names: list[str] = Field(default_factory=list)
    kind: EntityKind
    look: str = ""
    state: str = ""
    location: str = ""
    present: bool = False
    gone: bool = False
    first_seen: int = 0
    last_seen: int = 0
    voice: str = ""
    personality: str = ""
    personality_since: int = 0
    personality_because: str = ""
    lately: str = ""
    lately_at: int = 0


class OpenInput(BaseModel):
    """A player input the story has not finished with: the text of one or
    more lines (`inputs`, their ids in the player's memory), planned at
    step `step`. Pending while its beat is written; then owed, if the Writer
    deferred it, until a later beat delivers it or lets it go."""

    step: int
    text: str
    inputs: list[int] = Field(default_factory=list)
    owed: bool = False
    reason: str = ""

    @property
    def id(self) -> int:
        """How the roles name it: the id of its first line (`#n`)."""
        return self.inputs[0] if self.inputs else 0


class MomentRecord(BaseModel):
    action: str
    dialogue: list[str] = Field(default_factory=list)
    in_scene: list[str] = Field(default_factory=list)
    changes: list[str] = Field(default_factory=list)


class BeatRecord(BaseModel):
    """One beat as it was applied: the player's input it answered and how,
    its ruling, its moments, where it ended and the place it ended in."""

    step: int
    intent: str = ""
    input: str = ""
    taken: str = "none"
    taken_why: str = ""
    ruling: str = ""
    waits: bool = False
    moments: list[MomentRecord] = Field(default_factory=list)
    ends_on: str = ""
    here: str = ""


class Canon(BaseModel):
    """What Genesis fixed when the reality began, read by every role: the
    premise it began from, what the player was told, the tone, the truths
    about the world, what the roles should know `about` its places and
    things (by id), and the opening scene."""

    premise: str = ""
    briefing: str = ""
    tone: str = ""
    truths: list[str] = Field(default_factory=list)
    about: dict[str, str] = Field(default_factory=dict)
    opening: str = ""


class WorldModel(BaseModel):
    step: int = 0
    here: str = ""
    protagonist: str = ""
    canon: Canon = Field(default_factory=Canon)
    entities: dict[str, Entity] = Field(default_factory=dict)
    inputs: list[OpenInput] = Field(default_factory=list)
    notebook: Notebook = Field(default_factory=Notebook)
    # The story up to the checkpoint at step `story_so_far_at`, rewritten only
    # at a checkpoint; and since the last checkpoint, rewritten each run.
    story_so_far: str = ""
    story_so_far_at: int = 0
    since_checkpoint: str = ""
    beats: list[BeatRecord] = Field(default_factory=list)
    last_summary: int = 0
    last_editor: int = 0
    editor_runs: int = 0

    # ── Construction ────────────────────────────────────────────────

    @classmethod
    def from_genesis(cls, genesis: Genesis, premise: str) -> "WorldModel":
        """A world from a Genesis the validator accepted (`genesis.check`):
        every place, the protagonist where the player takes over, and the
        people and things where Genesis put them. Only what the opening
        scene holds is in the scene."""
        world = cls(canon=Canon(premise=premise, briefing=_line(genesis.briefing), tone=_line(genesis.tone),
                                truths=[_line(t) for t in genesis.truths if t.strip()],
                                opening=_line(genesis.opening)))
        start = slugify(genesis.opening_place)
        opening = {slugify(h) for h in genesis.in_opening}
        for p in genesis.places:
            pid = world._unique_id(slugify(p.handle))
            world.entities[pid] = Entity(id=pid, name=_line(p.name), kind="location", look=_line(p.look),
                                         present=pid == start)
            if p.about.strip():
                world.canon.about[pid] = _line(p.about)
        world.here = start
        h = genesis.protagonist
        hid = world._unique_id(slugify(h.handle))
        world.entities[hid] = Entity(id=hid, name=_line(h.name), kind="character", look=_line(h.look),
                                     personality=_line(h.personality), voice=_line(h.voice), state=_line(h.state),
                                     present=True, location=start)
        world.protagonist = hid
        for c in genesis.characters:
            cid = world._unique_id(slugify(c.handle))
            inside = cid in opening
            world.entities[cid] = Entity(id=cid, name=_line(c.name), kind="character", look=_line(c.look),
                                         personality=_line(c.personality), voice=_line(c.voice),
                                         state=_line(c.state), present=inside,
                                         location=start if inside else slugify(c.place))
        for t in genesis.things:
            tid = world._unique_id(slugify(t.handle))
            inside = tid in opening
            world.entities[tid] = Entity(id=tid, name=_line(t.name), kind="thing", look=_line(t.look),
                                         state=_line(t.state), present=inside,
                                         location=start if inside else slugify(t.place))
            if t.about.strip():
                world.canon.about[tid] = _line(t.about)
        return world

    def _unique_id(self, base: str) -> str:
        if base not in self.entities:
            return base
        n = 2
        while f"{base}_{n}" in self.entities:
            n += 1
        return f"{base}_{n}"

    # ── Lookup ──────────────────────────────────────────────────────

    def resolve(self, ref: str) -> Entity | None:
        """The entity `ref` names: by its id exactly, or else by a name it has
        or had. A name that a gone entity and one still in the story share is
        the one in the story, the newest first."""
        if not ref:
            return None
        ref = ref.strip()
        if ref in self.entities:
            return self.entities[ref]
        sid, low = slugify(ref), ref.lower()
        named = [e for e in self.entities.values()
                 if e.id == sid or any(n.lower() == low or slugify(n) == sid for n in (e.name, *e.names))]
        live = [e for e in named if not e.gone]
        if live:
            return max(live, key=lambda e: e.first_seen)
        return named[-1] if named else None

    def mentions(self, text: str) -> set[str]:
        """Ids of the entities `text` names, by a name it has or had, or its
        id, as whole words."""
        said = words(text)
        return {e.id for e in self.entities.values() if any(words(n) in said for n in (e.name, e.id, *e.names))}

    def by_kind(self, kind: EntityKind) -> list[Entity]:
        return [e for e in self.entities.values() if e.kind == kind]

    def present_entities(self) -> list[Entity]:
        return [e for e in self.entities.values() if e.present and not e.gone and e.kind != "location"]

    def dormant_things(self) -> list[Entity]:
        return [e for e in self.by_kind("thing") if not e.present and not e.gone]

    def gone(self) -> list[Entity]:
        """Characters and things that left the story, the most recent first."""
        return sorted((e for e in self.entities.values() if e.gone and e.kind != "location"),
                      key=lambda e: -e.last_seen)

    def location(self) -> Entity | None:
        """The place the story is in."""
        return self.entities.get(self.here) or next(iter(self.by_kind("location")), None)

    def owed(self) -> list[OpenInput]:
        return [i for i in self.inputs if i.owed]

    def add_input(self, step: int, text: str, inputs: list[int] = ()) -> OpenInput:
        item = OpenInput(step=step, text=text, inputs=list(inputs))
        self.inputs.append(item)
        return item

    def beats_since(self, step: int) -> list[BeatRecord]:
        return [b for b in self.beats if b.step > step]

    def trim_beats(self) -> None:
        """Keep only the beats the prompts read: those since the Editor last
        summarised (at most MOST_BEATS) and at least the last KEEP_BEATS."""
        keep = max(KEEP_BEATS, sum(1 for b in self.beats if b.step > self.last_summary))
        del self.beats[:-min(keep, MOST_BEATS)]


def _line(text: str) -> str:
    return " ".join((text or "").split())

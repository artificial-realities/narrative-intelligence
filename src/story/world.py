"""Typed world model: the deterministic system of record for the story.

Everything the story has established lives here: entities (characters,
props, locations) with what code needs in structure (kind, presence,
location, whether they are gone) and their state in one line of prose,
the player's inputs the story has not finished with, Editor's notebook, the
recent clips (one record per clip), and Editor's two rolling summaries:
the story so far (everything up to the last checkpoint) and since the
last checkpoint. Its summaries and checkpoints themselves are the
story's long memory, kept outside it (`history.py`); the world counts how
many of them it has seen (`history_count`).

What the player said and put into the story, and Editor's understanding of
them, belong to the person and live outside it, in the player's memory
(`player_memory.py`).

Only validated deltas mutate it (see `validator.py`). The playthrough
(`src/playthrough.py`) saves it as of every clip the player sees and
loads it to resume; in memory it keeps only the recent clips the prompts
read (`trim_clips`), while the folder's clip log keeps them all.
"""

from __future__ import annotations

import re
from typing import Literal

from pydantic import AliasChoices, BaseModel, Field

from src.models.quest import SHORT_LOOK_WORDS, Quest
from src.story.schemas import Notebook
from src.story.scoreboard import Scoreboard

EntityKind = Literal["character", "prop", "location"]


def words(text: str) -> str:
    """Text as lowercase words between single spaces, padded, so a name
    can be found in it as whole words."""
    return " " + re.sub(r"[^a-z0-9]+", " ", text.lower()).strip() + " "


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", re.sub(r"['']", "", name.strip().lower())).strip("_")
    return slug or "entity"


KEEP_CLIPS = 24       # clips kept in memory: at least the last ones the prompts read
MOST_CLIPS = 200      # and at most this many, however long Editor goes without summarising


def short_look(look: str) -> str:
    """The look restated on every clip: its first phrase, at most
    SHORT_LOOK_WORDS words, ending on a whole phrase."""
    text = " ".join(look.split()).rstrip(".")
    for stop in ("; ", ". "):
        cut = text.find(stop)
        if cut > 0:
            text = text[:cut]
    words = text.split()
    if len(words) > SHORT_LOOK_WORDS:
        text = " ".join(words[:SHORT_LOOK_WORDS])
        comma = text.rfind(",")
        joint = text.rfind(" and ")
        if comma > 0:
            text = text[:comma]
        elif joint > len(text) // 2:
            text = text[:joint]
    return text.rstrip(" ,;:")


class Entity(BaseModel):
    """`names` are the names it went by before its `name` (a dog the player
    named, a stranger who gave hers), which still find it.

    `look` is how the entity is drawn, whole, and `look_short` the part
    restated on every clip it is in (since clip `look_since` when an op
    replaced it). A `gone` entity left the story for good; its `state` says
    how, and an update that puts it back in the scene brings it back.

    A character also carries who it is, on the entity so that it outlives
    the notebook: `personality` (who it is at heart: the one it came with,
    from the quest or Writer's introduce, until Editor rewrites it, at clip
    `personality_since` and `personality_because` of what the story
    showed) and `lately` (how it has been behaving and why, as Editor last
    wrote it, at clip `lately_at`). A character Editor drops from the
    notebook keeps both, so one that comes back much later is still who it
    was."""

    id: str
    name: str
    names: list[str] = Field(default_factory=list)
    kind: EntityKind
    look: str = ""
    look_short: str = ""
    look_since: int = 0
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

    def render_look(self) -> str:
        return self.look or self.name

    def line(self) -> str:
        bits = [f"{self.id} ({self.kind}): {self.name}"]
        if self.state:
            bits.append(f"writer: {self.state}")
        if self.location and self.kind != "location":
            bits.append(f"at {self.location}")
        return " · ".join(bits)


class HintState(BaseModel):
    """One of the quest's hints as Editor last judged it: `seen` or
    `missed`, at clip `clip`, and how."""

    hint: str
    status: str
    clip: int = 0
    note: str = ""


class OpenInput(BaseModel):
    """A player input the story has not finished with: the text of one or
    more lines the player typed (`inputs`, their ids in the player's
    memory), planned at `clip`. Pending while the beat that answers it is
    planned; then owed, if Writer deferred it, until a later beat delivers it
    or lets it go. One the story has finished with is no longer kept here:
    the player's memory has what became of it."""

    clip: int
    text: str
    inputs: list[int] = Field(default_factory=list)
    owed: bool = False
    reason: str = ""

    @property
    def id(self) -> int:
        """How the roles name it: the id of its first line (`#n`)."""
        return self.inputs[0] if self.inputs else 0


class ClipRecord(BaseModel):
    """One clip of the story as it was emitted: the `beat_clip`th of the
    `beat_clips` clips of beat `beat`, the player's input on its first clip
    and how the beat took it, the beat's `ruling` (on its first clip) and
    whether the protagonist then `waits` for the player, what the camera saw, the
    world and scoreboard changes applied, and the story clock at its end
    (`time`, story seconds since the quest began). `camera` is its camera
    move, and `frame` the characters in its final image with where each
    stands ("on the left"); None when that is not known (an intro clip,
    an older save, or a clip that did not say), and then everyone on
    screen counts as still in the picture."""

    clip: int
    clip_id: int = 0
    beat: int = 0
    beat_intent: str = ""
    beat_clip: int = 1
    beat_clips: int = 1
    input: str = ""
    taken: str = "none"
    taken_why: str = ""
    ruling: str = ""
    waits: bool = False
    action: str
    changes: list[str] = Field(default_factory=list)
    on_screen: list[str] = Field(default_factory=list)
    end_state: str = ""
    camera: str = ""
    frame: dict[str, str] | None = None
    dialogue: list[str] = Field(default_factory=list)
    location: str = ""
    duration: float = 0.0
    time: int = 0


class WorldModel(BaseModel):
    """`protagonist` is the id of the character the player guides, and `first_frame` the
    ids of what the picture the player takes over on shows (the protagonist, and
    whoever the quest puts beside them). `scoreboard` is how the quest
    stands (`scoreboard.py`), rolled back with the rest. `hints` is where
    each of the quest's hints stands with the player, as Editor last
    judged it."""

    clip: int = 0
    camera_location: str = ""
    protagonist: str = ""
    first_frame: list[str] = Field(default_factory=list)
    scoreboard: Scoreboard = Field(default_factory=Scoreboard)
    hints: list[HintState] = Field(default_factory=list)

    entities: dict[str, Entity] = Field(default_factory=dict)
    inputs: list[OpenInput] = Field(default_factory=list)
    notebook: Notebook = Field(default_factory=Notebook)
    # The story up to the checkpoint at clip `story_so_far_at`, rewritten
    # only at a checkpoint; and since the last checkpoint, rewritten each run.
    story_so_far: str = ""
    story_so_far_at: int = 0
    since_checkpoint: str = ""
    history_count: int = 0
    clips: list[ClipRecord] = Field(default_factory=list)

    beats: int = 0
    last_summary: int = 0
    # The Editor was called Elephant, and before that Then.
    last_editor: int = Field(0, validation_alias=AliasChoices("last_editor", "last_elephant", "last_then"))
    editor_runs: int = Field(0, validation_alias=AliasChoices("editor_runs", "elephant_runs", "then_runs"))
    shot: str = ""
    # Clip ids are never reused, across films included: the renderer
    # keys the frames it continues from by them.
    clip_counter: int = 0
    last_clip_id: int = 0

    # ── Construction ────────────────────────────────────────────────

    @classmethod
    def from_quest(cls, quest: Quest) -> "WorldModel":
        """A fresh world from the quest: every place, the protagonist in the place
        the player takes over in, and the cast and things where the quest
        puts them, built as Writer's introduce builds entities, and ordinary
        entities from here on (a place can be left, a look changed). Only
        what the first picture shows is in the scene."""
        world = cls()
        start = quest.start.place
        for p in quest.places:
            world.entities[p.id] = Entity(id=p.id, name=p.name, kind="location", look=p.look,
                                          look_short=short_look(p.look), present=p.id == start)
        world.camera_location = start
        h = quest.protagonist
        world.entities[h.id] = Entity(id=h.id, name=h.name, kind="character", look=h.look,
                                      look_short=short_look(h.look), personality=h.personality, voice=h.voice,
                                      state=h.state, present=True, location=start)
        world.protagonist = h.id
        world.first_frame = [h.id]
        for c in quest.cast:
            world.entities[c.id] = Entity(id=c.id, name=c.name, kind="character", look=c.look,
                                          look_short=short_look(c.look), personality=c.personality, voice=c.voice,
                                          state=c.state, present=c.in_first_frame,
                                          location=start if c.in_first_frame else c.place)
        for t in quest.things:
            world.entities[t.id] = Entity(id=t.id, name=t.name, kind="prop", look=t.look,
                                          look_short=short_look(t.look), state=t.state, present=t.in_first_frame,
                                          location=start if t.in_first_frame else t.place)
        world.first_frame += [e.id for e in [*quest.cast, *quest.things] if e.in_first_frame]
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
        """The entity `ref` names: by its id exactly, or else by its name. A
        name that a gone entity and one still in the story share is the one
        in the story, the newest first: a gone name introduced again is
        someone new."""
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

    def live(self, ref: str) -> Entity | None:
        """The entity `ref` names, if it is still in the story."""
        ent = self.resolve(ref)
        return ent if ent is not None and not ent.gone else None

    def mentions(self, text: str) -> set[str]:
        """Ids of the entities `text` names, by a name it has or had, or its
        id, as whole words."""
        said = words(text)
        return {e.id for e in self.entities.values() if any(words(n) in said for n in (e.name, e.id, *e.names))}

    def by_kind(self, kind: EntityKind) -> list[Entity]:
        return [e for e in self.entities.values() if e.kind == kind]

    def present_entities(self) -> list[Entity]:
        return [e for e in self.entities.values()
                if e.present and not e.gone and e.kind != "location"]

    def dormant_props(self) -> list[Entity]:
        return [e for e in self.by_kind("prop") if not e.present and not e.gone]

    def gone(self) -> list[Entity]:
        """Characters and props that left the story, the most recent first."""
        return sorted((e for e in self.entities.values() if e.gone and e.kind != "location"),
                      key=lambda e: -e.last_seen)

    def current_location(self) -> Entity | None:
        if self.camera_location:
            loc = self.entities.get(self.camera_location)
            if loc is not None:
                return loc
        return next(iter(self.by_kind("location")), None)

    def owed(self) -> list[OpenInput]:
        return [i for i in self.inputs if i.owed]

    def add_input(self, clip: int, text: str, inputs: list[int] = ()) -> OpenInput:
        item = OpenInput(clip=clip, text=text, inputs=list(inputs))
        self.inputs.append(item)
        return item

    def drop_pending_inputs(self, clip: int) -> int:
        before = len(self.inputs)
        self.inputs = [i for i in self.inputs if i.owed or i.clip != clip]
        return before - len(self.inputs)

    # ── Clocks ──────────────────────────────────────────────────────

    def next_clip_id(self) -> int:
        self.clip_counter += 1
        self.last_clip_id = self.clip_counter
        return self.clip_counter

    def clips_since(self, clip: int) -> list[ClipRecord]:
        return [c for c in self.clips if c.clip > clip]

    def trim_clips(self) -> None:
        """Keep in memory only the clips the prompts read: those since Editor
        last summarised (at most MOST_CLIPS) and at least the last
        KEEP_CLIPS. The story's whole history is the folder's clip log."""
        keep = max(KEEP_CLIPS, sum(1 for c in self.clips if c.clip > self.last_summary))
        del self.clips[:-min(keep, MOST_CLIPS)]

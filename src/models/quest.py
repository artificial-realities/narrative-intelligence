"""A quest: everything specific to one story, written ahead of time by its
author.

A quest lives in its own folder, `quests/<id>/`, whose name is its id: one
quest file (`quest.yaml`), the images it names, and its rendered intro
(`intro/`, made on the GPU by `main.py intro`; see `src/intro.py`).
The quest file fixes what decides the win or the loss: the goal, the
objectives and where they are, the world's truths and rules, the deadline
and the ways to lose, and how deeds are scored. It also gives the protagonist,
the cast, the places and the things that matter, each with its look, and
the picture the player takes over on. Everything else (side characters,
conversations, events, jokes) is invented live.

The author describes the world's truths, not the solutions: what is true
about what stands in the way, so that any plan that uses those truths can
work, planned or not. Code reads only the structure (ids, places, the
clock, the scoring tiers and the kind of each objective); the prose is for
the two roles, and the looks are for the video model.

An unknown key is an error, every id is unique across the whole quest, and
everything that names an id must name one the quest has, so a typo is
caught when the quest is loaded rather than in a film.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml
from PIL import Image
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, ValidationError, model_validator

QUEST_FILE = "quest.yaml"
QUEST_ID = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
ENTITY_ID = re.compile(r"^[a-z0-9][a-z0-9_]*$")
# A look's first phrase (before its first semicolon) is restated on every
# clip, cut to this many words: past it, what tells two people apart is lost.
SHORT_LOOK_WORDS = 14
TIME = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)$")
DAY_S = 86400


class QuestError(ValueError):
    """The quest cannot be loaded; the message says why."""


class _Part(BaseModel):
    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="before")
    @classmethod
    def _plain(cls, data):
        """Text as one line with single spaces: a folded YAML paragraph
        reads the same as a line written on one."""
        if isinstance(data, dict):
            return {k: (" ".join(v.split()) if isinstance(v, str)
                        else [" ".join(x.split()) if isinstance(x, str) else x for x in v] if isinstance(v, list)
                        else v) for k, v in data.items()}
        return data


class Place(_Part):
    """A place the quest happens in. `look` is how the video model draws it;
    `about` is what the writers know about it (who lives there, how far it
    is from the others), never drawn."""

    id: str
    name: str
    look: str
    about: str = ""


class Person(_Part):
    """Someone in the cast, given the way Writer introduces any character:
    `personality` is who it is at heart and what it wants most, `voice` how
    it sounds, `state` where it is and what it is doing when the quest
    begins, at `place`. `in_first_frame` puts it in the picture the player
    takes over on, beside the protagonist."""

    id: str
    name: str
    look: str
    personality: str = ""
    voice: str = ""
    state: str = ""
    place: str = ""
    in_first_frame: bool = False


class Protagonist(_Part):
    """The protagonist the player guides. A `quirk` colours how the protagonist
    does things (slow, clumsy, a hopeless liar) but never stops them doing
    what the player says."""

    id: str
    name: str
    look: str
    personality: str = ""
    voice: str = ""
    state: str = ""
    quirk: str = ""


class Thing(_Part):
    """A thing that matters to the quest (a magic sword, a locked door), at
    `place`; `about` is what the writers know about it."""

    id: str
    name: str
    look: str
    state: str = ""
    place: str = ""
    about: str = ""
    in_first_frame: bool = False


class Fact(_Part):
    """A truth about what stands in the way, or a rule of the world."""

    id: str
    text: str


class Objective(_Part):
    """A step towards the win. A `required` one is a requirement: no win
    without it, backed by the world rule `rule` names. The others are the
    path the author had in mind: any method that achieves the same thing
    counts, and the win does not wait for them. A `hidden` one is never told
    to the player; the story drops hints a careful player can find. `where`
    is where it is and what it takes, for the writers."""

    id: str
    text: str
    required: bool = False
    hidden: bool = False
    rule: str = ""
    where: str = ""


class Hint(_Part):
    """Something in the world that points a careful player at an objective
    or a truth (`points_to`, their ids): a villager mentions the sword, a
    scorched shield lies in the road."""

    id: str
    text: str
    points_to: list[str] = Field(default_factory=list)
    where: str = ""


class Loss(_Part):
    """A way to lose, which the Writer claims when it happens on screen. The
    deadline is the clock's own."""

    id: str
    text: str


class Tier(_Part):
    """What a deed of this size is worth, and examples of one."""

    points: int
    examples: list[str] = Field(default_factory=list)


class Tiers(_Part):
    small: Tier
    large: Tier
    huge: Tier

    def points(self, size: str) -> int:
        return getattr(self, size).points


class Scoring(_Part):
    """The quest's own score (`name`, knightliness for a knight). The Writer
    judges each deed against `about` and the examples and picks its size;
    code turns the size into these points. Winning (`win`) is worth the
    most; good deeds are positive, bad ones negative."""

    name: str
    about: str = ""
    win: int
    good: Tiers
    bad: Tiers


class Moment(_Part):
    """A moment on the story clock: a day of the quest and a time, "HH:MM"."""

    day: int = 1
    time: str = "08:00"

    def seconds(self) -> int:
        hours, minutes = self.time.split(":")
        return (self.day - 1) * DAY_S + int(hours) * 3600 + int(minutes) * 60


class Clock(_Part):
    """When the quest begins, and when time runs out (none: no deadline) and
    what happens then, which ends the quest by itself."""

    start: Moment = Field(default_factory=Moment)
    deadline: Moment | None = None
    when_time_runs_out: str = ""

    def limit(self) -> int | None:
        """The story seconds from the start to the deadline."""
        return self.deadline.seconds() - self.start.seconds() if self.deadline is not None else None

    def at(self, seconds: int) -> tuple[int, int, int]:
        """(day, hour, minute) `seconds` of story after the start."""
        now = self.start.seconds() + max(0, int(seconds))
        day, rest = divmod(now, DAY_S)
        return day + 1, rest // 3600, rest % 3600 // 60

    def label(self, seconds: int) -> str:
        day, hour, minute = self.at(seconds)
        return f"Day {day} · {hour:02d}:{minute:02d}"

    def left(self, seconds: int) -> int | None:
        """Story seconds left before the deadline (0 once it has passed)."""
        limit = self.limit()
        return max(0, limit - int(seconds)) if limit is not None else None


def span(seconds: int) -> str:
    """A length of story time, as the roles and the page read it."""
    seconds = max(0, int(seconds))
    hours, rest = divmod(seconds, 3600)
    minutes = rest // 60
    if hours and minutes:
        return f"{hours} h {minutes} min"
    if hours:
        return f"{hours} h"
    return f"{minutes} min" if minutes else "under a minute"


class Start(_Part):
    """The picture the player takes over on: where the intro ends. `scene`
    is what it shows; `reference_image` is that picture for the renderer
    (16:9), which a video playthrough starts from when the quest has no
    rendered intro to continue from."""

    place: str
    scene: str
    reference_image: str = ""


class IntroLine(_Part):
    """A line spoken in the intro: `speaker` is the id of the protagonist or
    someone in the cast, or who speaks in a few words ("a fleeing farmer")."""

    speaker: str
    line: str
    delivery: str = ""


class IntroClip(_Part):
    """One clip of the intro, written as Writer writes a clip and compiled
    by the same compiler: where it happens (`place`), who and what is in
    the picture (`on_screen`, ids), the shot it cuts to (`cut_to`, never
    on the first), what the camera sees, the image it ends on, the camera
    move, the sound and the lines."""

    place: str
    on_screen: list[str] = Field(default_factory=list)
    cut_to: str = ""
    action: str
    end_state: str
    camera_motion: str = "static"
    ambient_sound: str = ""
    dialogue: list[IntroLine] = Field(default_factory=list)


class Intro(_Part):
    """The intro: scripted clips that show the world, the goal and the
    stakes before the player takes over, made with the engine itself,
    rendered once on the GPU and kept (`src/intro.py`). Every playthrough
    continues live from its last frames, so its last clip ends on
    `start.scene`. `opening` is what its first picture shows and `framing`
    the shot it opens on; `opening_image` is that picture (16:9), or empty
    to render the first clip from its words alone."""

    opening: str
    framing: str = "wide shot"
    opening_image: str = ""
    clips: list[IntroClip] = Field(min_length=1)


class Quest(_Part):
    """One quest, as its author wrote it. `briefing` is what the intro tells
    the player (the world, the goal, the stakes); `premise` is the one line
    on its catalog card; `tone` is how the story is told, for the writers
    only. `world_waits: false` means the world moves on its own while the
    protagonist waits, as `world_moves` describes. `still` is the catalog card's
    picture (default: the reference image)."""

    title: str
    premise: str
    briefing: str
    tone: str = ""
    goal: str
    protagonist: Protagonist
    start: Start
    clock: Clock = Field(default_factory=Clock)
    places: list[Place]
    cast: list[Person] = Field(default_factory=list)
    things: list[Thing] = Field(default_factory=list)
    truths: list[Fact] = Field(default_factory=list)
    rules: list[Fact] = Field(default_factory=list)
    objectives: list[Objective] = Field(default_factory=list)
    hints: list[Hint] = Field(default_factory=list)
    ways_to_lose: list[Loss] = Field(default_factory=list)
    scoring: Scoring
    world_waits: bool = True
    world_moves: str = ""
    intro: Intro | None = None
    still: str = ""

    _id: str = PrivateAttr(default="")
    _folder: Path | None = PrivateAttr(default=None)

    @property
    def id(self) -> str:
        return self._id

    @property
    def folder(self) -> Path | None:
        return self._folder

    def long_looks(self) -> list[str]:
        """The looks whose first phrase runs past what every clip restates.
        A warning, not a refusal: a playthrough's own copy of an older quest
        must still load."""
        out = []
        for item in (self.protagonist, *self.places, *self.cast, *self.things):
            words = len(re.split(r"; |\. ", " ".join(item.look.split()), maxsplit=1)[0].split())
            if words > SHORT_LOOK_WORDS:
                out.append(f"{item.id}: its look's first phrase is {words} words, and every clip restates only the "
                           f"first {SHORT_LOOK_WORDS}; end it with a semicolon by then")
        return out

    @model_validator(mode="after")
    def _consistent(self) -> "Quest":
        problems: list[str] = []
        seen: dict[str, str] = {}

        def own(kind: str, ident: str, pattern: re.Pattern = ENTITY_ID) -> None:
            if not pattern.match(ident):
                problems.append(f"{kind} id {ident!r}: lowercase letters, digits and _ only")
            elif ident in seen:
                problems.append(f"{kind} id {ident!r} is also a {seen[ident]} id; every id in a quest is unique")
            else:
                seen[ident] = kind

        own("protagonist", self.protagonist.id)
        for kind, items in (("place", self.places), ("cast", self.cast), ("thing", self.things),
                            ("truth", self.truths), ("rule", self.rules), ("objective", self.objectives),
                            ("hint", self.hints), ("way to lose", self.ways_to_lose)):
            for item in items:
                own(kind, item.id)
        places = {p.id for p in self.places}
        if not places:
            problems.append("a quest needs at least one place")
        if self.start.place not in places:
            problems.append(f"start.place {self.start.place!r} is not one of the places")
        for item in [*self.cast, *self.things]:
            if item.place and item.place not in places:
                problems.append(f"{item.id}: place {item.place!r} is not one of the places")
        rules = {r.id for r in self.rules}
        for o in self.objectives:
            if o.required and not o.rule:
                problems.append(f"objective {o.id!r} is required: name the world `rule` that makes it unavoidable")
            if o.rule and o.rule not in rules:
                problems.append(f"objective {o.id!r}: rule {o.rule!r} is not one of the rules")
        pointable = {o.id for o in self.objectives} | {t.id for t in self.truths}
        for h in self.hints:
            for ref in h.points_to:
                if ref not in pointable:
                    problems.append(f"hint {h.id!r} points to {ref!r}, which is no objective or truth")
        for which, moment in (("start", self.clock.start), ("deadline", self.clock.deadline)):
            if moment is not None and (not TIME.match(moment.time) or moment.day < 1):
                problems.append(f"clock.{which}: day 1 or later, time as HH:MM")
        if not problems and self.clock.deadline is not None and (self.clock.limit() or 0) <= 0:
            problems.append("clock.deadline must come after clock.start")
        opening_image = self.intro.opening_image if self.intro is not None else ""
        for which, name in (("start.reference_image", self.start.reference_image), ("still", self.still),
                            ("intro.opening_image", opening_image)):
            if name and (Path(name).is_absolute() or ".." in Path(name).parts):
                problems.append(f"{which}: a path inside the quest's folder")
        if self.intro is not None:
            shown = {self.protagonist.id} | {c.id for c in self.cast} | {t.id for t in self.things}
            for n, clip in enumerate(self.intro.clips, start=1):
                if clip.place not in places:
                    problems.append(f"intro clip {n}: place {clip.place!r} is not one of the places")
                for ref in clip.on_screen:
                    if ref not in shown:
                        problems.append(f"intro clip {n}: on_screen {ref!r} is not the protagonist, the cast or a thing")
                if n == 1 and clip.cut_to:
                    problems.append("intro clip 1 opens on the intro's first picture, so it cannot cut")
        s = self.scoring
        for size in ("small", "large", "huge"):
            if s.good.points(size) <= 0:
                problems.append(f"scoring.good.{size}: a good deed is worth positive points")
            if s.bad.points(size) >= 0:
                problems.append(f"scoring.bad.{size}: a bad deed costs points, so they are negative")
        if s.win <= s.good.huge.points:
            problems.append("scoring.win: winning is worth the most, more than a huge good deed")
        if problems:
            raise ValueError("; ".join(problems))
        return self

    # ── Loading ─────────────────────────────────────────────────────

    @classmethod
    def load(cls, folder: Path | str, *, quest_id: str | None = None) -> "Quest":
        """The quest in `folder` (its quest file and images). Its id is the
        folder's name unless `quest_id` says otherwise (a copy kept with a
        playthrough). Raises `QuestError` with what is wrong."""
        folder = Path(folder)
        path = folder / QUEST_FILE
        ident = quest_id or folder.name
        if not QUEST_ID.match(ident):
            raise QuestError(f"{folder}: a quest's folder name is its id: lowercase letters, digits, _ and - only")
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except OSError as exc:
            raise QuestError(f"{path} cannot be read: {exc}") from None
        except yaml.YAMLError as exc:
            raise QuestError(f"{path} is not valid YAML: {exc}") from None
        if not isinstance(data, dict):
            raise QuestError(f"{path} does not hold a quest")
        try:
            quest = cls.model_validate(data)
        except ValidationError as exc:
            raise QuestError(f"{path}: {_errors(exc)}") from None
        quest._id, quest._folder = ident, folder
        for name in (quest.start.reference_image, quest.still,
                     quest.intro.opening_image if quest.intro is not None else ""):
            if name:
                _check_image(quest.image(name))
        return quest

    def image(self, name: str) -> Path:
        """An image the quest names, in its folder."""
        return (self._folder or Path(".")) / name

    def reference_image(self) -> Path | None:
        """The picture a video playthrough's first clip is rendered from."""
        return self.image(self.start.reference_image) if self.start.reference_image else None

    def still_image(self) -> Path | None:
        """The catalog card's picture: `still`, or else the reference image,
        or else the picture the rendered intro ends on."""
        name = self.still or self.start.reference_image
        if name:
            return self.image(name)
        takeover = self.image("intro/takeover.png")
        return takeover if takeover.exists() else None

    # ── Lookup ──────────────────────────────────────────────────────

    def objective(self, ident: str) -> Objective | None:
        return next((o for o in self.objectives if o.id == ident), None)

    def required(self) -> list[Objective]:
        return [o for o in self.objectives if o.required]

    def loss(self, ident: str) -> Loss | None:
        return next((w for w in self.ways_to_lose if w.id == ident), None)

    def hint(self, ident: str) -> Hint | None:
        return next((h for h in self.hints if h.id == ident), None)


def catalog(root: Path | str) -> tuple[dict[str, Quest], list[str]]:
    """Every quest under `root` (a folder of quest folders), by id, in the
    order of their titles; and what is wrong with any that does not load."""
    root = Path(root)
    found: dict[str, Quest] = {}
    problems: list[str] = []
    if not root.is_dir():
        return found, [f"no quests folder at {root}"]
    for folder in sorted(p for p in root.iterdir() if (p / QUEST_FILE).is_file()):
        try:
            quest = Quest.load(folder)
        except QuestError as exc:
            problems.append(str(exc))
            continue
        found[quest.id] = quest
    return dict(sorted(found.items(), key=lambda kv: kv[1].title.lower())), problems


def _errors(exc: ValidationError) -> str:
    """A validation error in a sentence or two an author can act on."""
    out = []
    for err in exc.errors()[:6]:
        where = ".".join(str(p) for p in err["loc"])
        msg = err["msg"].removeprefix("Value error, ")
        out.append(f"{where}: {msg}" if where else msg)
    more = exc.error_count() - len(out)
    return "; ".join(out) + (f" (and {more} more)" if more > 0 else "")


def _check_image(path: Path) -> None:
    """The image exists and decodes. How it fits the render frame is checked
    against the server's size when a video film starts."""
    if not path.is_file():
        raise QuestError(f"image {path} does not exist")
    try:
        with Image.open(path) as img:
            img.verify()
    except Exception as exc:
        raise QuestError(f"image {path} does not decode as an image ({exc})") from exc

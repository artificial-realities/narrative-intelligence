"""One playthrough of a quest on disk: everything needed to go on playing it.

A playthrough begins from a quest and lasts until it ends in a win or a
loss, or the player starts the quest over. It lives in one folder inside
the player's saves (`src/saves.py`), and holds what the story needs to
continue, never the rendered video:

    story.json            format, id, kind (video, or text for testing),
                          the quest's id, which playthrough of it this is
    quest/                the quest it began from, merged with its reality
                          into one whole quest file, and the images it
                          names, copied once, with its rendered
                          intro's last frames (`intro/last_frames.mp4`),
                          which a video playthrough's first clip continues
    player.jsonl          the player's memory (`src/story/player_memory.py`)
    clips.jsonl           every clip the player saw, one per line
    history.jsonl         Editor's summaries and checkpoints, one per line
                          (`src/story/history.py`)
    state/<clip>/         the saved state, the newest only
        world.json        the world as of that clip, the scoreboard with it
        last_frames.mp4   the frames the renderer continues the picture
                          from (a video playthrough)

It is saved as of the last clip the player saw. When a clip goes on air
the history records its world has seen are appended, its state is
written under `state/<clip>.tmp/`, synced and renamed into place (the
commit), the state before it is let go and the clip is appended to the
clip log; what the producer prepared beyond it is never saved. When the
clip that commits is the last of the quest's epilogue, the playthrough is
finished and its score goes into the quest's score history. Opening
takes the newest complete state and makes the clip log and the history
agree with it, so a crash anywhere costs at most the clips not yet seen.
"""

from __future__ import annotations

import json
import logging
import shutil
import uuid
from datetime import datetime
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from src import intro
from src.models.quest import QUEST_FILE, Quest
from src.story.history import History
from src.story.player_memory import PlayerMemory
from src.story.scoreboard import Deed, Scoreboard
from src.story.world import ClipRecord, WorldModel
from src.util.durable import append_line, read_jsonl, replace, sync_dir, write_synced

logger = logging.getLogger(__name__)

FORMAT = 5
Kind = Literal["video", "text"]


class SavesError(RuntimeError):
    """The saves or a playthrough cannot be opened or replaced; the message
    says why."""


class Manifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    format: int = FORMAT
    id: str
    kind: Kind
    quest: str
    number: int = 1


class Contents(BaseModel):
    """What a playthrough folder holds, read without opening it: the last
    clip the player saw (0: none yet), and whether it has finished."""

    id: str
    kind: Kind
    quest: str
    number: int
    clip: int
    finished: bool = False


class ScoreRecord(BaseModel):
    """A finished playthrough in the quest's score history: its outcome and
    why, its score (every deed's points, and the win's), each deed, the
    story time it took and the clips it ran, and when it ended."""

    playthrough: str
    number: int
    outcome: Literal["won", "lost"]
    why: str = ""
    score: int
    win: int = 0
    deeds: list[Deed] = Field(default_factory=list)
    story_seconds: int = 0
    clips: int = 0
    ended_at: str = ""


class Playthrough:
    """An open playthrough: its quest, the player's memory, and the story as
    of the last clip the player saw: its world as it was loaded (a film's
    engine owns the live one), that clip (`last`) and, for video, the
    frames the picture continues from (`last_frames`). `scores` is the
    quest's score history file, where it goes when it finishes."""

    def __init__(self, root: Path, manifest: Manifest, quest: Quest, memory: PlayerMemory, scores: Path) -> None:
        self.root = root
        self.manifest = manifest
        self.quest = quest
        self.memory = memory
        self.scores = scores
        self.world = WorldModel()
        self.history = History(root / "history.jsonl")
        self.last: ClipRecord | None = None
        self.last_frames: Path | None = None

    @property
    def id(self) -> str:
        return self.manifest.id

    @property
    def finished(self) -> bool:
        return self.world.scoreboard.finished

    @classmethod
    def begin(cls, root: Path, *, kind: Kind, quest: Quest, number: int, scores: Path) -> "Playthrough":
        """A new playthrough of `quest` in `root` (which must not hold one),
        the `number`th of it. The quest folder is copied in (its quest file
        and the images it names), so the playthrough keeps playing the
        quest it began as. It is built under `<root>.creating` and renamed
        into place, so a crash leaves either nothing or a whole one."""
        if root.exists() and any(root.iterdir()):
            raise SavesError(f"{root} is not empty and holds no playthrough; move it aside")
        source = quest.folder
        if source is None:
            raise SavesError("the quest has no folder to begin from")
        building = root.with_name(root.name + ".creating")
        shutil.rmtree(building, ignore_errors=True)
        copy = building / "quest"
        copy.mkdir(parents=True)
        # The quest as it began, merged with its reality: one whole file, so
        # an edit to either later does not change a playthrough under way.
        write_synced(copy / QUEST_FILE, yaml.safe_dump(quest.data(), sort_keys=False, allow_unicode=True,
                                                       width=1000).encode("utf-8"))
        for name in {quest.start.reference_image, quest.still} - {""}:
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            write_synced(copy / name, quest.image(name).read_bytes())
        intro_frames = intro.frames(quest)
        if intro_frames is not None:
            (copy / intro.FOLDER).mkdir()
            write_synced(copy / intro.FOLDER / intro.LAST_FRAMES, intro_frames.read_bytes())
        manifest = Manifest(id=uuid.uuid4().hex, kind=kind, quest=quest.id, number=number)
        write_synced(building / "story.json", manifest.model_dump_json(indent=2).encode("utf-8"))
        if root.exists():
            root.rmdir()
        building.rename(root)
        sync_dir(root.parent)
        logger.info("Playthrough %d of %s begins in %s", number, quest.id, root)
        return cls.open(root, kind=kind, scores=scores)

    @classmethod
    def open(cls, root: Path, *, kind: Kind, scores: Path) -> "Playthrough":
        """The playthrough in `root`. `kind` must be the one it began as, so
        a test playthrough and the player's never mix."""
        manifest = _manifest(root)
        if manifest.kind != kind:
            raise SavesError(f"{root} is a {manifest.kind} playthrough; it cannot be played as {kind}")
        quest = Quest.load(root / "quest", quest_id=manifest.quest)
        playthrough = cls(root, manifest, quest, PlayerMemory.load(root / "player.jsonl"), scores)
        playthrough.reload()
        return playthrough

    def reload(self) -> None:
        """Read the playthrough as of the last clip the player saw, from
        disk, for the next film: nothing a film prepared beyond the screen
        carries over. A finished one missing from the score history (a
        crash right after its last commit) is recorded now."""
        newest = _newest(self.root / "state", clean=True)
        if newest is None:
            self.world, self.last_frames = WorldModel.from_quest(self.quest), None
        else:
            state, self.world = newest
            self.last_frames = state / "last_frames.mp4" if (state / "last_frames.mp4").exists() else None
        _reconcile(self.root / "clips.jsonl", self.world)
        self.history = History.load(self.root / "history.jsonl", seen=self.world.history_count)
        self.world.history_count = len(self.history.records)
        self.last = self.world.clips[-1] if self.world.clips else None
        if self.finished:
            self._record_score(self.world.scoreboard, clips=self.last.clip if self.last else 0)

    def intro_frames(self) -> Path | None:
        """The rendered intro's last frames, which a video playthrough's first
        clip continues from (None: the quest had no rendered intro when the
        playthrough began)."""
        path = self.quest.folder / intro.FOLDER / intro.LAST_FRAMES if self.quest.folder is not None else None
        return path if path is not None and path.exists() and self.manifest.kind == "video" else None

    def start_image(self) -> Path | None:
        """The quest's first picture, as it was copied into the playthrough."""
        path = self.quest.reference_image()
        return path if path is not None and path.exists() else None

    def commit(self, clip_no: int, world_json: str, clip_json: str, last_frames: Path | None, *,
               history_upto: int, finished: bool = False) -> None:
        """Save the playthrough as of clip `clip_no`, the newest the player
        has seen: the history records its world has seen (`history_upto`),
        the world then and, for video, the frames that continue it
        (`last_frames`, a file this takes over). A clip whose frames could
        not be cut keeps the last ones the picture can continue from. When
        it `finished` the playthrough, its score is recorded."""
        self.history.save(history_upto)
        states = self.root / "state"
        tmp, final = states / f"{clip_no:06d}.tmp", states / f"{clip_no:06d}"
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        write_synced(tmp / "world.json", world_json.encode("utf-8"))
        frames = last_frames if last_frames is not None else self.last_frames
        if frames is not None and self.manifest.kind == "video":
            write_synced(tmp / "last_frames.mp4", frames.read_bytes())
        sync_dir(tmp)
        shutil.rmtree(final, ignore_errors=True)
        tmp.rename(final)                       # the commit
        sync_dir(states)
        for d in states.iterdir():
            if d.is_dir() and d.name.isdigit() and d != final:
                shutil.rmtree(d, ignore_errors=True)
        append_line(self.root / "clips.jsonl", clip_json)
        self.last = ClipRecord.model_validate_json(clip_json)
        self.last_frames = final / "last_frames.mp4" if (final / "last_frames.mp4").exists() else None
        if finished:
            board = Scoreboard.model_validate(json.loads(world_json)["scoreboard"])
            self._record_score(board, clips=clip_no)

    def score(self) -> ScoreRecord | None:
        """This playthrough's record in the score history, once it finished."""
        return next((r for r in read_scores(self.scores) if r.playthrough == self.id), None)

    def _record_score(self, board: Scoreboard, *, clips: int) -> None:
        """Append the finished playthrough to the quest's score history,
        once."""
        if board.outcome == "ongoing" or self.score() is not None:
            return
        win = self.quest.scoring.win if board.outcome == "won" else 0
        record = ScoreRecord(playthrough=self.id, number=self.manifest.number, outcome=board.outcome,
                             why=board.outcome_why, score=board.score(self.quest), win=win, deeds=board.deeds,
                             story_seconds=board.outcome_at, clips=clips,
                             ended_at=datetime.now().isoformat(timespec="seconds"))
        append_line(self.scores, record.model_dump_json())
        logger.info("Playthrough %d of %s %s with %d points", record.number, self.quest.id, record.outcome,
                    record.score)


def read_scores(path: Path) -> list[ScoreRecord]:
    """A quest's score history, oldest first, skipping a line a crash cut off."""
    out = []
    for raw in read_jsonl(path):
        try:
            out.append(ScoreRecord.model_validate(raw))
        except ValidationError:
            logger.warning("A record in %s is not a score; skipped", path)
    return out


def describe(root: Path) -> Contents | None:
    """What the folder holds, read without opening it (nothing changed);
    None when it holds no playthrough."""
    if not (root / "story.json").exists():
        return None
    manifest = _manifest(root)
    newest = _newest(root / "state", clean=False)
    world = newest[1] if newest is not None else None
    clip = world.clips[-1].clip if world is not None and world.clips else 0
    return Contents(id=manifest.id, kind=manifest.kind, quest=manifest.quest, number=manifest.number, clip=clip,
                    finished=world.scoreboard.finished if world is not None else False)


# ── On disk ─────────────────────────────────────────────────────────

def _manifest(root: Path) -> Manifest:
    """The folder's manifest; its format is read first, so a folder another
    version wrote says so instead of failing on its fields."""
    try:
        raw = json.loads((root / "story.json").read_bytes())
        found = raw.get("format") if isinstance(raw, dict) else None
    except ValueError:
        found = None
    if isinstance(found, int) and found != FORMAT:
        newer = found > FORMAT
        raise SavesError(f"{root} was written by {'a newer' if newer else 'an older'} version "
                         f"(format {found})" + ("; update to open it" if newer else "; start the quest over"))
    try:
        return Manifest.model_validate_json((root / "story.json").read_bytes())
    except ValidationError as exc:
        raise SavesError(f"{root / 'story.json'} is not readable: {exc}") from None


def _newest(states: Path, *, clean: bool) -> tuple[Path, WorldModel] | None:
    """The newest complete saved state and its world. With `clean`, what a
    crash left behind goes: unfinished commits (`*.tmp`) are removed, and
    a newer state that does not load is set aside as `*.broken`."""
    if not states.exists():
        return None
    if clean:
        for d in states.glob("*.tmp"):
            shutil.rmtree(d, ignore_errors=True)
    for d in sorted((d for d in states.iterdir() if d.is_dir() and d.name.isdigit()),
                    key=lambda d: int(d.name), reverse=True):
        try:
            return d, WorldModel.model_validate_json((d / "world.json").read_bytes())
        except (OSError, ValidationError) as exc:
            logger.warning("Saved state %s does not load (%s); using an older one", d, str(exc)[:200])
            if clean:
                d.rename(d.with_name(d.name + ".broken"))
    return None


def _reconcile(path: Path, world: WorldModel) -> None:
    """Make the clip log agree with the world it resumes from: drop lines
    that do not parse or lie beyond the world's last clip (an older state
    was used), and add the clips the world has that the log lacks (a
    commit cut short after its rename)."""
    head = world.clips[-1].clip if world.clips else 0
    on_disk = [line for line in path.read_bytes().splitlines() if line.strip()] if path.exists() else []
    kept: list[ClipRecord] = []
    for raw in read_jsonl(path):
        try:
            record = ClipRecord.model_validate(raw)
        except ValidationError:
            continue
        if record.clip <= head:
            kept.append(record)
    if len(kept) != len(on_disk):
        logger.warning("The clip log in %s disagreed with the saved state; repaired", path.parent)
        replace(path, "".join(c.model_dump_json() + "\n" for c in kept).encode("utf-8"))
    last = kept[-1].clip if kept else 0
    for record in world.clips:
        if record.clip > last:
            append_line(path, record.model_dump_json())

"""The player's saves: every quest they have played, on disk.

One portable folder (`saves/` by default, git-ignored; a test folder under
`logs/` for text) that a copy backs up or moves to another computer:

    saves.json              format, id, kind (video, or text for testing)
    .lock                   held while a session has the saves open
    <reality>/<quest>/      one folder per quest played, by its reality and
                            quest ids
        scores.jsonl        the score history: each finished playthrough's
                            outcome, score, deeds and story time
        intro_seen          there once the player has watched the quest's
                            intro to its end: from then on it can be skipped
        playthrough/        the current playthrough (`src/playthrough.py`)

Each quest has at most one playthrough at a time, which is saved after
every clip and can be stopped and continued. Starting the quest over
(Restart, or Play again after the end card) replaces it with a new one,
numbered one more. Nothing carries over between playthroughs except the
score history: a finished playthrough's record stays there for good, and
the best score in it is the one the catalog shows. A playthrough
abandoned by starting over before it ended leaves no record.

On a rented GPU the film runs on the box: `server/vast_run.sh` copies the
saves there and brings them home (`adopt`), and a copy coming back
replaces the player's only if it is the same saves and behind in no quest.
"""

from __future__ import annotations

import logging
import os
import shutil
import socket
import uuid
from pathlib import Path

from pydantic import BaseModel, ConfigDict, ValidationError

from src.models.quest import QUEST_ID, Quest, valid_id
from src.playthrough import Contents, Kind, Playthrough, SavesError, ScoreRecord, describe, read_scores
from src.util.durable import sync_dir, write_synced

logger = logging.getLogger(__name__)

# 2: quests in realities (<reality>/<quest>/).
FORMAT = 2
MANIFEST = "saves.json"
PLAYTHROUGH = "playthrough"
SCORES = "scores.jsonl"
INTRO_SEEN = "intro_seen"


class SavesManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    format: int = FORMAT
    id: str
    kind: Kind


class QuestStanding(BaseModel):
    """One quest in the saves, read without opening anything: its finished
    playthroughs, and the current one (None: no playthrough yet)."""

    scores: int
    best: int | None = None
    current: Contents | None = None


class Saves:
    """The player's saves, open for one session (`open` takes the lock)."""

    def __init__(self, root: Path, manifest: SavesManifest) -> None:
        self.root = root
        self.manifest = manifest

    @property
    def kind(self) -> Kind:
        return self.manifest.kind

    @classmethod
    def open(cls, root: Path | str, *, kind: Kind) -> "Saves":
        """The saves in `root`, made when there are none yet. `kind` must be
        the one they began as, so test saves and the player's never mix.
        One session holds them at a time."""
        root = Path(root)
        _finish_adoption(root)
        if not (root / MANIFEST).exists():
            if root.exists() and any(p.name != ".lock" for p in root.iterdir()):
                raise SavesError(f"{root} is not empty and holds no saves (no {MANIFEST}); "
                                 "choose another --saves or move it aside")
            root.mkdir(parents=True, exist_ok=True)
            write_synced(root / MANIFEST, SavesManifest(id=uuid.uuid4().hex, kind=kind)
                         .model_dump_json(indent=2).encode("utf-8"))
            sync_dir(root)
        manifest = _manifest(root)
        if manifest.kind != kind:
            raise SavesError(f"{root} holds {manifest.kind} saves; they cannot be played as {kind}")
        _lock(root)
        return cls(root, manifest)

    def close(self) -> None:
        _unlock(self.root)

    # ── One quest ───────────────────────────────────────────────────

    def _quest_root(self, quest_id: str) -> Path:
        # Quest ids (`<reality>/<quest>`) come from the catalog, never from a
        # request as such; a name that is no quest id never becomes a path.
        if not valid_id(quest_id) or "/" not in quest_id:
            raise SavesError(f"{quest_id!r} is not a quest id (<reality>/<quest>)")
        reality, quest = quest_id.split("/")
        return self.root / reality / quest

    def scores(self, quest_id: str) -> list[ScoreRecord]:
        """The quest's score history, oldest first."""
        return read_scores(self._quest_root(quest_id) / SCORES)

    def standing(self, quest_id: str) -> QuestStanding:
        scores = self.scores(quest_id)
        try:
            current = describe(self._quest_root(quest_id) / PLAYTHROUGH)
        except SavesError as exc:
            logger.warning("The playthrough of %s cannot be read: %s", quest_id, exc)
            current = None
        return QuestStanding(scores=len(scores), best=max((r.score for r in scores), default=None), current=current)

    def intro_seen(self, quest_id: str) -> bool:
        """Whether the player has watched the quest's intro to its end once."""
        return (self._quest_root(quest_id) / INTRO_SEEN).exists()

    def mark_intro_seen(self, quest_id: str) -> None:
        root = self._quest_root(quest_id)
        root.mkdir(parents=True, exist_ok=True)
        if not (root / INTRO_SEEN).exists():
            write_synced(root / INTRO_SEEN, b"")
            sync_dir(root)

    def playthrough(self, quest_id: str) -> Playthrough | None:
        """The quest's current playthrough, or None when it has none."""
        root = self._quest_root(quest_id)
        if not (root / PLAYTHROUGH / "story.json").exists():
            return None
        return Playthrough.open(root / PLAYTHROUGH, kind=self.kind, scores=root / SCORES)

    def begin(self, quest: Quest) -> Playthrough:
        """A new playthrough of `quest`, replacing the one it had (started
        over: an unfinished one leaves no record; a finished one's is in
        the score history already)."""
        root = self._quest_root(quest.id)
        root.mkdir(parents=True, exist_ok=True)
        number = 1 + max([r.number for r in self.scores(quest.id)]
                         + [c.number for c in [self.standing(quest.id).current] if c is not None], default=0)
        shutil.rmtree(root / PLAYTHROUGH, ignore_errors=True)
        return Playthrough.begin(root / PLAYTHROUGH, kind=self.kind, quest=quest, number=number,
                                 scores=root / SCORES)


def describe_saves(root: Path | str) -> tuple[SavesManifest, dict[str, QuestStanding]] | None:
    """What a saves folder holds, read without opening it (no lock, nothing
    changed): its manifest and each quest's standing; None when it holds
    no saves."""
    root = Path(root)
    if not (root / MANIFEST).exists():
        return None
    manifest = _manifest(root)
    saves = Saves(root, manifest)
    quests = {f"{r.name}/{q.name}": saves.standing(f"{r.name}/{q.name}")
              for r in sorted(root.iterdir()) if r.is_dir() and QUEST_ID.match(r.name)
              for q in sorted(r.iterdir()) if q.is_dir() and QUEST_ID.match(q.name)}
    return manifest, quests


def adopt(incoming: Path | str, root: Path | str) -> str:
    """Make `incoming`, a copy of the saves brought back from another
    machine (the GPU box), the saves in `root`, if they are the same saves
    and behind in no quest: no fewer finished playthroughs, and a current
    playthrough that is not an earlier one or further back in the same one.
    It must sit next to `root`, so the swap is two renames on one disk. The
    saves it replaces are kept as `<root>.previous` until the next time.
    Returns what changed."""
    incoming, root = Path(incoming), Path(root)
    new = describe_saves(incoming)
    if new is None:
        raise SavesError(f"{incoming} holds no saves")
    old = describe_saves(root)
    changes: list[str] = []
    if old is not None:
        if new[0].id != old[0].id:
            raise SavesError(f"{incoming} holds other saves than yours; yours were kept")
        for quest_id, mine in old[1].items():
            theirs = new[1].get(quest_id)
            if theirs is None:
                raise SavesError(f"the copy has no {quest_id}; yours were kept")
            if theirs.scores < mine.scores:
                raise SavesError(f"the copy is behind yours in {quest_id} (fewer finished playthroughs); "
                                 "yours were kept")
            if _place(theirs.current) < _place(mine.current):
                raise SavesError(f"the copy is behind yours in {quest_id} (playthrough {_place(theirs.current)} "
                                 f"against {_place(mine.current)}); yours were kept")
            if (theirs.scores, _place(theirs.current)) != (mine.scores, _place(mine.current)):
                changes.append(f"{quest_id}: playthrough {_place(theirs.current)[0]}, clip {_place(theirs.current)[1]}")
        if _held(root / ".lock"):
            raise SavesError("your saves are open in another session on this computer; close it first")
    (incoming / ".lock").unlink(missing_ok=True)
    previous = root.with_name(root.name + ".previous")
    shutil.rmtree(previous, ignore_errors=True)
    if root.exists():
        root.rename(previous)
    incoming.rename(root)
    sync_dir(root.parent)
    changes += [f"{q}: new" for q in new[1] if old is None or q not in old[1]]
    return "saves updated" + (": " + "; ".join(changes) if changes else " (nothing new)")


def _place(current: Contents | None) -> tuple[int, int]:
    """How far a quest's current playthrough has got: (its number, its clip)."""
    return (current.number, current.clip) if current is not None else (0, 0)


# ── On disk ─────────────────────────────────────────────────────────

def _manifest(root: Path) -> SavesManifest:
    try:
        manifest = SavesManifest.model_validate_json((root / MANIFEST).read_bytes())
    except (ValidationError, OSError) as exc:
        raise SavesError(f"{root / MANIFEST} is not readable: {exc}") from None
    if manifest.format != FORMAT:
        raise SavesError(f"{root} was written by {'a newer' if manifest.format > FORMAT else 'an older'} version "
                         f"(format {manifest.format})")
    return manifest


def _finish_adoption(root: Path) -> None:
    """An adoption cut short between its two renames leaves the saves only
    as `<root>.previous`: put them back rather than begin new ones."""
    previous = root.with_name(root.name + ".previous")
    if not (root / MANIFEST).exists() and (previous / MANIFEST).exists():
        if root.exists() and not any(root.iterdir()):
            root.rmdir()
        if not root.exists():
            previous.rename(root)
            logger.warning("Restored the saves in %s from %s (a replacement was cut short)", root, previous)


def _lock(root: Path) -> None:
    """Take the saves for this process. A lock left by a process that is
    gone, or by another machine (a copied folder), is stale and replaced."""
    path = root / ".lock"
    for _ in range(2):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            if _held(path):
                raise SavesError(f"the saves in {root} are open in another session "
                                 f"({path.read_text(errors='replace').strip()}); close it first") from None
            logger.warning("Replacing a stale lock on %s", root)
            path.unlink(missing_ok=True)
            continue
        with os.fdopen(fd, "w") as f:
            f.write(f"{socket.gethostname()} {os.getpid()}")
        return
    raise SavesError(f"could not lock the saves in {root}")


def _held(path: Path) -> bool:
    """Whether the lock at `path` belongs to a live process on this machine
    (on Windows, any lock from this machine: delete `.lock` if nothing runs)."""
    try:
        host, pid = path.read_text(errors="replace").split()
    except (OSError, ValueError):
        return False
    if host != socket.gethostname() or not pid.isdigit():
        return False
    if os.name == "nt":
        return True
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _unlock(root: Path) -> None:
    path = root / ".lock"
    try:
        if path.read_text(errors="replace").split()[-1] == str(os.getpid()):
            path.unlink()
    except (OSError, IndexError):
        pass

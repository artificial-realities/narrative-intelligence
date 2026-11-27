"""The intro: the scripted clips that open a quest, rendered once and kept.

A quest's intro (`Quest.intro`) shows the world, the goal and the stakes
before the player takes over. It is written as Writer writes clips and
compiled by the same compiler, so its prompts speak the video model's
dialect exactly as the live film does, and it is rendered with the live
settings and the run's one clip shape, so the switch to live play has no
seam: every playthrough continues live from the intro's last frames, and
its last clip ends on the picture the player takes over on
(`start.scene`).

Making it needs the LTX-2.5 server (`main.py intro`). Each clip is
rendered in a few takes, the best is kept, and the next clip's takes
continue from the kept one, so the kept clips are one continuous picture.
The first clip renders from `intro.opening_image`, or from its words
alone when the quest has none. On disk, in the quest's folder:

    intro/
        intro.json        what was kept: each clip's take, the prompt it was
                          rendered from and whether it repeats the clip
                          before it; the opening image's fingerprint
        clip_01.mp4 ...   the kept takes, played in order before a
                          playthrough's first live clip
        last_frames.mp4   the last kept clip's tail, which every
                          playthrough continues from
        takeover.png      its last frame: the picture the player takes
                          over on (the door's and the catalog card's)
        takes/<nn>/       the takes of clip nn while one is being chosen:
                          take_<t>.mp4 and a strip of its frames, take_<t>.jpg

A rendered intro is used only while it matches the script: change a clip,
the opening image or a look a clip names, and its prompts change, so the
quest plays without it (as before it had one) until it is made again.
Without a video backend the intro is its words, played at story pace.
"""

from __future__ import annotations

import asyncio
import hashlib
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from src.models.quest import Quest
from src.playback import Playable
from src.story.compiler import compile_clip
from src.story.schemas import BeatPlan, ClipSpec, DialogueLine
from src.story.world import ClipRecord, WorldModel
from src.util.durable import replace

FOLDER = "intro"
RECORD = "intro.json"
LAST_FRAMES = "last_frames.mp4"
TAKEOVER = "takeover.png"


class IntroError(ValueError):
    """The intro cannot be rendered or kept as asked; the message says why."""


class Kept(BaseModel):
    """A kept take: clip `clip`'s take `take`, the prompt it was rendered
    from, and whether its head repeats the clip before it (every clip but
    one seeded from the opening image or from words)."""

    clip: int
    take: int
    prompt: str
    overlap: bool = True
    speech: bool = False


class IntroRecord(BaseModel):
    format: int = 1
    opening: str = ""          # the opening image's fingerprint ("" = none)
    clips: list[Kept] = Field(default_factory=list)


class Rendered(BaseModel):
    """A complete intro that matches its script: the kept clips in order and
    the frames live play continues from."""

    clips: list[Path]
    kept: list[Kept]
    last_frames: Path
    takeover: Path | None = None


def folder(quest: Quest) -> Path:
    if quest.folder is None:
        raise IntroError("the quest has no folder")
    return quest.folder / FOLDER


def prompts(quest: Quest) -> list[str]:
    """Each intro clip's prompt, from the same compiler as the live film:
    the first opens on the intro's opening picture with every look in
    full, and the rest continue, describing what enters the picture."""
    intro = quest.intro
    if intro is None:
        return []
    world = WorldModel.from_quest(quest)
    world.first_frame = list(intro.clips[0].on_screen)
    beat = BeatPlan(intent="the intro", framing=intro.framing, clips=[_spec(c) for c in intro.clips])
    out: list[str] = []
    for i, clip in enumerate(intro.clips):
        world.camera_location = clip.place
        for ref in clip.on_screen:
            e = world.entities.get(ref)
            if e is not None:
                e.present, e.location = True, clip.place
        out.append(compile_clip(beat, i, world, scene=intro.opening if i == 0 else "", opening=i == 0,
                                clip_no=i + 1))
        world.clips.append(ClipRecord(clip=i + 1, action=clip.action, on_screen=list(clip.on_screen),
                                      end_state=clip.end_state, location=clip.place))
        world.clip = i + 1
    return out


def _spec(clip) -> ClipSpec:
    return ClipSpec(cut_to=clip.cut_to, action=clip.action, end_state=clip.end_state,
                    camera_motion=clip.camera_motion, ambient_sound=clip.ambient_sound,
                    on_screen=list(clip.on_screen),
                    dialogue=[DialogueLine(speaker=d.speaker, line=d.line, delivery=d.delivery)
                              for d in clip.dialogue])


def _opening_fingerprint(quest: Quest) -> str:
    name = quest.intro.opening_image if quest.intro is not None else ""
    if not name:
        return ""
    return hashlib.sha256(quest.image(name).read_bytes()).hexdigest()[:16]


def read_record(quest: Quest) -> IntroRecord:
    path = folder(quest) / RECORD
    if not path.exists():
        return IntroRecord()
    try:
        return IntroRecord.model_validate_json(path.read_bytes())
    except ValidationError as exc:
        raise IntroError(f"{path} is not readable: {exc}") from None


def _write_record(quest: Quest, record: IntroRecord) -> None:
    path = folder(quest) / RECORD
    path.parent.mkdir(parents=True, exist_ok=True)
    replace(path, record.model_dump_json(indent=2).encode("utf-8"))


def rendered(quest: Quest) -> Rendered | None:
    """The quest's rendered intro, when every clip is kept, each from the
    prompt its script compiles to now, and the frames live play continues
    from are there; otherwise None (the quest plays as if it had none)."""
    if quest.intro is None or quest.folder is None:
        return None
    try:
        record = read_record(quest)
        current = prompts(quest)
        opening = _opening_fingerprint(quest)
    except (IntroError, OSError):
        return None
    kept = sorted(record.clips, key=lambda k: k.clip)
    if (record.opening != opening or [k.clip for k in kept] != list(range(1, len(current) + 1))
            or [k.prompt for k in kept] != current):
        return None
    root = folder(quest)
    clips = [root / _clip_name(k.clip) for k in kept]
    last = root / LAST_FRAMES
    if not all(p.exists() for p in clips) or not last.exists():
        return None
    takeover = root / TAKEOVER
    return Rendered(clips=clips, kept=kept, last_frames=last, takeover=takeover if takeover.exists() else None)


def playables(quest: Quest, *, video: bool, seconds: float, overlap_seconds: float = 0.0) -> list[Playable]:
    """The intro as the screen plays it, numbered up to 0 so the first live
    clip is still clip 1: the kept clips (video, when the intro is
    rendered), or its words at story pace (text). Empty when there is
    nothing to play."""
    intro = quest.intro
    if intro is None:
        return []
    n = len(intro.clips)
    names = {quest.protagonist.id: quest.protagonist.name} | {c.id: c.name for c in quest.cast}
    if video:
        made = rendered(quest)
        if made is None:
            return []
        return [Playable(clip=i - n + 1, path=str(path), duration=seconds, intro=True,
                         overlap_seconds=overlap_seconds if k.overlap else 0.0, speech=k.speech,
                         action=intro.clips[i].action)
                for i, (path, k) in enumerate(zip(made.clips, made.kept))]
    return [Playable(clip=i - n + 1, duration=seconds, intro=True, action=c.action,
                     dialogue=[f"{names.get(d.speaker, d.speaker)}: {d.line}" for d in c.dialogue],
                     speech=bool(c.dialogue))
            for i, c in enumerate(intro.clips)]


def frames(quest: Quest) -> Path | None:
    """The frames a quest's live play continues from: its rendered intro's."""
    made = rendered(quest)
    return made.last_frames if made is not None else None


# ── Making it (on the GPU) ──────────────────────────────────────────

def _clip_name(n: int) -> str:
    return f"clip_{n:02d}.mp4"


def _takes_dir(quest: Quest, n: int) -> Path:
    return folder(quest) / "takes" / f"{n:02d}"


def status(quest: Quest) -> list[str]:
    """Where the intro stands, a line per clip."""
    if quest.intro is None:
        return [f"quest {quest.id} has no intro"]
    record = read_record(quest)
    current = prompts(quest)
    opening = _opening_fingerprint(quest)
    kept = {k.clip: k for k in record.clips}
    lines = []
    if record.clips and record.opening != opening:
        lines.append("the opening image changed since the intro was rendered: render it again from clip 1")
    for n in range(1, len(current) + 1):
        takes = sorted(_takes_dir(quest, n).glob("take_*.mp4"))
        k = kept.get(n)
        if k is not None:
            state = f"kept take {k.take}" + ("" if k.prompt == current[n - 1] else ", but its script changed")
        else:
            state = "not kept yet"
        lines.append(f"clip {n}: {state}" + (f"; {len(takes)} take(s) waiting in {_takes_dir(quest, n)}"
                                               if takes else ""))
    made = rendered(quest)
    lines.append("complete: every playthrough begins with it" if made is not None
                 else "not complete: the quest plays without an intro until every clip is kept")
    return lines


def render_takes(quest: Quest, config, n: int, takes: int, *, say: Callable[[str], None] = print) -> list[Path]:
    """Render `takes` more takes of intro clip `n` on the LTX-2.5 server:
    clip 1 from the opening image (or its words alone), every later clip
    continuing from the kept take of the clip before it."""
    from src.i2v.ltxv import LtxvI2V
    from src.i2v.shape import ClipShape

    if quest.intro is None:
        raise IntroError(f"quest {quest.id} has no intro")
    current = prompts(quest)
    if not 1 <= n <= len(current):
        raise IntroError(f"the intro has clips 1-{len(current)}")
    record = read_record(quest)
    kept = {k.clip: k for k in record.clips}
    if n > 1 and (kept.get(n - 1) is None or kept[n - 1].prompt != current[n - 2]):
        raise IntroError(f"keep a take of clip {n - 1}, rendered from its current script, first")
    if n > 1 and record.opening != _opening_fingerprint(quest):
        raise IntroError("the opening image changed since clip 1 was kept: render the intro again from clip 1")
    image = str(quest.image(quest.intro.opening_image)) if quest.intro.opening_image else ""
    out = _takes_dir(quest, n)
    out.mkdir(parents=True, exist_ok=True)
    first = 1 + max([int(p.stem.split("_")[1]) for p in out.glob("take_*.mp4")], default=0)
    made: list[Path] = []
    for t in range(first, first + takes):
        i2v = LtxvI2V(server_url=config.ltxv_server_url, continuity_strength=config.ltxv_continuity_strength,
                      output_dir=out)
        shape = ClipShape.from_config(config, fps=i2v.frame_rate)
        if t == first:
            i2v.check_shape(shape)
            if n == 1 and image:
                i2v.check_reference(image)
        if n > 1:
            i2v.resume_from(folder(quest) / _clip_name(n - 1))
        path = asyncio.run(i2v.synthesize(image_path=image, prompt=current[n - 1], clip_no=n, shape=shape))
        if path is None:
            raise IntroError(f"the server did not render clip {n} take {t}: {i2v.last_render}")
        take = out / f"take_{t}.mp4"
        Path(path).replace(take)
        _strip(take, out / f"take_{t}.jpg")
        made.append(take)
        say(f"clip {n} take {t}: {take} (frames: {take.with_suffix('.jpg')}; "
            f"rendered in {i2v.last_render.get('latency_s', '?')} s)")
    return made


def keep(quest: Quest, n: int, take: int, *, fps: float) -> list[str]:
    """Keep take `take` of intro clip `n`. Kept clips after it, and their
    takes, continued from the clip it replaces, so they go. Keeping the
    last clip cuts the frames live play continues from."""
    from src.i2v.ltxv import cut_last_frames
    from src.util.media import last_frame_png

    current = prompts(quest)
    if not 1 <= n <= len(current):
        raise IntroError(f"the intro has clips 1-{len(current)}")
    source = _takes_dir(quest, n) / f"take_{take}.mp4"
    if not source.exists():
        raise IntroError(f"there is no take {take} of clip {n} ({source})")
    root = folder(quest)
    record = read_record(quest)
    said: list[str] = []
    for k in [k for k in record.clips if k.clip >= n]:
        (root / _clip_name(k.clip)).unlink(missing_ok=True)
        if k.clip > n:
            said.append(f"clip {k.clip}'s kept take went: it continued from the clip replaced")
    record.clips = [k for k in record.clips if k.clip < n]
    for d in sorted((root / "takes").glob("*")):
        if d.is_dir() and d.name.isdigit() and int(d.name) > n and any(d.iterdir()):
            shutil.rmtree(d)
            said.append(f"clip {int(d.name)}'s takes went: they continued from the clip replaced")
    shutil.copyfile(source, root / _clip_name(n))
    clip = quest.intro.clips[n - 1]
    record.clips.append(Kept(clip=n, take=take, prompt=current[n - 1], overlap=n > 1, speech=bool(clip.dialogue)))
    if n == 1:
        record.opening = _opening_fingerprint(quest)
    shutil.rmtree(_takes_dir(quest, n), ignore_errors=True)
    if (root / "takes").is_dir() and not any((root / "takes").iterdir()):
        (root / "takes").rmdir()
    (root / LAST_FRAMES).unlink(missing_ok=True)
    (root / TAKEOVER).unlink(missing_ok=True)
    if n == len(current):
        cut_last_frames(root / _clip_name(n), root / LAST_FRAMES, fps=fps)
        replace(root / TAKEOVER, last_frame_png(root / _clip_name(n)))
    _write_record(quest, record)
    said.append(f"kept take {take} of clip {n}" + (": the intro is complete" if rendered(quest) is not None
                                                   else f"; next, render clip {n + 1}" if n < len(current) else ""))
    return said


def _strip(video: Path, dest: Path) -> None:
    """Four frames of a take side by side, to choose by eye."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", "fps=2/3,scale=320:-2,tile=4x1",
                    "-frames:v", "1", str(dest)], check=True, capture_output=True)

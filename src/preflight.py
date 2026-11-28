"""Setup checks: what a run needs, found before it starts and without a paid call.

`python main.py check` prints every finding and probes the LTX-2.5 server
when the config renders video. `play` runs the same checks without the
probe (the live loop checks the server itself before anything renders) and
stops on errors, so a missing key is a sentence, not a traceback.

Secrets are reported as set or missing, never shown.
"""

from __future__ import annotations

import os
import platform
import shutil
import sys
import tempfile
from dataclasses import dataclass

from src import intro
from src.models.config import Config
from src.models.quest import Quest

OPENAI_KEYS_URL = "https://platform.openai.com/api-keys"


@dataclass
class Finding:
    level: str      # "ok", "warning" or "error"
    message: str


def check_setup(config: Config, *, probe_server: bool = True) -> list[Finding]:
    """What every film needs: Python, the models and the key, and for video
    ffmpeg and (with `probe_server`) a ready LTX-2.5 server."""
    found: list[Finding] = []

    def add(level: str, message: str) -> None:
        found.append(Finding(level, message))

    version = platform.python_version()
    add("ok" if sys.version_info >= (3, 11) else "warning",
        f"Python {version}" + ("" if sys.version_info >= (3, 11) else " (tested on 3.11 and newer)"))

    _check_llm(config, add)

    if not config.video_enabled:
        add("ok", "text mode, a testing tool: the quests as text in test saves, no GPU or ffmpeg needed")
        return found

    missing = [tool for tool in ("ffmpeg", "ffprobe") if not shutil.which(tool)]
    if missing:
        add("error", f"{' and '.join(missing)} not found on the PATH: install ffmpeg "
                     f"(apt install ffmpeg, brew install ffmpeg, or ffmpeg.org)")
    else:
        add("ok", "ffmpeg and ffprobe found")
    if probe_server:
        _check_server(config, add)
    return found


def check_quest(config: Config, quest: Quest, *, probe_server: bool = False,
                continues: bool | None = None) -> list[Finding]:
    """What a film of `quest` needs beyond the setup: for video, its first
    picture, fitted to the server's frame when `probe_server`, unless it
    `continues` a rendered intro's picture (default: the quest has one)."""
    found = [Finding("ok", f"quest {quest.id}: {quest.title} ({quest.protagonist.name}, {len(quest.objectives)} "
                           f"objectives, {len(quest.truths)} truths, {len(quest.hints)} hints)")]
    if quest.intro is not None:
        made = intro.rendered(quest)
        found.append(Finding("ok", f"quest {quest.id}: its intro is rendered ({len(made.clips)} clips)" if made
                             else f"quest {quest.id}: its intro is not rendered yet (`main.py intro`); a video "
                                  "playthrough begins without it, and text plays its words"))
    found += [Finding("warning", f"quest {quest.id}: {note}") for note in quest.long_looks()]
    if not config.video_enabled:
        return found
    if continues is None:
        continues = intro.frames(quest) is not None
    reference = quest.reference_image()
    if continues:
        return found
    if reference is None:
        found.append(Finding("error", f"quest {quest.id} has no `start.reference_image` yet; a video playthrough "
                                      "starts from one (until it has one, play it as text)"))
    elif probe_server:
        _check_reference(config, quest.id, reference, lambda level, msg: found.append(Finding(level, msg)))
    return found


def _check_llm(config: Config, add) -> None:
    if not (config.writer_model and config.editor_model):
        add("error", "writer_model and editor_model must both be set in the config")
    if os.getenv("OPENAI_API_KEY", "").strip():
        add("ok", f"OPENAI_API_KEY is set (not tried against OpenAI); "
                  f"Writer {config.writer_model}, Editor {config.editor_model}")
    else:
        add("error", f"OPENAI_API_KEY is not set: create a key at {OPENAI_KEYS_URL} and put it in .env "
                     f"(cp .env.example .env)")


def _check_server(config: Config, add) -> None:
    from src.i2v.ltxv import LtxvI2V
    from src.i2v.shape import ClipShape, RendererNotReady

    with tempfile.TemporaryDirectory() as scratch:
        client = LtxvI2V(server_url=config.ltxv_server_url, output_dir=scratch)
        health = client._probe_health()
        shape = ClipShape.from_config(config, fps=client.frame_rate)
        try:
            client.check_shape(shape)
        except RendererNotReady as exc:
            add("error", str(exc))
            return
        gpu = (health or {}).get("gpu") or "unknown GPU"
        add("ok", f"LTX-2.5 server at {config.ltxv_server_url}: ready on {gpu}, "
                  f"{(health or {}).get('width')}x{(health or {}).get('height')}, warm [{shape.render_frames}] frames")


def _check_reference(config: Config, quest_id: str, reference, add) -> None:
    from src.i2v.ltxv import LtxvI2V, ReferenceRefused

    with tempfile.TemporaryDirectory() as scratch:
        client = LtxvI2V(server_url=config.ltxv_server_url, output_dir=scratch)
        try:
            verdict = client.check_reference(reference)
        except ReferenceRefused as exc:
            add("error", f"quest {quest_id}: reference image refused: {exc}")
            return
        for note in verdict.get("warnings", []):
            add("warning", f"quest {quest_id}: reference image: {note}")

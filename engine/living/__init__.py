"""The living engine version: the baseline's storyteller over a world that
keeps its own clock, with a World role that runs what happens off screen
(see `engine.py` and README.md)."""

from __future__ import annotations

from engine.interface import Context
from engine.living.engine import Living, Settings

ROLES = ("genesis", "writer", "editor", "world")


def create(seed: str, settings: dict, ctx: Context) -> Living:
    return Living(seed, Settings(**(settings or {})), ctx)

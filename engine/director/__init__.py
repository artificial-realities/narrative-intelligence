"""The director engine version: the living engine with a Director that
reads the whole story for what matters to the player and paces it (cut,
press, frame), and a World that can plan fronts (see `engine.py` and
README.md)."""

from __future__ import annotations

from engine.director.engine import Directed, Settings
from engine.interface import Context

ROLES = ("genesis", "writer", "editor", "world", "director")


def create(seed: str, settings: dict, ctx: Context) -> Directed:
    return Directed(seed, Settings(**(settings or {})), ctx)

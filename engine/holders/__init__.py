"""The holders engine version: the living engine with the fronts World,
secrets whose tellers want them out, a timer that sends a teller when
nobody comes, and skipped rest, in place of the director version's
Director (see `engine.py` and README.md)."""

from __future__ import annotations

from engine.holders.engine import Holders, Settings
from engine.interface import Context

ROLES = ("genesis", "writer", "editor", "world", "reader")


def create(seed: str, settings: dict, ctx: Context) -> Holders:
    return Holders(seed, Settings(**(settings or {})), ctx)

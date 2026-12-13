"""The baseline engine version: Genesis, a Writer and an Editor over a typed
world model (see `engine.py` and README.md)."""

from __future__ import annotations

from engine.baseline.engine import Baseline, Settings
from engine.interface import Context

ROLES = ("genesis", "writer", "editor")


def create(seed: str, settings: dict, ctx: Context) -> Baseline:
    return Baseline(seed, Settings(**(settings or {})), ctx)

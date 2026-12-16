"""A freight crossing with three ways of deciding what happens."""

from engine.crossing.engine import Crossing, Settings
from engine.interface import Context

ROLES = ("decision",)


def create(seed: str, settings: dict, ctx: Context) -> Crossing:
    return Crossing(seed, Settings(**settings), ctx)

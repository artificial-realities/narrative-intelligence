"""What the lab and an engine version agree on. Provisional.

This is the least the lab needs to run a reality headless, record it and
replay it, not a claim about how narrative progression works. Change it
when an engine needs something else, and say so in the commit.

An engine version is a package `engine/<name>/` that exposes:

    ROLES            the model roles it calls (the run config sets a model for each)
    create(seed, settings, ctx) -> Engine

`seed` is whatever the experimenter wrote to start the reality (how a
reality is defined and begun is itself a research question; the version
decides what it reads in it), `settings` the version's own options from
the run config, and `ctx` what the lab provides.

Rules every version keeps, because traceability depends on them:

- Every model call goes through `ctx.llm`, which records it, prices it,
  holds it to the budget, and in a replay serves the recorded reply.
- Given the same inputs and the same model replies, a version does the
  same thing: no wall clock and no randomness except `ctx.rng`.
- What the engine decides and why goes to `ctx.trace` (its own event
  kinds, with whatever structure it has).
- It never catches `Halt`.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any, Protocol


class Halt(BaseException):
    """The lab stops the run now: the budget cannot cover the next call, or a
    replay has no recorded reply for it. A BaseException, so an engine's own
    `except Exception` never swallows it."""


@dataclass
class Reply:
    """A model's answer. `parsed` is the JSON object when a schema was given
    and the reply is whole; otherwise None and `error` says why (the call
    failed, the model refused, the reply was cut off or is not JSON)."""

    text: str = ""
    parsed: dict | None = None
    error: str = ""


class LLM(Protocol):
    async def call(self, role: str, messages: list[dict], schema: type | None = None, *, key: str = "") -> Reply:
        """One model call for `role`, with the model and settings the run config
        gives that role. `schema` (a pydantic model) asks for strict structured
        output. `key` names the call within its step when calls may run in
        parallel; by default calls are numbered per role in order."""
        ...


class Trace(Protocol):
    def event(self, kind: str, **data: Any) -> None:
        """Record what happened, in the run's event log."""
        ...


@dataclass
class Context:
    llm: LLM
    trace: Trace
    rng: random.Random


class Engine(Protocol):
    async def step(self, inputs: list[str]) -> str:
        """Advance the reality once, by as much as the version decides, given
        what the player typed since the last step (often nothing). Returns what
        the player perceives, as text: for now the only interface."""
        ...

    def state(self) -> dict:
        """The whole state as JSON-able data, for inspection."""
        ...

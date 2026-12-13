"""Who plays a run.

A player is asked before each step what it types (`inputs`; often
nothing) and shown what the step produced (`observe`). Every kind is a
starting point, and none is a model of real players:

- `none`: types nothing; the reality runs on its own.
- `script`: types fixed lines before given steps.
- `persona`: a simulated player, the model role `player`, given a persona
  in the config and the last few steps it saw (`lab/prompts/player.md`).
- `human`: a person at the terminal.

In a replay, what was typed comes from the recording, and the player only
watches until the run goes live.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from engine.interface import Halt
from lab.config import PlayerConfig

PROMPT = Path(__file__).resolve().parent / "prompts" / "player.md"


class Stopped(Halt):
    """The person at the terminal ended the run."""


class Player:
    async def inputs(self, step: int) -> list[str]:
        return []

    def observe(self, step: int, text: str) -> None:
        pass


class Script(Player):
    def __init__(self, script: dict[int, str]) -> None:
        self.script = script

    async def inputs(self, step: int) -> list[str]:
        line = self.script.get(step, "").strip()
        return [line] if line else []


class Human(Player):
    async def inputs(self, step: int) -> list[str]:
        if step == 1:
            return []
        line = await asyncio.to_thread(_ask)
        if line is None or line.strip() in ("/quit", "/q"):
            raise Stopped("the player ended the run")
        return [line.strip()] if line.strip() else []

    def observe(self, step: int, text: str) -> None:
        print(f"\n── step {step} ──\n{text}\n", flush=True)


def _ask() -> str | None:
    try:
        return input("> (Enter: let it run; /quit: stop) ")
    except EOFError:
        return None


class Turn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # What the simulated player makes of the moment and wants, for the record.
    thinking: str
    # What they type; empty to let the story run.
    input: str


class Persona(Player):
    def __init__(self, persona: str, memory: int, llm) -> None:
        self.persona, self.memory, self.llm = persona, memory, llm
        self.seen: list[tuple[int, str, str]] = []   # (step, typed before it, what it showed)
        self._typed: dict[int, str] = {}

    async def inputs(self, step: int) -> list[str]:
        if not self.seen:
            return []
        recent = self.seen[-self.memory:]
        story = "\n\n".join((f"[you typed: {typed}]\n" if typed else "") + f"[step {s}]\n{text}"
                            for s, typed, text in recent)
        system = PROMPT.read_text(encoding="utf-8").strip().replace("{persona}", self.persona.strip())
        reply = await self.llm.call("player", [{"role": "system", "content": system},
                                               {"role": "user", "content": story}], Turn)
        if reply.parsed is None:
            return []
        typed = " ".join(str(reply.parsed.get("input", "")).split())
        self._typed[step] = typed
        return [typed] if typed else []

    def observe(self, step: int, text: str) -> None:
        self.seen.append((step, self._typed.pop(step, ""), text))

    def typed(self, step: int, inputs: list[str]) -> None:
        """What was typed before `step` when it came from a recording."""
        self._typed[step] = " ".join(inputs)


def make(config: PlayerConfig, llm, *, human: bool = False) -> Player:
    if human or config.kind == "human":
        if not sys.stdin.isatty():
            raise SystemExit("a human player needs a terminal")
        return Human()
    if config.kind == "script":
        return Script(config.script)
    if config.kind == "persona":
        return Persona(config.persona, config.memory, llm)
    return Player()

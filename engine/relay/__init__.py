"""Living with a listener that can change the clock from a scene."""

from __future__ import annotations

from pydantic import Field

from engine import living
from engine.interface import Context
from engine.living.engine import Living, Settings as LivingSettings
from engine.relay.listener import listen

ROLES = (*living.ROLES, "listener")


class Settings(LivingSettings):
    # First *displayed* scene to listen to. A later one allows a matched
    # fork after a scene in a recorded living play.
    first_scene: int = Field(default=1, ge=1)
    # In the original runs, the Listener copied a passage. In this
    # variant it points to a numbered line in the displayed scene.
    cite_lines: bool = False


class Relay(Living):
    async def step(self, inputs: list[str]) -> str:
        # At the end time of the previous beat. No access to the next
        # instruction, even when the lab has already obtained it.
        if self.world is not None and self.world.step >= self.settings.first_scene:
            await listen(self.world, self.off, self.ctx, cite_lines=self.settings.cite_lines)
        return await super().step(inputs)


def create(seed: str, settings: dict, ctx: Context) -> Relay:
    return Relay(seed, Settings(**(settings or {})), ctx)

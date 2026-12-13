"""The story's long memory: the Editor's summaries and checkpoints, for good.

The Editor writes a **summary** of the steps since its last run and, when it
sees the story has turned, names a **checkpoint**: the step it turned on
and a summary of the story from the checkpoint before (or the beginning)
up to there. Each record also keeps the entities it involves, which code
takes from the beats it covers (who and what was in the scene, the places,
who was named), so that when one of them comes back into the story, the
part of the past it was in can be put in front of the roles again
(`context.coming_back`).

The world model holds only what is current (the story so far, since the
last checkpoint); these records are kept here, append-only, and are part
of the engine's state.
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter


class Summary(BaseModel):
    """Steps `first`-`last`, as the Editor summarised them."""

    kind: Literal["summary"] = "summary"
    first: int
    last: int
    text: str
    entities: list[str] = Field(default_factory=list)


class Checkpoint(BaseModel):
    """Where the story turned: step `at`, which the Editor named `name`, and
    its summary of the story from `first` (after the checkpoint before) up to
    there. `noticed_at` is the step the Editor had read up to."""

    kind: Literal["checkpoint"] = "checkpoint"
    name: str
    first: int
    at: int
    summary: str
    noticed_at: int = 0
    entities: list[str] = Field(default_factory=list)


Record = Annotated[Summary | Checkpoint, Field(discriminator="kind")]
RECORD = TypeAdapter(Record)


class History:
    """Every summary and checkpoint, oldest first."""

    def __init__(self, records: list[Summary | Checkpoint] | None = None) -> None:
        self.records: list[Summary | Checkpoint] = list(records or [])

    def dump(self) -> list[dict]:
        return [r.model_dump() for r in self.records]

    def summaries(self) -> list[Summary]:
        return [r for r in self.records if isinstance(r, Summary)]

    def checkpoints(self) -> list[Checkpoint]:
        return [r for r in self.records if isinstance(r, Checkpoint)]

    def last_checkpoint(self) -> Checkpoint | None:
        return next((r for r in reversed(self.records) if isinstance(r, Checkpoint)), None)

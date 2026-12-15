"""Run and judge configs: what an experiment fixes, in a YAML file.

Each run keeps its config in `run.json`, and replay loads it from there:
a field added later needs a default, or old runs stop replaying.

Nothing here has a default model or price. Whoever sets up an experiment
reads the provider's current documentation, picks the models, writes down
why, and copies the prices with where and when they were read. A config
with a model and no price is refused, and so is a run with no budget.
`lab/run.example.yaml` shows every field.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class RoleModel(_Strict):
    """The model a role calls, and how. `max_output_tokens` is required: the
    budget's worst case for a call rests on it (reasoning tokens count)."""

    model: str
    why: str = Field(min_length=1)
    max_output_tokens: int = Field(gt=0)
    reasoning_effort: str = ""
    timeout_s: float = 120.0
    # Transport retries (no connection, timeout, rate limit, server error),
    # each reserved, recorded and paid for like any call.
    retries: int = Field(default=2, ge=0)
    # Sampling parameters. Live calls check these against the priced request.
    extra: dict[str, Any] = Field(default_factory=dict)


class Price(_Strict):
    """US dollars per million tokens, as the provider publishes them.
    `cache_write`: input written to the prompt cache, for models billed for
    it; without it such tokens are charged at the input price and the run
    records `unpriced_cache_writes`."""

    input: float = Field(ge=0)
    output: float = Field(ge=0)
    cached_input: float | None = Field(default=None, ge=0)
    cache_write: float | None = Field(default=None, ge=0)
    source: str = Field(min_length=1)
    checked: str = Field(min_length=1)


class Paid(_Strict):
    roles: dict[str, RoleModel]
    prices: dict[str, Price]
    budget_usd: float = Field(gt=0)
    # Required for live work. Keep old recordings without one replayable.
    ledger: str = ""

    @model_validator(mode="after")
    def _priced(self):
        missing = sorted({r.model for r in self.roles.values()} - set(self.prices))
        if missing:
            raise ValueError(f"no price for {', '.join(missing)}: read the provider's pricing page and add it "
                             "under `prices` with its source and the date")
        return self


class PlayerConfig(_Strict):
    """Who plays. `script` maps a step to what is typed before it (after
    seeing the step before); `persona` describes a simulated player, played
    by the role `player`; `memory` is how many recent steps it remembers."""

    kind: Literal["none", "script", "persona", "human"] = "none"
    script: dict[int, str] = Field(default_factory=dict)
    persona: str = ""
    memory: int = 12


class RunConfig(Paid):
    name: str = Field(min_length=1)
    about: str = ""
    engine: str
    seed: str = ""
    engine_settings: dict[str, Any] = Field(default_factory=dict)
    player: PlayerConfig = Field(default_factory=PlayerConfig)
    steps: int = Field(gt=0)
    rng_seed: int = 0
    # Replies the experimenter wrote for a role, served in order instead of a
    # model's: an authored world in place of a generated one, a notebook held
    # fixed. A mapping is sent as its JSON, text as it is. A scripted role has
    # no model; when its replies run out, the run stops.
    scripted: dict[str, list[Any]] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _player(self):
        if self.player.kind == "persona" and "player" not in self.roles:
            raise ValueError("a persona player needs a model for the role `player`")
        both = sorted(set(self.scripted) & set(self.roles))
        if both:
            raise ValueError(f"scripted and given a model: {', '.join(both)}; choose one")
        return self


class JudgeConfig(Paid):
    name: str = "judge"
    about: str = ""
    # What the judge compares, one question each.
    questions: list[str] = Field(min_length=1)
    # Characters kept from each player view, excluding the cut marker.
    max_chars: int = Field(default=60000, ge=0)

    @model_validator(mode="after")
    def _judge(self):
        if "judge" not in self.roles:
            raise ValueError("a judge config needs a model for the role `judge`")
        return self


class AuditConfig(Paid):
    """A continuity audit (`lab/audit.py`): roles `auditor` and `verifier`."""

    name: str = "audit"
    about: str = ""
    # How many steps before the new one the auditor reads as they were shown.
    context_steps: int = Field(default=2, ge=0)
    # The most characters of the story the verifier reads (cited and latest steps kept).
    max_story_chars: int = Field(default=120000, gt=0)

    @model_validator(mode="after")
    def _readers(self):
        missing = {"auditor", "verifier"} - set(self.roles)
        if missing:
            raise ValueError(f"an audit config needs models for the roles {sorted(missing)}")
        return self


def load(path: Path | str, kind: type[BaseModel]) -> Any:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    try:
        return kind(**data)
    except Exception as exc:
        raise SystemExit(f"{path}: {exc}") from None

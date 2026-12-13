"""The baseline's prompt templates (`.md` files with `{variable}`
placeholders), and one structured call to a role."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ValidationError

from engine import POLICY

FOLDER = Path(__file__).resolve().parent / "prompts"


@lru_cache(maxsize=32)
def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8").strip()


def prompt(name: str, **values: Any) -> str:
    """The template `prompts/<name>.md`, filled in."""
    text = _read(str(FOLDER / f"{name}.md"))
    return text.format(**values) if values else text


def policy() -> str:
    """The content policy, the same for every engine version."""
    return _read(str(POLICY))


async def ask(llm, role: str, system: str, user: str, schema: type[BaseModel]) -> tuple[BaseModel | None, str]:
    """One structured call for `role`, parsed into `schema`: the result and
    "", or None and why there is none."""
    reply = await llm.call(role, [{"role": "system", "content": system}, {"role": "user", "content": user}], schema)
    if reply.parsed is None:
        return None, reply.error or "no reply"
    try:
        return schema(**reply.parsed), ""
    except ValidationError as exc:
        return None, f"the reply was not a {schema.__name__} ({exc.error_count()} errors)"

"""The director version's prompt templates (`prompts/*.md`). The content
policy and the structured call are the baseline's."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from engine.baseline.prompts import ask, policy

FOLDER = Path(__file__).resolve().parent / "prompts"

__all__ = ["ask", "policy", "prompt"]


@lru_cache(maxsize=32)
def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8").strip()


def prompt(name: str, **values: Any) -> str:
    """The template `prompts/<name>.md`, filled in."""
    text = _read(str(FOLDER / f"{name}.md"))
    return text.format(**values) if values else text

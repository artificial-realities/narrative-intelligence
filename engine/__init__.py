"""The narrative engine: the subject of the research.

Each folder here is one engine version (`engine/interface.py` says what
the lab expects of it). Versions live side by side so they can be
compared from one checkout; a version that is no longer useful is
deleted, and git and its runs keep it.
"""

from __future__ import annotations

import importlib
from pathlib import Path
from types import ModuleType

POLICY = Path(__file__).resolve().parent / "policy.md"


def load(name: str) -> ModuleType:
    """The engine version `engine/<name>/`."""
    if not name.isidentifier() or not (Path(__file__).resolve().parent / name / "__init__.py").exists():
        raise ValueError(f"no engine version {name!r} in engine/")
    module = importlib.import_module(f"engine.{name}")
    for attr in ("ROLES", "create"):
        if not hasattr(module, attr):
            raise ValueError(f"engine/{name} does not define {attr}")
    return module

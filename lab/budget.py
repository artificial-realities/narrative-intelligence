"""Spending limits, enforced before every paid call.

A **ledger** is a file with a cap in US dollars. Before a call, the client
reserves the call's worst case in every ledger the run draws on: the
prompt's estimated tokens at the uncached input price plus the role's
`max_output_tokens` at the output price. If a reservation does not fit,
the call is not made and the run halts (`BudgetExhausted`). After the call
the reservation is settled at what it cost; a call that timed out or lost
its connection may still be billed, so it is settled at the full
reservation. A reservation never settled (a crashed process) stays counted.

Every process that opens the same file shares the cap: each operation
takes an exclusive lock on the file (POSIX `flock`), so parallel calls and
parallel runs cannot overspend between them. A run has its own ledger
(`budget.jsonl` in its folder); a research session can give many runs one
more (`ledger:` in their configs) for a total such as "$10 for this
objective".

This covers only the calls the lab makes, not the research agent's own
model usage.
"""

from __future__ import annotations

import fcntl
import json
import os
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from engine.interface import Halt


class BudgetExhausted(Halt):
    """The next call's worst case does not fit in a ledger's cap."""


class Ledger:
    def __init__(self, path: Path | str, cap_usd: float | None = None, note: str = "") -> None:
        """Open the ledger at `path`, or create it with `cap_usd` (a new ledger
        needs one). An existing ledger keeps its own cap."""
        self.path = Path(path)
        with self._locked() as f:
            lines = f.read().splitlines()
            if not lines:
                if cap_usd is None or cap_usd < 0:
                    raise ValueError(f"no ledger at {self.path}; creating one needs a cap in USD")
                self._append(f, {"op": "open", "cap": float(cap_usd), "note": note})

    @contextmanager
    def _locked(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a+", encoding="utf-8") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            try:
                f.seek(0)
                yield f
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)

    @staticmethod
    def _append(f, record: dict) -> None:
        record = {**record, "t": datetime.now().astimezone().isoformat(timespec="seconds")}
        f.seek(0, os.SEEK_END)
        f.write(json.dumps(record) + "\n")
        f.flush()
        os.fsync(f.fileno())

    @staticmethod
    def _tally(text: str) -> dict:
        cap, spent, held = 0.0, 0.0, {}
        for line in text.splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("op") == "open":
                cap = float(r["cap"])
            elif r.get("op") == "reserve":
                held[r["id"]] = float(r["usd"])
            elif r.get("op") == "settle":
                held.pop(r["id"], None)
                spent += float(r["usd"])
        reserved = sum(held.values())
        return {"cap": cap, "spent": round(spent, 6), "reserved": round(reserved, 6),
                "left": round(cap - spent - reserved, 6)}

    def status(self) -> dict:
        with self._locked() as f:
            return self._tally(f.read())

    def reserve(self, usd: float, what: str) -> str:
        with self._locked() as f:
            state = self._tally(f.read())
            if usd > state["left"]:
                raise BudgetExhausted(f"{self.path}: the next call may cost up to ${usd:.4f}, and "
                                      f"${max(state['left'], 0):.4f} of ${state['cap']:.2f} is left")
            rid = uuid.uuid4().hex[:12]
            self._append(f, {"op": "reserve", "id": rid, "usd": round(usd, 6), "what": what})
            return rid

    def settle(self, rid: str, usd: float) -> None:
        with self._locked() as f:
            self._append(f, {"op": "settle", "id": rid, "usd": round(max(usd, 0.0), 6)})


class Budget:
    """The ledgers a run draws on: a reservation must fit in all of them."""

    def __init__(self, ledgers: list[Ledger]) -> None:
        self.ledgers = ledgers

    def reserve(self, usd: float, what: str) -> list[tuple[Ledger, str]]:
        held: list[tuple[Ledger, str]] = []
        try:
            for ledger in self.ledgers:
                held.append((ledger, ledger.reserve(usd, what)))
        except BudgetExhausted:
            for ledger, rid in held:
                ledger.settle(rid, 0.0)
            raise
        return held

    @staticmethod
    def settle(held: list[tuple[Ledger, str]], usd: float) -> None:
        for ledger, rid in held:
            ledger.settle(rid, usd)

    def status(self) -> list[dict]:
        return [{"ledger": str(ledger.path), **ledger.status()} for ledger in self.ledgers]

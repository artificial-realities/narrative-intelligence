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

import json
import math
import os
import uuid
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from engine.interface import Halt
from lab.durable import locked
from lab.record import redact


class BudgetExhausted(Halt):
    """The next call's worst case does not fit in a ledger's cap."""


def _validate_amount(usd: float) -> None:
    if isinstance(usd, bool) or not math.isfinite(usd) or usd < 0:
        raise ValueError("USD amount must be finite and nonnegative")


class Ledger:
    def __init__(self, path: Path | str, cap_usd: float | None = None, note: str = "") -> None:
        """Open the ledger at `path`, or create it with `cap_usd` (a new ledger
        needs one). Passing a cap always means create."""
        self.path = Path(path)
        self._seen = None  # (file identity, bytes read, cap, open reservations, spent)
        if cap_usd is None:
            if not self.path.is_file():
                raise ValueError(f"no ledger at {self.path}")
            self.status()
            return
        _validate_amount(cap_usd)
        with locked(self.path) as f:
            if f.read(1):
                raise ValueError(f"ledger already exists at {self.path}")
            self._append(f, {"op": "open", "cap": float(cap_usd), "note": redact(note)})

    @staticmethod
    def _append(f, record: dict) -> None:
        record = {**record, "t": datetime.now().astimezone().isoformat(timespec="seconds")}
        f.seek(0, os.SEEK_END)
        f.write(json.dumps(record) + "\n")
        f.flush()
        os.fsync(f.fileno())

    def _tally(self, f, *, settling: str | None = None) -> dict:
        """The ledger's state, from the locked file `f`. A ledger is only
        appended to, so this reads only the lines added since this object
        last read it (a long run's ledger grows to many thousands of lines,
        and every call reads it twice); a replaced or shortened file is read
        again from the start."""
        fd = f.fileno()
        st = os.fstat(fd)
        ident = (st.st_dev, st.st_ino)
        seen = self._seen
        if seen is None or seen[0] != ident or st.st_size < seen[1]:
            seen = (ident, 0, None, {}, Decimal(0))
        _, offset, cap, held, spent = seen
        held = dict(held)
        # Skipping a torn line could erase a reservation or join it to the
        # next one. Preserve the ledger for reconciliation and refuse calls.
        try:
            text = os.pread(fd, st.st_size - offset, offset).decode("utf-8")
            if (text or cap is None) and not text.endswith("\n"):
                raise ValueError
            lines = text.splitlines()
            if cap is None:
                opened = json.loads(lines.pop(0))
                if opened["op"] != "open":
                    raise ValueError
                _validate_amount(opened["cap"])
                cap = Decimal(str(opened["cap"]))
            for line in lines:
                r = json.loads(line)
                if r["op"] == "raise":
                    _validate_amount(r["cap"])
                    cap = Decimal(str(r["cap"]))
                    continue
                _validate_amount(r["usd"])
                amount = Decimal(str(r["usd"]))
                if r["op"] == "reserve" and r["id"] not in held:
                    held[r["id"]] = amount
                elif r["op"] == "settle":
                    del held[r["id"]]
                    spent += amount
                else:
                    raise ValueError
        except (ValueError, KeyError, TypeError, OverflowError, UnicodeDecodeError):
            raise ValueError(f"damaged ledger at {self.path}; reconcile before spending") from None
        self._seen = (ident, st.st_size, cap, held, spent)
        if settling is not None and settling not in held:
            raise ValueError("unknown or already settled reservation")
        reserved = sum(held.values())
        return {"cap": float(cap), "spent": float(spent), "reserved": float(reserved),
                "left": float(cap - spent - reserved)}

    def status(self) -> dict:
        with locked(self.path) as f:
            return self._tally(f)

    def raise_cap(self, cap_usd: float) -> None:
        """Raise the cap, on the owner's word. What was spent and reserved
        stays counted, and the old cap stays in the file. A process running
        older code refuses a ledger with this record."""
        _validate_amount(cap_usd)
        with locked(self.path) as f:
            cap = self._tally(f)["cap"]
            if cap_usd <= cap:
                raise ValueError(f"the cap is ${cap:.2f}; it can only be raised")
            self._append(f, {"op": "raise", "cap": float(cap_usd)})

    def reserve(self, usd: float, what: str) -> str:
        _validate_amount(usd)
        with locked(self.path) as f:
            state = self._tally(f)
            if usd > state["left"]:
                raise BudgetExhausted(f"{self.path}: the next call may cost up to ${usd:.4f}, and "
                                      f"${max(state['left'], 0):.4f} of ${state['cap']:.2f} is left")
            rid = uuid.uuid4().hex
            self._append(f, {"op": "reserve", "id": rid, "usd": usd, "what": redact(what)})
            return rid

    def settle(self, rid: str, usd: float) -> None:
        _validate_amount(usd)
        with locked(self.path) as f:
            self._tally(f, settling=rid)
            self._append(f, {"op": "settle", "id": rid, "usd": usd})


class Budget:
    """The ledgers a run draws on: a reservation must fit in all of them."""

    def __init__(self, ledgers: list[Ledger]) -> None:
        self.ledgers = ledgers

    def reserve(self, usd: float, what: str) -> list[tuple[Ledger, str]]:
        held: list[tuple[Ledger, str]] = []
        try:
            for ledger in self.ledgers:
                held.append((ledger, ledger.reserve(usd, what)))
        except (BudgetExhausted, ValueError):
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

"""The cap holds under parallel callers, threads and processes alike."""

from __future__ import annotations

import multiprocessing
from concurrent.futures import ThreadPoolExecutor

import pytest

from lab.budget import Budget, BudgetExhausted, Ledger


def _grab(path: str, usd: float, tries: int) -> int:
    ledger, got = Ledger(path), 0
    for _ in range(tries):
        try:
            ledger.settle(ledger.reserve(usd, "x"), usd)
            got += 1
        except BudgetExhausted:
            pass
    return got


def test_threads_never_exceed_cap(tmp_path):
    path = tmp_path / "l.jsonl"
    Ledger(path, 2.0)
    with ThreadPoolExecutor(16) as pool:
        got = sum(pool.map(lambda _: _grab(str(path), 0.3, 5), range(16)))
    assert got == 6
    status = Ledger(path).status()
    assert status["spent"] <= 2.0 and status["reserved"] == 0


def test_processes_never_exceed_cap(tmp_path):
    path = tmp_path / "l.jsonl"
    Ledger(path, 1.0)
    with multiprocessing.get_context("fork").Pool(6) as pool:
        got = sum(pool.starmap(_grab, [(str(path), 0.25, 10)] * 6))
    assert got == 4
    assert Ledger(path).status()["spent"] == pytest.approx(1.0)


def test_unsettled_reservation_stays_counted(tmp_path):
    ledger = Ledger(tmp_path / "l.jsonl", 1.0)
    ledger.reserve(0.6, "crashed mid-call")
    with pytest.raises(BudgetExhausted):
        ledger.reserve(0.6, "next")
    assert Ledger(tmp_path / "l.jsonl").status()["left"] == pytest.approx(0.4)


def test_failed_reservation_releases_the_others(tmp_path):
    roomy, tight = Ledger(tmp_path / "a.jsonl", 10.0), Ledger(tmp_path / "b.jsonl", 0.1)
    with pytest.raises(BudgetExhausted):
        Budget([roomy, tight]).reserve(0.5, "x")
    assert roomy.status() == {"cap": 10.0, "spent": 0.0, "reserved": 0.0, "left": 10.0}


def test_new_ledger_needs_a_cap(tmp_path):
    with pytest.raises(ValueError):
        Ledger(tmp_path / "none.jsonl")

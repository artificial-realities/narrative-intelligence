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


def test_torn_line_blocks_new_spending(tmp_path):
    path = tmp_path / "ledger"
    ledger = Ledger(path, 1)
    with path.open("ab") as f:
        f.write(b'{"op":')
    before = path.read_bytes()
    with pytest.raises(ValueError, match="damaged ledger"):
        ledger.reserve(0.75, "next")
    assert path.read_bytes() == before


def test_sub_microdollar_charges_accumulate(tmp_path):
    ledger = Ledger(tmp_path / "ledger", 1e-6)
    for _ in range(2):
        ledger.settle(ledger.reserve(4e-7, "tiny"), 4e-7)
    with pytest.raises(BudgetExhausted):
        ledger.reserve(4e-7, "third")


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -1])
def test_invalid_amounts_fail_closed(tmp_path, bad):
    path = tmp_path / "ledger"
    with pytest.raises(ValueError):
        Ledger(path, bad)
    ledger = Ledger(path, 1)
    with pytest.raises(ValueError):
        ledger.reserve(bad, "bad")
    with pytest.raises(ValueError):
        ledger.settle(ledger.reserve(1, "held"), bad)
    assert ledger.status()["reserved"] == 1


def test_concurrent_creators_cannot_share_a_name_by_accident(tmp_path):
    path = tmp_path / "ledger"

    def create(cap):
        try:
            Ledger(path, cap)
            return cap
        except ValueError:
            return None

    with ThreadPoolExecutor(8) as pool:
        winners = [x for x in pool.map(create, range(1, 9)) if x]
    assert winners == [Ledger(path).status()["cap"]]


def test_settlement_cannot_be_repeated(tmp_path):
    ledger = Ledger(tmp_path / "ledger", 1)
    rid = ledger.reserve(1, "first")
    ledger.settle(rid, 0.2)
    with pytest.raises(ValueError):
        ledger.settle(rid, 0.2)
    assert ledger.status()["spent"] == 0.2


def test_reads_only_what_was_appended_and_still_sees_others(tmp_path):
    path = tmp_path / "ledger"
    mine, theirs = Ledger(path, 1.0), Ledger(path)
    mine.settle(mine.reserve(0.25, "a"), 0.25)
    theirs.settle(theirs.reserve(0.5, "b"), 0.5)  # another process's spending
    assert mine.status()["spent"] == pytest.approx(0.75)
    with pytest.raises(BudgetExhausted):
        mine.reserve(0.3, "c")
    with path.open("ab") as f:  # a torn line after a good read still blocks spending
        f.write(b'{"op":')
    with pytest.raises(ValueError, match="damaged ledger"):
        mine.reserve(0.1, "d")


def test_a_replaced_ledger_is_read_again(tmp_path):
    path = tmp_path / "ledger"
    ledger = Ledger(path, 1.0)
    ledger.settle(ledger.reserve(0.9, "a"), 0.9)
    path.unlink()
    Ledger(path, 5.0)
    assert ledger.status() == {"cap": 5.0, "spent": 0.0, "reserved": 0.0, "left": 5.0}


def test_a_raised_cap_counts_for_every_reader_and_keeps_what_was_spent(tmp_path):
    ledger = Ledger(tmp_path / "l.jsonl", 1.0)
    other = Ledger(tmp_path / "l.jsonl")
    ledger.settle(ledger.reserve(0.9, "a"), 0.9)
    with pytest.raises(BudgetExhausted):
        other.reserve(0.5, "b")
    ledger.raise_cap(2.0)
    other.reserve(0.5, "b")
    assert Ledger(tmp_path / "l.jsonl").status() == pytest.approx(
        {"cap": 2.0, "spent": 0.9, "reserved": 0.5, "left": 0.6})
    with pytest.raises(ValueError, match="only be raised"):
        ledger.raise_cap(2.0)

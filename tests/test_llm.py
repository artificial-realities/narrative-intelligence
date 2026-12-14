"""The client: worst-case reservations, retries and their charges, records,
redaction."""

from __future__ import annotations

import asyncio
import json

import pytest
from pydantic import BaseModel

from lab.budget import Budget, BudgetExhausted, Ledger
from lab.config import Price, RoleModel
from lab.durable import read_jsonl
from lab.llm import Client, TransportError, cost, worst_case
from lab.record import Recorder, new_run_dir

from conftest import PRICE, FakeTransport


class Out(BaseModel):
    answer: str


def make(runs, transport, cap=1.0, retries=2):
    folder = new_run_dir("t")
    recorder = Recorder(folder)
    ledger = Ledger(folder / "budget.jsonl", cap)
    client = Client(roles={"r": RoleModel(model="m", why="t", max_output_tokens=1000, retries=retries)},
                    prices={"m": Price(**PRICE)}, budget=Budget([ledger]), recorder=recorder, transport=transport)
    return client, ledger, folder


class Answering(FakeTransport):
    async def __call__(self, model, messages, schema, role):
        self.calls.append((model, messages))
        if self.fail:
            raise self.fail.pop(0)
        return {"text": json.dumps({"answer": "yes"}), "finish_reason": "stop", "refusal": "",
                "usage": {"input": 500, "cached": 0, "output": 200, "reasoning": 0}}


MESSAGES = [{"role": "user", "content": "hello"}]


def test_retries_are_each_reserved_charged_and_recorded(runs):
    t = Answering([TransportError("timeout", "slow"), TransportError("throttled", "429 slow down", 429)])
    client, ledger, folder = make(runs, t)
    reply = asyncio.run(client.call("r", MESSAGES, Out))
    assert reply.parsed == {"answer": "yes"}
    calls = read_jsonl(folder / "calls.jsonl")
    assert [c["final"] for c in calls] == [False, False, True]
    assert calls[0]["cost_usd"] == calls[0]["reserved_usd"] > 0      # a timeout may have been billed
    assert calls[1]["cost_usd"] == 0                                  # a throttled request was not
    assert calls[2]["cost_usd"] == pytest.approx((500 * 1 + 200 * 10) / 1e6)
    assert ledger.status()["spent"] == pytest.approx(sum(c["cost_usd"] for c in calls), abs=1e-6)


def test_rejected_is_not_retried_or_charged(runs):
    client, ledger, folder = make(runs, Answering([TransportError("rejected", "400 bad schema", 400)]))
    reply = asyncio.run(client.call("r", MESSAGES, Out))
    assert reply.parsed is None and "400" in reply.error
    assert len(read_jsonl(folder / "calls.jsonl")) == 1 and ledger.status()["spent"] == 0


def test_no_call_without_room_for_its_worst_case(runs):
    t = Answering()
    client, ledger, _ = make(runs, t, cap=0.005)   # worst case: 1000 output tokens at $10/M = $0.01
    with pytest.raises(BudgetExhausted):
        asyncio.run(client.call("r", MESSAGES, Out))
    assert t.calls == []


def test_parallel_calls_stay_under_cap(runs):
    client, ledger, _ = make(runs, Answering(), cap=0.05)

    async def many():
        return await asyncio.gather(*(client.call("r", MESSAGES, Out, key=str(i)) for i in range(20)),
                                    return_exceptions=True)
    results = asyncio.run(many())
    assert any(isinstance(r, BudgetExhausted) for r in results)
    assert ledger.status()["spent"] <= 0.05


def test_worst_case_bounds_the_cost():
    role, price = RoleModel(model="m", why="t", max_output_tokens=1000), Price(**PRICE)
    messages = [{"role": "user", "content": "naïve text " * 500}]
    bound = worst_case(role, price, messages, None)
    tokens_at_most = len(messages[0]["content"].encode())
    assert bound >= cost(price, {"input": tokens_at_most, "cached": 0, "output": 1000})


def test_keys_never_reach_the_disk(runs):
    key = "sk-test-0123456789abcdefghijklmnop"
    client, _, folder = make(runs, Answering([TransportError("rejected", f"401 bad key {key}", 401)]))
    asyncio.run(client.call("r", [{"role": "user", "content": f"my key is {key} and sk-proj-AAAABBBBCCCCDDDDEEEE"}]))
    for path in folder.rglob("*"):
        if path.is_file():
            text = path.read_text(errors="replace")
            assert key not in text and "sk-proj-AAAA" not in text


def test_cache_reads_and_writes_are_priced_apart():
    price = Price(**{**PRICE, "cache_write": 1.25})
    usage = {"input": 1000, "cached": 300, "cache_write": 500, "output": 100}
    assert cost(price, usage) == pytest.approx((200 * 1 + 300 * 0.1 + 500 * 1.25 + 100 * 10) / 1e6)


def test_extra_cannot_replace_priced_request(runs):
    from engine.interface import Halt

    transport = Answering()
    client, _, _ = make(runs, transport)
    client.roles["r"].extra = {"max_completion_tokens": 100000}
    with pytest.raises(Halt):
        asyncio.run(client.call("r", MESSAGES))
    assert not transport.calls


def test_reports_keep_small_charges_in_step_with_ledger(runs):
    from lab.checks import check

    async def tiny(*args):
        return {"text": "ok", "usage": {"input": 4, "cached": 4, "output": 0}}

    client, ledger, folder = make(runs, tiny)
    for _ in range(10):
        asyncio.run(client.call("r", MESSAGES))
    total = pytest.approx(4e-6)
    assert ledger.status()["spent"] == total
    assert client.totals["r"]["usd"] == total
    assert check(folder)["per step"]["usd (max)"] == total

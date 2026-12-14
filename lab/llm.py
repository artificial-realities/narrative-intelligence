"""The one way the lab calls a model: recorded, priced, held to a budget,
and replayable.

`Client.call` is what an engine version sees as `ctx.llm`. For a live call
it reserves the worst case in the run's ledgers (`budget.py`), sends the
request, settles the reservation at what the call cost, and records the
attempt in `calls.jsonl`: the messages, the schema, the model and its
settings, the reply, the tokens, the cost and the time. Failed attempts are
recorded too. The transport retries a call that timed out, could not
connect, was throttled or met a server error, each attempt reserved and
recorded on its own; the SDK's own retries are off so none goes unseen.

In a **replay** the client serves the replies a recorded run got, by call
key (`<step>/<role>/<n>`, or `<step>/<role>/<key>` when the engine names
its calls), and records whether each prompt is still the one that was sent
(`prompt_matches`): the first mismatch is where the replay diverged. A
call the recording does not have stops the run. A **fork** replays up to a
step and calls live from there.

A **scripted** role (`RunConfig.scripted`) gets the experimenter's replies
in order instead of a model's, recorded like any call at no cost, with
`scripted` set and the model `scripted`. A replay serves them from the
recording too, so a fork goes on with the next one.

Worst case of a call: every message byte as a token (no token is shorter
than a byte), the schema twice over, at the highest configured input price, plus
`max_output_tokens` at the output price. A call that timed out, lost its
connection or met a server error may still have been billed, so it is
charged its full reservation; a request the API rejected (4xx, throttling
included) is charged nothing.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Awaitable, Callable

from engine.interface import Halt, Reply
from lab.budget import Budget
from lab.config import Price, RoleModel
from lab.durable import read_jsonl
from lab.record import Recorder, now


class ReplayExhausted(Halt):
    """The engine asked for a call the recording does not have."""


class TransportError(Exception):
    """A call that got no reply. `kind` decides retry and charge:
    timeout, connection, server (retried; charged the reservation),
    throttled (retried; charged nothing), rejected (not retried; nothing)."""

    def __init__(self, kind: str, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.kind, self.status = kind, status


async def backoff(attempt: int) -> None:
    await asyncio.sleep(min(2 ** attempt, 30))


RETRIED = {"timeout", "connection", "server", "throttled"}
CHARGED = {"timeout", "connection", "server"}

# What a transport returns: text, finish_reason, refusal, usage
# {input, cached, cache_write, output, reasoning}, served_model, id, usage_raw.
# `input` counts every prompt token, cached and cache-written ones included.
Transport = Callable[[str, list[dict], dict | None, RoleModel], Awaitable[dict]]


def schema_json(schema: type | None) -> dict | None:
    if schema is None:
        return None
    # Private SDK helper, but the exact transform the SDK's own `parse()` uses.
    from openai.lib._pydantic import to_strict_json_schema
    return to_strict_json_schema(schema)


def prompt_sha(model: str, messages: list[dict], schema: dict | None) -> str:
    blob = json.dumps({"model": model, "messages": messages, "schema": schema}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:20]


def worst_case(role: RoleModel, price: Price, messages: list[dict], schema: dict | None) -> float:
    tokens = sum(len(str(m.get("content", "")).encode("utf-8")) + 16 for m in messages) + 64
    if schema is not None:
        tokens += 2 * len(json.dumps(schema).encode("utf-8"))
    input_price = max(price.input, price.cached_input or 0, price.cache_write or 0)
    return (tokens * input_price + role.max_output_tokens * price.output) / 1e6


def cost(price: Price, usage: dict) -> float:
    cached, written = usage.get("cached", 0) or 0, usage.get("cache_write", 0) or 0
    fresh = max((usage.get("input", 0) or 0) - cached - written, 0)
    cached_price = price.cached_input if price.cached_input is not None else price.input
    write_price = price.cache_write if price.cache_write is not None else price.input
    return (fresh * price.input + cached * cached_price + written * write_price
            + (usage.get("output", 0) or 0) * price.output) / 1e6


def reply_of(text: str, finish: str, refusal: str, schema: dict | None) -> Reply:
    """The engine's view of a model's answer: the same for a live call and a replayed one."""
    if refusal:
        return Reply(text=text, error=f"the model refused: {refusal[:300]}")
    if finish == "length":
        return Reply(text=text, error="the reply was cut off at max_output_tokens")
    if schema is None:
        return Reply(text=text)
    try:
        parsed = json.loads(text)
    except ValueError:
        return Reply(text=text, error="the reply is not JSON")
    if not isinstance(parsed, dict):
        return Reply(text=text, error="the reply is not a JSON object")
    return Reply(text=text, parsed=parsed)


def openai_transport() -> Transport:
    """OpenAI's Chat Completions API with strict structured outputs. The
    client is made on the first call, so a replay never needs a key."""
    holder: dict[str, Any] = {}

    async def send(model: str, messages: list[dict], schema: dict | None, role: RoleModel) -> dict:
        import openai

        if "client" not in holder:
            if not os.getenv("OPENAI_API_KEY", "").strip():
                raise TransportError("rejected", "OPENAI_API_KEY is not set (put it in .env)")
            holder["client"] = openai.AsyncOpenAI(max_retries=0)
        kwargs: dict[str, Any] = {"model": model, "messages": messages,
                                  "max_completion_tokens": role.max_output_tokens}
        if role.reasoning_effort:
            kwargs["reasoning_effort"] = role.reasoning_effort
        if schema is not None:
            kwargs["response_format"] = {"type": "json_schema",
                                         "json_schema": {"name": "reply", "strict": True, "schema": schema}}
        if role.extra:
            kwargs["extra_body"] = role.extra
        try:
            resp = await holder["client"].with_options(timeout=role.timeout_s).chat.completions.create(**kwargs)
        except openai.APITimeoutError as exc:
            raise TransportError("timeout", f"no answer within {role.timeout_s:g} s") from exc
        except openai.APIConnectionError as exc:
            raise TransportError("connection", "could not reach the API") from exc
        except openai.APIStatusError as exc:
            status = exc.status_code
            code = getattr(exc, "code", None) or ""
            kind = ("rejected" if status == 429 and code == "insufficient_quota" else "throttled" if status == 429
                    else "server" if status >= 500 or status in (408, 409) else "rejected")
            raise TransportError(kind, f"{status} {str(exc.message)[:300]}", status) from exc
        choice = resp.choices[0]
        usage = {}
        if resp.usage is not None:
            details = getattr(resp.usage, "completion_tokens_details", None)
            prompt_details = getattr(resp.usage, "prompt_tokens_details", None)
            usage = {"input": resp.usage.prompt_tokens, "output": resp.usage.completion_tokens,
                     "cached": getattr(prompt_details, "cached_tokens", 0) or 0,
                     "cache_write": getattr(prompt_details, "cache_write_tokens", 0) or 0,
                     "reasoning": getattr(details, "reasoning_tokens", 0) or 0}
        return {"text": choice.message.content or "", "finish_reason": choice.finish_reason or "",
                "refusal": getattr(choice.message, "refusal", None) or "", "usage": usage,
                "served_model": resp.model, "id": resp.id,
                "usage_raw": resp.usage.model_dump() if resp.usage is not None else None}

    return send


@dataclass
class Recording:
    """The calls of a recorded run, by key, for a replay."""

    run: Path
    calls: dict[str, dict] = field(default_factory=dict)

    @classmethod
    def load(cls, run: Path) -> "Recording":
        calls = {r["key"]: r for r in read_jsonl(run / "calls.jsonl") if r.get("final")}
        return cls(run=run, calls=calls)


class Client:
    def __init__(self, *, roles: dict[str, RoleModel], prices: dict[str, Price], budget: Budget | None,
                 recorder: Recorder, transport: Transport | None = None, replay: Recording | None = None,
                 live_from: int | None = None, scripted: dict[str, list[Any]] | None = None) -> None:
        self.roles, self.prices, self.budget, self.recorder = roles, prices, budget, recorder
        self.scripted = {r: [x if isinstance(x, str) else json.dumps(x, ensure_ascii=False) for x in replies]
                         for r, replies in (scripted or {}).items()}
        self._served: dict[str, int] = {}
        self.transport = transport or openai_transport()
        self.replay, self.live_from = replay, live_from
        self._counts: dict[tuple[int, str], int] = {}
        self.totals: dict[str, dict] = {}
        self.divergence: dict | None = None
        self._schemas: dict[str, str] = {}
        self._unpriced: set[str] = set()

    def _key(self, step: int, role: str, key: str) -> str:
        if key:
            return f"{step}/{role}/{key}"
        n = self._counts[(step, role)] = self._counts.get((step, role), 0) + 1
        return f"{step}/{role}/{n}"

    def _tally(self, role: str, model: str, usage: dict, usd: float, live: bool) -> None:
        t = self.totals.setdefault(role, {"model": model, "calls": 0, "replayed": 0, "input": 0, "cached": 0,
                                          "cache_write": 0,
                                          "output": 0, "reasoning": 0, "usd": 0.0})
        t["calls" if live else "replayed"] += 1
        for k in ("input", "cached", "cache_write", "output", "reasoning"):
            t[k] += usage.get(k, 0) or 0
        t["usd"] += usd

    def _schema_ref(self, schema: dict | None) -> str | None:
        if schema is None:
            return None
        text = json.dumps(schema, sort_keys=True)
        if text not in self._schemas:
            self._schemas[text] = self.recorder.blob(text)
        return self._schemas[text]

    async def call(self, role: str, messages: list[dict], schema: type | None = None, *, key: str = "") -> Reply:
        scripted = role in self.scripted
        if role not in self.roles and not scripted:
            raise ValueError(f"no model configured for role {role!r}")
        model = "scripted" if scripted else self.roles[role].model
        step = self.recorder.step
        call_key = self._key(step, role, key)
        sj = schema_json(schema)
        sha = prompt_sha(model, messages, sj)
        base = {"key": call_key, "step": step, "role": role, "model": model,
                "settings": {} if scripted else self.roles[role].model_dump(exclude={"why", "model"}),
                "schema": schema.__name__ if schema is not None else None, "schema_blob": self._schema_ref(sj),
                "prompt_sha": sha, "messages": messages}
        if scripted:
            # Replayed or not, a scripted call uses up the next reply.
            n = self._served[role] = self._served.get(role, 0) + 1

        if self.replay is not None and (self.live_from is None or step < self.live_from):
            rec = self.replay.calls.get(call_key)
            if rec is None:
                raise ReplayExhausted(f"the recording has no call {call_key}: the replay diverged from it")
            matches = rec.get("prompt_sha") == sha
            if not matches and self.divergence is None:
                self.divergence = {"key": call_key, "step": step, "recorded_call": rec.get("n")}
                self.recorder.event("replay_diverged", key=call_key, recorded_call=rec.get("n"))
            r = rec.get("reply") or {}
            reply = (reply_of(r.get("text", ""), r.get("finish_reason", ""), r.get("refusal", ""), sj) if r
                     else Reply(error=rec.get("error", "")))
            self.recorder.call({**base, "attempt": 1, "final": True, "t": now(), "seconds": 0.0,
                                "replayed_from": {"run": self.replay.run.name, "call": rec.get("n")},
                                "prompt_matches": matches, "reply": r, "usage": rec.get("usage", {}),
                                "cost_usd": 0.0, "error": rec.get("error", "")})
            self._tally(role, model, rec.get("usage", {}), 0.0, live=False)
            return reply

        if scripted:
            if n > len(self.scripted[role]):
                raise Halt(f"the scripted replies for {role} ran out after {n - 1}")
            text = self.scripted[role][n - 1]
            self.recorder.call({**base, "attempt": 1, "final": True, "t": now(), "seconds": 0.0, "scripted": n,
                                "reply": {"text": text, "finish_reason": "stop", "refusal": ""}, "usage": {},
                                "cost_usd": 0.0, "error": ""})
            self._tally(role, model, {}, 0.0, live=True)
            return reply_of(text, "stop", "", sj)

        cfg = self.roles[role]
        if self.budget is None:
            raise Halt("a live call needs a budget")
        # Extra body fields can replace the priced request at the SDK boundary.
        if set(cfg.extra) - {"temperature", "top_p", "seed", "presence_penalty", "frequency_penalty"}:
            raise Halt("unpriced or unsupported role.extra fields; check the reservation before extending it")
        price = self.prices[cfg.model]
        attempts = cfg.retries + 1
        for attempt in range(1, attempts + 1):
            reserve = worst_case(cfg, price, messages, sj)
            held = self.budget.reserve(reserve, call_key)
            started, t = time.monotonic(), now()
            try:
                out = await self.transport(cfg.model, messages, sj, cfg)
            except TransportError as exc:
                charge = reserve if exc.kind in CHARGED else 0.0
                self.budget.settle(held, charge)
                final = exc.kind not in RETRIED or attempt == attempts
                error = f"{exc.kind}: {exc}"
                if final:
                    error = f"the call failed after {attempt} attempt(s): {error}"
                self.recorder.call({**base, "attempt": attempt, "final": final, "t": t,
                                    "seconds": round(time.monotonic() - started, 3), "reply": {}, "usage": {},
                                    "reserved_usd": reserve, "cost_usd": charge,
                                    "cost_basis": "reservation" if charge else "none", "error": error})
                self._tally(role, cfg.model, {}, charge, live=True)
                if final:
                    return Reply(error=error)
                await backoff(attempt)
                continue
            except BaseException as exc:
                # Cancelled or interrupted mid-call: it may have been billed.
                self.budget.settle(held, reserve)
                self._tally(role, cfg.model, {}, reserve, live=True)
                self.recorder.call({**base, "attempt": attempt, "final": False, "t": t,
                                    "seconds": round(time.monotonic() - started, 3), "reply": {}, "usage": {},
                                    "reserved_usd": reserve, "cost_usd": reserve, "cost_basis": "reservation",
                                    "interrupted": True, "error": type(exc).__name__})
                raise
            usage = out.get("usage") or {}
            usd = cost(price, usage) if usage else reserve
            if usage.get("cache_write") and price.cache_write is None and cfg.model not in self._unpriced:
                self._unpriced.add(cfg.model)
                self.recorder.event("unpriced_cache_writes", model=cfg.model)
            self.budget.settle(held, usd)
            if usd > reserve:
                self.recorder.event("over_reservation", key=call_key, reserved=reserve, cost=usd)
            reply = reply_of(out.get("text", ""), out.get("finish_reason", ""), out.get("refusal", ""), sj)
            self.recorder.call({**base, "attempt": attempt, "final": True, "t": t,
                                "seconds": round(time.monotonic() - started, 3),
                                "reply": {k: out.get(k, "") for k in ("text", "finish_reason", "refusal",
                                                                     "served_model", "id")},
                                "usage": usage, "usage_raw": out.get("usage_raw"),
                                "reserved_usd": reserve, "cost_usd": usd,
                                "cost_basis": "usage" if usage else "reservation", "error": reply.error})
            self._tally(role, cfg.model, usage, usd, live=True)
            return reply
        raise AssertionError("unreachable")

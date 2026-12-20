"""The one way Generative Agents' code reaches a model here: recorded,
priced and held to a hard cap.

Their `gpt_structure.py` called OpenAI in four places (legacy completions
for text-davinci-002/003, chat for gpt-3.5-turbo, a single chat request
in plan.py, and embeddings for text-embedding-ada-002). Each now calls
`complete`, `chat` or `embed` here. Each call is reserved at its worst
case in every ledger before it is sent, settled at its cost after, and
written to `calls.jsonl` in the run folder: the step, game time, persona
and the function of theirs that asked, the prompt, the reply, the
tokens and the cost. Embedding vectors go to `embeddings.jsonl`.

Their code wraps model calls in bare `except:` clauses that would
swallow any exception, so a call that would break the cap does not
raise: it records why and ends the process (`os._exit`). State is saved
by the runner at checkpoints only.

`event()` writes what their code does around a call (a reply rejected by
a validator, a fail-safe returned in its place) to `events.jsonl`.

Calls may come from several threads at once (lab/ga/parallel.py): the
counters and files are shared under one lock, and the ledgers lock their
own files.

A call can also be made ahead of time. A persona with `ahead` set (a copy
thinking about its next action, lab/ga/parallel.py) has its replies kept
in that dict, by prompt, next to being recorded with `"ahead": true`.
When the persona itself sends the same prompt, the kept reply is handed
over instead of a new call; events.jsonl says `ahead_used` and which call
it was. A prompt that was not foreseen is sent as usual, so this changes
when calls are made and never what is asked.

A text is embedded once per run: the model gives the same vector.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

import numpy as np

STATE: dict = {"step": None, "game_time": None, "n": 0, "events": 0, "totals": {}}
STOPPED_EXIT = 3
_LOCK = threading.RLock()


def configure(run_dir: Path, config: dict, ledgers: list) -> None:
    """`config` is the run config's `models` and `prices`; `ledgers` are
    lab.budget.Ledger objects (the run's own and the shared one)."""
    import openai

    if not os.getenv("OPENAI_API_KEY", "").strip():
        raise SystemExit("OPENAI_API_KEY is not set (put it in .env)")
    STATE.update(run_dir=Path(run_dir), models=config["models"], prices=config["prices"], ledgers=ledgers,
                 variants=config.get("variants", {}),
                 client=openai.OpenAI(max_retries=0),
                 embedded={}, ahead={"made": 0, "used": 0},
                 calls=open(Path(run_dir) / "calls.jsonl", "a", encoding="utf-8"),
                 events=open(Path(run_dir) / "events.jsonl", "a", encoding="utf-8"),
                 vectors=open(Path(run_dir) / "embeddings.jsonl", "a", encoding="utf-8"))


def set_step(step: int, game_time: str) -> None:
    STATE["step"], STATE["game_time"] = step, game_time


def _mind():
    """The persona whose mind is asking, or None."""
    f = sys._getframe(2)
    while f is not None:
        p = f.f_locals.get("persona")
        if p is not None and hasattr(p, "scratch"):
            return p
        f = f.f_back
    return None


def _kept(kind: str, prompt: str, max_tokens: int) -> str | None:
    """The reply to this call made ahead of time, if there is one. Each is
    used once, in the order made: a retry after a rejected reply gets the
    next reply, not the same one."""
    mind = _mind()
    replies = getattr(mind, "foreseen", None)
    if not replies or getattr(mind, "ahead", None) is not None:
        return None
    with _LOCK:
        kept = replies.get((kind, prompt, max_tokens))
        n, text = kept.pop(0) if kept else (None, None)
        if n is not None:
            STATE["ahead"]["used"] += 1
    if n is not None:
        event("ahead_used", made=n)
    return text


def _keep(kind: str, prompt: str, max_tokens: int, n: int, text: str) -> None:
    ahead = getattr(_mind(), "ahead", None)
    if ahead is not None:
        with _LOCK:
            ahead.setdefault((kind, prompt, max_tokens), []).append((n, text))
            STATE["ahead"]["made"] += 1


def _who() -> tuple[str, str]:
    """The function of theirs that asked (a run_gpt_prompt_* function, or
    the cognitive-module function for embeddings and plan.py's chat
    requests) and the persona whose mind it is."""
    caller, persona = "", ""
    f = sys._getframe(2)
    skip = {"safe_generate_response", "ChatGPT_safe_generate_response", "ChatGPT_safe_generate_response_OLD",
            "GPT4_safe_generate_response", "GPT_request", "ChatGPT_request", "GPT4_request",
            "ChatGPT_single_request", "get_embedding", "_who", "complete", "chat", "embed"}
    while f is not None:
        name = f.f_code.co_name
        if not caller and name not in skip and not name.startswith("__"):
            caller = name
        p = f.f_locals.get("persona")
        if not persona and p is not None and hasattr(p, "scratch"):
            persona = getattr(p.scratch, "name", "") or ""
        if caller and persona:
            break
        f = f.f_back
    return caller, persona


def _write(handle, record: dict) -> None:
    line = json.dumps(record, ensure_ascii=False) + "\n"
    with _LOCK:
        handle.write(line)
        handle.flush()


def event(kind: str, **fields) -> None:
    if "events" not in STATE:
        return
    caller, persona = _who()
    with _LOCK:
        STATE["events_n"] = STATE.get("events_n", 0) + 1
    _write(STATE["events"], {"event": kind, "step": STATE["step"], "game_time": STATE["game_time"],
                             "caller": fields.pop("caller", caller), "persona": persona, "call": STATE["n"],
                             **{k: (v if isinstance(v, (str, int, float, bool, type(None), list, dict)) else repr(v))
                                for k, v in fields.items()}})


def _stop(reason: str) -> None:
    _write(STATE["events"], {"event": "hard_stop", "step": STATE["step"], "reason": reason})
    for h in ("calls", "events", "vectors"):
        STATE[h].flush()
    print(f"[ga_hook] hard stop: {reason}", file=sys.__stderr__, flush=True)
    os._exit(STOPPED_EXIT)


def _price(model: str) -> dict:
    return STATE["prices"][model]


def _cost(model: str, usage: dict) -> float:
    p = _price(model)
    cached, written = usage.get("cached", 0), usage.get("cache_write", 0)
    fresh = max(usage.get("input", 0) - cached - written, 0)
    return (fresh * p["input"] + cached * p.get("cached_input", p["input"])
            + written * p.get("cache_write", p["input"]) + usage.get("output", 0) * p.get("output", 0)) / 1e6


def _worst(model: str, text: str, max_out: int) -> float:
    p = _price(model)
    tokens = len(text.encode("utf-8")) + 64
    top = max(p["input"], p.get("cached_input", 0), p.get("cache_write", 0))
    return (tokens * top + max_out * p.get("output", 0)) / 1e6


def _reserve(usd: float, what: str) -> list:
    from lab.budget import BudgetExhausted

    held = []
    try:
        for ledger in STATE["ledgers"]:
            held.append((ledger, ledger.reserve(usd, what)))
    except BudgetExhausted as exc:
        for ledger, rid in held:
            ledger.settle(rid, 0.0)
        _stop(f"budget: {exc}")
    return held


def _settle(held: list, usd: float) -> None:
    for ledger, rid in held:
        ledger.settle(rid, usd)


def _tally(kind: str, model: str, usage: dict, usd: float) -> None:
    t = STATE["totals"].setdefault(kind, {"model": model, "calls": 0, "input": 0, "cached": 0, "cache_write": 0,
                                          "output": 0, "usd": 0.0})
    t["calls"] += 1
    for k in ("input", "cached", "cache_write", "output"):
        t[k] += usage.get(k, 0) or 0
    t["usd"] += usd


def _send(kind: str, role: dict, request: dict, reserve: float):
    """Send with retries on transient failures; returns (response, attempts)."""
    import openai

    client = STATE["client"].with_options(timeout=role.get("timeout_s", 60))
    attempts = role.get("retries", 3) + 1
    for attempt in range(1, attempts + 1):
        held = _reserve(reserve, f"{STATE['step']}/{kind}")
        try:
            if kind == "embed":
                resp = client.embeddings.create(**request)
            else:
                resp = client.chat.completions.create(**request)
        except (openai.APITimeoutError, openai.APIConnectionError, openai.InternalServerError) as exc:
            _settle(held, reserve)  # may have been billed
            err = f"{type(exc).__name__}: {str(exc)[:200]}"
        except openai.RateLimitError as exc:
            _settle(held, 0.0)
            if getattr(exc, "code", "") == "insufficient_quota":
                _stop("insufficient_quota")
            err = f"RateLimitError: {str(exc)[:200]}"
        except openai.APIStatusError as exc:
            if "output limit was reached" in str(exc.message):  # rare (1 in some 300,000 calls); says to try again
                _settle(held, reserve)
                err = f"{type(exc).__name__}: {str(exc.message)[:200]}"
            else:
                _settle(held, 0.0)
                _stop(f"rejected {exc.status_code}: {str(exc.message)[:300]}")
        else:
            return resp, held, attempt, ""
        if attempt < attempts:
            time.sleep(min(2 ** attempt, 30))
    return None, None, attempts, err


def _record(kind: str, model: str, request: dict, reply: dict, usage: dict, usd: float, seconds: float,
            attempts: int, error: str, extra: dict | None = None) -> int:
    caller, persona = _who()
    if getattr(_mind(), "ahead", None) is not None:
        extra = {**(extra or {}), "ahead": True}
    with _LOCK:
        STATE["n"] += 1
        n = STATE["n"]
        _tally(kind, model, usage, usd)
    _write(STATE["calls"], {"n": n, "t": time.strftime("%Y-%m-%dT%H:%M:%S"), "step": STATE["step"],
                            "game_time": STATE["game_time"],
                            "persona": persona, "caller": caller, "kind": kind, "model": model,
                            "request": request, "reply": reply, "usage": usage, "cost_usd": usd,
                            "seconds": round(seconds, 3), "attempts": attempts, "error": error, **(extra or {})})
    return n


def _usage(resp) -> dict:
    u = getattr(resp, "usage", None)
    if u is None:
        return {}
    pd = getattr(u, "prompt_tokens_details", None)
    cd = getattr(u, "completion_tokens_details", None)
    return {"input": getattr(u, "prompt_tokens", 0) or 0, "output": getattr(u, "completion_tokens", 0) or 0,
            "cached": getattr(pd, "cached_tokens", 0) or 0 if pd else 0,
            "cache_write": getattr(pd, "cache_write_tokens", 0) or 0 if pd else 0,
            "reasoning": getattr(cd, "reasoning_tokens", 0) or 0 if cd else 0}


def _chat_request(role: dict, messages: list[dict], max_tokens: int, params: dict) -> dict:
    req = {"model": role["model"], "messages": messages, "max_completion_tokens": max_tokens}
    if role.get("reasoning_effort"):
        req["reasoning_effort"] = role["reasoning_effort"]
    for k in role.get("send_params", []):
        if params.get(k) is not None:
            req[k] = params[k]
    return req


def _truncate_at_stop(text: str, stop) -> str:
    if not stop:
        return text
    cut = len(text)
    for s in ([stop] if isinstance(stop, str) else stop):
        i = text.find(s)
        if i != -1:
            cut = min(cut, i)
    return text[:cut]


def _drop_echo(prompt: str, text: str, shortest: int = 2) -> str:
    """A completion never repeats its prompt; a chat model sometimes starts
    by restating the prompt's unfinished last line ("1) Klaus is ..."). Drop
    the longest tail of that line, starting at a word, that the reply
    begins with ("1." before a numbered list counts too)."""
    lines = prompt.rstrip().splitlines()
    if not lines:
        return text
    last, body = lines[-1].strip(), text.lstrip()
    for i in range(len(last)):
        if i and last[i - 1] != " ":
            continue
        tail = last[i:]
        if len(tail) < shortest:
            break
        if body.startswith(tail):
            return body[len(tail):]
    return text


# Variant `answer_decisions` (off in a faithful run): their yes/no and 1/2/3
# decisions ask for reasoning within 20 tokens, so the reply never reaches
# an answer, and decide_to_talk's check looks for a label its template
# spells otherwise; the fail-safe then decides every time. With the
# variant, these calls get `decision_tokens` and the reply is cut to the
# answer the model gave, in the form their check accepts.
DECISIONS = {"run_gpt_prompt_decide_to_talk": (re.compile(r"answer[^:\n]*:\W*(yes|no)\b", re.I), "{}"),
             "run_gpt_prompt_decide_to_react": (re.compile(r"answer:\W*option\W*([123])\b", re.I),
                                                "Answer: Option {}")}


def _decision(caller: str, text: str) -> str:
    rx, form = DECISIONS[caller]
    found = rx.findall(text)
    return form.format(found[-1].lower()) if found else text


def complete(prompt: str, gpt_parameter: dict) -> str:
    """What `openai.Completion.create` did for text-davinci-002/003: continue
    `prompt`. A chat model gets the prompt as the user's message and an
    instruction to continue it; an echoed start is dropped and stop
    sequences are applied to the reply (gpt-6-luna rejects `stop`)."""
    role = STATE["models"]["completion"]
    messages = [{"role": "system", "content": role["instruction"]}, {"role": "user", "content": prompt}]
    params = {k: gpt_parameter.get(k) for k in ("temperature", "top_p", "frequency_penalty", "presence_penalty",
                                                "stop")}
    max_tokens = max(int(gpt_parameter.get("max_tokens") or 0), role.get("min_output_tokens", 0))
    decision = STATE["variants"].get("answer_decisions") and _who()[0] in DECISIONS
    if decision:
        max_tokens = max(max_tokens, STATE["variants"].get("decision_tokens", 200))
    kept = _kept("complete", prompt, max_tokens)
    if kept is not None:
        return kept
    req = _chat_request(role, messages, max_tokens, params)
    reserve = _worst(role["model"], role["instruction"] + prompt, max_tokens)
    started = time.monotonic()
    resp, held, attempts, err = _send("complete", role, req, reserve)
    if resp is None:
        _record("complete", role["model"], {**req, "their_params": gpt_parameter}, {}, {}, reserve,
                time.monotonic() - started, attempts, err)
        raise RuntimeError(err)
    usage = _usage(resp)
    usd = _cost(role["model"], usage) if usage else reserve
    _settle(held, usd)
    choice = resp.choices[0]
    raw = choice.message.content or ""
    text = _truncate_at_stop(_drop_echo(prompt, raw), gpt_parameter.get("stop"))
    if decision:
        text = _decision(_who()[0], text)
    n = _record("complete", role["model"], {**req, "their_params": gpt_parameter},
            {"text": text, "raw": raw if raw != text else None, "finish_reason": choice.finish_reason,
             "served_model": resp.model}, usage, usd, time.monotonic() - started, attempts, "")
    _keep("complete", prompt, max_tokens, n, text)
    return text


def chat(prompt: str) -> str:
    """What `openai.ChatCompletion.create` did for gpt-3.5-turbo."""
    role = STATE["models"]["chat"]
    kept = _kept("chat", prompt, role["max_output_tokens"])
    if kept is not None:
        return kept
    req = _chat_request(role, [{"role": "user", "content": prompt}], role["max_output_tokens"], {})
    reserve = _worst(role["model"], prompt, role["max_output_tokens"])
    started = time.monotonic()
    resp, held, attempts, err = _send("chat", role, req, reserve)
    if resp is None:
        _record("chat", role["model"], req, {}, {}, reserve, time.monotonic() - started, attempts, err)
        raise RuntimeError(err)
    usage = _usage(resp)
    usd = _cost(role["model"], usage) if usage else reserve
    _settle(held, usd)
    choice = resp.choices[0]
    text = choice.message.content or ""
    n = _record("chat", role["model"], req, {"text": text, "finish_reason": choice.finish_reason,
                                             "served_model": resp.model}, usage, usd, time.monotonic() - started,
                attempts, "")
    _keep("chat", prompt, role["max_output_tokens"], n, text)
    return text


def embed(text: str) -> list[float]:
    role = STATE["models"]["embedding"]
    known = STATE["embedded"].get(text)
    if known is not None:
        return known
    req = {"model": role["model"], "input": [text]}
    reserve = _worst(role["model"], text, 0)
    started = time.monotonic()
    resp, held, attempts, err = _send("embed", role, req, reserve)
    if resp is None:
        _record("embed", role["model"], req, {}, {}, reserve, time.monotonic() - started, attempts, err)
        raise RuntimeError(err)
    u = getattr(resp, "usage", None)
    usage = {"input": getattr(u, "prompt_tokens", 0) or 0} if u else {}
    usd = _cost(role["model"], usage) if usage else reserve
    _settle(held, usd)
    vec = resp.data[0].embedding
    n = _record("embed", role["model"], req, {"dims": len(vec)}, usage, usd, time.monotonic() - started,
                attempts, "")
    blob = base64.b64encode(np.asarray(vec, dtype=np.float32).tobytes()).decode("ascii")
    _write(STATE["vectors"], {"n": n, "sha": sha(text), "f32": blob})
    STATE["embedded"][text] = vec
    return vec


def embed_many(texts: list[str], batch: int = 256) -> list[list[float]]:
    """Embed many texts in batched requests (not a call of theirs: used to
    re-embed a saved run's memories with this run's embedding model)."""
    role = STATE["models"]["embedding"]
    out: list[list[float]] = []
    for i in range(0, len(texts), batch):
        chunk = [t.replace("\n", " ") or "this is blank" for t in texts[i:i + batch]]
        req = {"model": role["model"], "input": chunk}
        reserve = _worst(role["model"], "".join(chunk), 0)
        started = time.monotonic()
        resp, held, attempts, err = _send("embed", role, req, reserve)
        if resp is None:
            _record("embed_many", role["model"], {"model": role["model"], "n": len(chunk)}, {}, {}, reserve,
                    time.monotonic() - started, attempts, err)
            raise RuntimeError(err)
        u = getattr(resp, "usage", None)
        usage = {"input": getattr(u, "prompt_tokens", 0) or 0} if u else {}
        usd = _cost(role["model"], usage) if usage else reserve
        _settle(held, usd)
        n = _record("embed_many", role["model"], {"model": role["model"], "n": len(chunk), "first": chunk[0][:80]},
                    {"dims": len(resp.data[0].embedding)}, usage, usd, time.monotonic() - started, attempts, "")
        for text, d in zip(chunk, sorted(resp.data, key=lambda d: d.index)):
            out.append(d.embedding)
            blob = base64.b64encode(np.asarray(d.embedding, dtype=np.float32).tobytes()).decode("ascii")
            _write(STATE["vectors"], {"n": n, "sha": sha(text), "f32": blob})
    return out


def sha(text: str) -> str:
    """The key of a vector in embeddings.jsonl."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:20]


def totals() -> dict:
    with _LOCK:
        return {"calls": STATE["n"], "ahead": dict(STATE.get("ahead", {})), "by_kind": json.loads(json.dumps(STATE["totals"])),
                "usd": round(sum(t["usd"] for t in STATE["totals"].values()), 6)}

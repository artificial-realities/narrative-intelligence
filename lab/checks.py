"""Deterministic checks over a recorded run: facts, not judgments.

They read only the run's folder and work for any engine version: how the
run ended, calls that failed or were cut off, cost and time per step, how
much each step showed, the engine's own event kinds, lines repeated word
for word, and, for a replay, where it diverged. What a number means for
the story is for a reader or a judge to say.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from lab.durable import read_jsonl

SKIPPED = {"input", "output", "halt", "error"}


def check(run: Path) -> dict:
    calls = read_jsonl(run / "calls.jsonl")
    events = read_jsonl(run / "events.jsonl")
    summary = json.loads((run / "summary.json").read_text()) if (run / "summary.json").exists() else {}
    outputs = [e for e in events if e.get("kind") == "output"]

    failed = [c for c in calls if c.get("final") and c.get("error")]
    retried = [c for c in calls if not c.get("final") and not c.get("interrupted")]
    per_step: dict[int, dict] = {}
    for c in calls:
        s = per_step.setdefault(c.get("step", 0), {"calls": 0, "usd": 0.0, "seconds": 0.0})
        s["calls"] += 1
        s["usd"] = round(s["usd"] + (c.get("cost_usd") or 0), 6)
        s["seconds"] = round(s["seconds"] + (c.get("seconds") or 0), 3)

    # A line said again word for word: a sentence or a quoted line of 6+ words.
    seen: dict[str, int] = {}
    repeats = []
    for e in outputs:
        for line in re.findall(r'"([^"]{20,})"|([^.!?\n]{30,}[.!?])', e["data"].get("text", "")):
            text = " ".join((line[0] or line[1]).split()).lower()
            if len(text.split()) < 6:
                continue
            if text in seen and seen[text] != e["step"]:
                repeats.append({"step": e["step"], "first": seen[text], "line": text[:160]})
            seen.setdefault(text, e["step"])

    lengths = [len(e["data"].get("text", "").split()) for e in outputs]
    return {
        "run": run.name,
        "stop": summary.get("stop", "no summary: still running, or the process died"),
        "steps": len(outputs),
        "usd": summary.get("usd"),
        "calls": {"total": len(calls), "failed": len(failed), "retried attempts": len(retried),
                  "interrupted": sum(1 for c in calls if c.get("interrupted")),
                  "cut off": sum(1 for c in calls if (c.get("reply") or {}).get("finish_reason") == "length"),
                  "refused": sum(1 for c in calls if (c.get("reply") or {}).get("refusal")),
                  "failures": [{"key": c["key"], "error": c["error"][:200]} for c in failed][:10]},
        "per step": {"seconds (max)": max((s["seconds"] for s in per_step.values()), default=0),
                     "usd (max)": max((s["usd"] for s in per_step.values()), default=0)},
        "words shown": {"total": sum(lengths), "per step (min, max)": [min(lengths, default=0),
                                                                       max(lengths, default=0)],
                        "empty steps": sum(1 for n in lengths if n == 0)},
        "engine events": dict(Counter(e["kind"] for e in events if e["kind"] not in SKIPPED)),
        "repeated lines": {"count": len(repeats), "examples": repeats[:8]},
        "replay": {"divergence": summary.get("divergence"),
                   "prompts changed": sum(1 for c in calls if c.get("prompt_matches") is False)}
        if any("replayed_from" in c for c in calls) else None,
    }

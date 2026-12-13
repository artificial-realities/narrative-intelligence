"""A model's opinion of two runs, side by side: evidence, never a verdict.

The judge (role `judge`) reads both transcripts and answers each question
of the judge config: which is better, or neither, and why. It reads them in
both orders, since a judge tends to favour one position; a question counts
for a run only when both orders agree. Every call is recorded in a judge
run folder like any other (`kind: judge`), with the questions, the two
runs and the result in `summary.json`.

A judge is a reader with known biases (position, length, its own style),
not a measure. Compare it with human reading before leaning on it, and
change the questions, the prompt or the method when they prove wrong.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from lab.budget import Budget, Ledger
from lab.config import JudgeConfig
from lab.llm import Client, Transport
from lab.record import Recorder, code_state, environment, new_run_dir, now
from lab.run import ledger_path

PROMPT = Path(__file__).resolve().parent / "prompts" / "judge.md"


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: int
    reasoning: str
    better: Literal["A", "B", "neither"]


class Answers(BaseModel):
    model_config = ConfigDict(extra="forbid")
    answers: list[Answer]


def _clip(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    half = limit // 2
    return text[:half] + f"\n\n[… {len(text) - limit} characters cut …]\n\n" + text[-half:]


async def judge(config: JudgeConfig, a: Path, b: Path, *, transport: Transport | None = None) -> Path:
    folder = new_run_dir(f"judge-{config.name}")
    recorder = Recorder(folder)
    ledgers = [Ledger(folder / "budget.jsonl", config.budget_usd, note=folder.name)]
    if config.ledger:
        ledgers.append(Ledger(ledger_path(config.ledger)))
    recorder.manifest({"id": folder.name, "kind": "judge", "created": now(), "config": config.model_dump(mode="json"),
                       "runs": [a.name, b.name], "code": code_state(folder), "environment": environment()})
    client = Client(roles=config.roles, prices=config.prices, budget=Budget(ledgers), recorder=recorder,
                    transport=transport)
    texts = {r: _clip((r / "transcript.md").read_text(encoding="utf-8"), config.max_chars) for r in (a, b)}
    questions = "\n".join(f"{i}. {q}" for i, q in enumerate(config.questions, start=1))
    system = PROMPT.read_text(encoding="utf-8").strip()

    results: dict[str, dict[int, str]] = {}
    reasons: dict[str, dict[int, str]] = {}
    for order, (first, second) in {"ab": (a, b), "ba": (b, a)}.items():
        recorder.step = 1 if order == "ab" else 2
        user = (f"## Questions\n{questions}\n\n## Story A\n\n{texts[first]}\n\n## Story B\n\n{texts[second]}\n\n"
                "Answer every question as a single JSON object.")
        reply = await client.call("judge", [{"role": "system", "content": system},
                                            {"role": "user", "content": user}], Answers)
        if reply.parsed is None:
            recorder.event("judge_failed", order=order, why=reply.error)
            continue
        names = {"A": first.name, "B": second.name, "neither": "neither"}
        results[order] = {x["question"]: names[x["better"]] for x in reply.parsed["answers"]}
        reasons[order] = {x["question"]: x["reasoning"] for x in reply.parsed["answers"]}

    table = []
    for i, q in enumerate(config.questions, start=1):
        ab, ba = results.get("ab", {}).get(i), results.get("ba", {}).get(i)
        table.append({"question": q, "first order": ab, "second order": ba,
                      "agreed": ab if ab is not None and ab == ba else None,
                      "reasons": [reasons.get("ab", {}).get(i, ""), reasons.get("ba", {}).get(i, "")]})
    recorder.summary({"id": folder.name, "kind": "judge", "runs": [a.name, b.name], "results": table,
                      "usd": round(sum(t["usd"] for t in client.totals.values()), 6), "roles": client.totals})
    for row in table:
        print(f"- {row['question']}\n  {row['first order']} / {row['second order']} → "
              f"{row['agreed'] or 'no agreement'}")
    print(folder)
    return folder


def show(folder: Path) -> str:
    return json.dumps(json.loads((folder / "summary.json").read_text()), indent=2, ensure_ascii=False)

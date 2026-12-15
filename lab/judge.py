"""A model's opinion of two runs, side by side: evidence, never a verdict.

The judge (role `judge`) reads the player inputs and displayed text from
both runs. A transcript header can name the condition even after the order
is reversed. Keep it out of the prompt. The story and the questions can
still give the condition away.

The judge answers each question in both orders. A question counts for a
run only when both orders agree. Every call is recorded in a judge run
folder (`kind: judge`), with the questions, run IDs and result in
`summary.json`.

A judge may favour one position, longer stories or its own style.
Compare it with human reading before relying on it.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from lab.config import JudgeConfig
from lab.llm import Client, Transport
from lab.record import Recorder, code_state, environment, new_run_dir, now, player_view
from lab.run import run_budget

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
    start = limit // 2
    cut = len(text) - limit
    return text[:start] + f"\n\n[… {cut} characters cut …]\n\n" + text[start + cut:]


async def judge(config: JudgeConfig, a: Path, b: Path, *, transport: Transport | None = None) -> Path:
    texts = {r: _clip(player_view(r), config.max_chars) for r in (a, b)}
    folder = new_run_dir(f"judge-{config.name}")
    recorder = Recorder(folder)
    budget = run_budget(folder, config)
    recorder.manifest({"id": folder.name, "kind": "judge", "created": now(), "config": config.model_dump(mode="json"),
                       "runs": [a.name, b.name], "code": code_state(folder), "environment": environment()})
    client = Client(roles=config.roles, prices=config.prices, budget=budget, recorder=recorder,
                    transport=transport)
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
                      "usd": sum(t["usd"] for t in client.totals.values()), "roles": client.totals})
    for row in table:
        print(f"- {row['question']}\n  {row['first order']} / {row['second order']} → "
              f"{row['agreed'] or 'no agreement'}")
    print(folder)
    return folder


def show(folder: Path) -> str:
    return json.dumps(json.loads((folder / "summary.json").read_text()), indent=2, ensure_ascii=False)

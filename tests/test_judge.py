"""The judge reads both orders and counts a question only when they agree."""

from __future__ import annotations

import asyncio
import json

from lab.config import JudgeConfig
from lab.judge import judge
from lab.run import run

from conftest import PRICE, FakeTransport, role


class Judging:
    """Prefers whichever story mentions step 6 first on question 1 (a stand-in
    for a consistent judge), and always the first-shown story on question 2
    (a position-biased one)."""

    async def __call__(self, model, messages, schema, cfg):
        user = messages[1]["content"]
        a = user.split("## Story B")[0]
        q1 = "A" if "## Step 6" in a else "B"
        text = json.dumps({"answers": [{"question": 1, "reasoning": "r", "better": q1},
                                       {"question": 2, "reasoning": "r", "better": "A"}]})
        return {"text": text, "finish_reason": "stop", "refusal": "", "usage": {"input": 10, "output": 10}}


def test_judge_needs_both_orders_to_agree(runs, config):
    long = asyncio.run(run(config(), transport=FakeTransport(), quiet=True))
    short = asyncio.run(run(config(steps=3), transport=FakeTransport(), quiet=True))
    c = JudgeConfig(questions=["Which is longer?", "Which is better?"], roles={"judge": role("fake")},
                    prices={"fake": PRICE}, budget_usd=1.0, ledger="offline")
    folder = asyncio.run(judge(c, long, short, transport=Judging()))
    results = json.loads((folder / "summary.json").read_text())["results"]
    assert results[0]["agreed"] == long.name
    assert results[1]["agreed"] is None

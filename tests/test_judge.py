"""The judge reads both orders and counts a question only when they agree."""

from __future__ import annotations

import asyncio
import json

import pytest

from lab.config import JudgeConfig
from lab.judge import _clip, judge
from lab.record import Recorder, new_run_dir
from lab.run import run

from conftest import GENESIS, PRICE, FakeTransport, role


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


def test_condition_label_cannot_win_in_both_orders(runs, config):
    def story(condition):
        c = config(name=f"well-{condition}", about=f"Hidden condition {condition}.\n## Step 1\nPrivate note.",
                   seed="Private premise", steps=2, player={"kind": "script", "script": {2: "Ask Bo."}})
        return asyncio.run(run(c, transport=FakeTransport(), quiet=True))

    water, dry = story("water"), story("dry")
    prompts = []

    async def reads_labels(model, messages, schema, cfg):
        user = messages[1]["content"]
        prompts.append(user)
        a, b = user.split("## Story B")
        pick = "A" if "condition water" in a else "B" if "condition water" in b else "neither"
        answer = {"question": 1, "reasoning": "Label only", "better": pick}
        return {"text": json.dumps({"answers": [answer]}), "usage": {"input": 10, "output": 10}}

    c = JudgeConfig(questions=["Which is better?"], roles={"judge": role("fake")},
                    prices={"fake": PRICE}, budget_usd=1.0, ledger="offline")
    folder = asyncio.run(judge(c, water, dry, transport=reads_labels))
    result = json.loads((folder / "summary.json").read_text())["results"][0]
    assert result["agreed"] == "neither"
    assert len(prompts) == 2 and prompts[0] == prompts[1]
    assert prompts[0].count(GENESIS["briefing"]) == prompts[0].count("> **Player:** Ask Bo.") == 2
    for hidden in ("condition", "Private", "well-", "baseline", GENESIS["truths"][0]):
        assert hidden not in prompts[0]


def test_clipping_keeps_the_requested_number_of_story_characters():
    assert _clip("abcdef", 6) == "abcdef"
    assert _clip("abcdef", 3) == "a\n\n[… 3 characters cut …]\n\nef"
    assert _clip("abcdef", 1) == "\n\n[… 5 characters cut …]\n\nf"
    assert _clip("abcdef", 0) == "\n\n[… 6 characters cut …]\n\n"


def test_judge_never_falls_back_to_a_labelled_transcript(runs):
    a, b = new_run_dir("water"), new_run_dir("dry")
    recorded = Recorder(a)
    recorded.step = 1
    recorded.event("output", text="A fork.")
    Recorder(b).transcript("# Hidden condition dry\n\n## Step 1\n\nA fork.\n")
    c = JudgeConfig(questions=["Which is better?"], roles={"judge": role("fake")},
                    prices={"fake": PRICE}, budget_usd=1.0, ledger="offline")
    never = FakeTransport()
    with pytest.raises(SystemExit, match="no recorded story"):
        asyncio.run(judge(c, a, b, transport=never))
    assert not never.calls

"""The Writer's `perspective` setting: off by default, the baseline's own
prompt and schema; `instruct` adds one paragraph; `reason` adds it and asks
for each other character's choice before the moments, recorded in the trace."""

from __future__ import annotations

import asyncio

import pytest

from engine.baseline.schemas import Beat, ReasonedBeat
from engine.baseline.writer import system_prompt
from lab.durable import read_jsonl
from lab.record import message_text
from lab.run import run

from conftest import FakeTransport

PARAGRAPH = "**Nobody acts on what they cannot know.**"
FIELD = "- `choices`, before the moments:"


def writer_calls(folder):
    return [c for c in read_jsonl(folder / "calls.jsonl") if c["role"] == "writer"]


@pytest.mark.parametrize("perspective,paragraph,field,schema", [
    ("none", False, False, "Beat"),
    ("instruct", True, False, "Beat"),
    ("reason", True, True, "ReasonedBeat"),
])
def test_perspective_changes_only_what_it_says(runs, config, perspective, paragraph, field, schema):
    settings = {} if perspective == "none" else {"perspective": perspective}
    folder = asyncio.run(run(config(engine_settings=settings, steps=3, player={"kind": "none"}),
                             transport=FakeTransport(), quiet=True))
    calls = writer_calls(folder)
    assert calls
    for c in calls:
        system = message_text(folder, c["messages"][0])
        assert (PARAGRAPH in system) is paragraph and (FIELD in system) is field
        assert c["schema"] == schema
    beats = [e["data"]["beat"] for e in read_jsonl(folder / "events.jsonl") if e["kind"] == "beat"]
    assert all(("choices" in b) is field for b in beats)
    if field:
        assert beats[0]["choices"][0]["who"] == "bo"


def test_default_prompt_has_no_trace_of_the_setting():
    from engine.baseline.prompts import prompt
    template = prompt("writer.system")
    assert template.count("{perspective}") == 1 and template.count("{choices}") == 1
    # The placeholders sit at the end of a line, so the empty default leaves
    # the baseline's text as it was.
    assert "page.{perspective}\n" in template and "few words.{choices}\n" in template


def test_reasoned_beat_keeps_beat_fields_in_order():
    beat = list(Beat.model_fields)
    reasoned = list(ReasonedBeat.model_fields)
    assert [f for f in reasoned if f != "choices"] == beat
    assert reasoned.index("choices") == beat.index("moments")
    for name in beat:
        assert repr(Beat.model_fields[name]) == repr(ReasonedBeat.model_fields[name])


def test_unknown_perspective_is_refused():
    with pytest.raises(ValueError):
        system_prompt(None, 4, "telepathy")

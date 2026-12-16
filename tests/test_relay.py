"""Listening can move the world's next decision, never the decision itself."""

from __future__ import annotations

import asyncio
import json

import pytest

from engine.baseline.schemas import Genesis
from engine.baseline.world import BeatRecord, MomentRecord, WorldModel
from engine.living.schemas import Agenda
from engine.living.world import Offscreen
from engine.relay.listener import Edit, Review, apply, sources
from lab.durable import read_jsonl
from lab.record import message_text, player_steps
from lab.run import run

from conftest import EDITOR, beat, role
from test_living import LIVING_GENESIS, PLAN, events

TRIP = dict(who="bo", evidence="I'll take the message.", replace=0, after=2, where="inn",
            check="Can Bo deliver Ada's message to Cy?", unless="Cy has left.")


def waiting():
    world = WorldModel.from_genesis(Genesis(**LIVING_GENESIS), "A working ferry.")
    world.beats = [BeatRecord(step=1, moments=[
        MomentRecord(action="Bo takes Ada's note.", in_scene=["ada", "bo", "ferry"],
                     dialogue=["Ada: Carry this to the inn.", "Bo: I'll take the message."]),
        MomentRecord(action="Ada sits down.", in_scene=["ada"])])]
    off = Offscreen(now=4, opens_at=1435, agendas=PLAN["agendas"])
    return world, off


def test_a_decision_moves_the_clock_without_deciding_the_result():
    world, off = waiting()
    copy = world.model_dump()
    assert off.next_due() == 30
    applied, refused = apply(world, off, Review(edits=[TRIP]))
    assert not refused and applied[0]["retired"] is None
    assert off.next_due() == 6 and off.label(6) == "Day 2, 00:01"
    assert not off.chronicle and world.model_dump() == copy
    assert off.agendas[-1].steps[0].what.endswith(TRIP["check"])
    assert "Day 1, 23:59" in off.agendas[-1].steps[0].what


@pytest.mark.parametrize("change", [
    {"who": "ada"}, {"who": "cy"}, {"who": "ferry"}, {"who": "stranger"}, {"where": "ferry"},
    {"evidence": ""}, {"evidence": "Carry this to the inn."}, {"evidence": "Ada sits down."},
    {"replace": 2}, {"replace": -1}, {"after": -1}, {"after": 0}, {"check": " "},
])
def test_unsupported_edits_leave_the_plan_alone(change):
    world, off = waiting()
    copy = off.model_dump()
    applied, refused = apply(world, off, Review(edits=[{**TRIP, **change}]))
    assert not applied and refused
    assert off.model_dump() == copy


def test_line_must_pick_the_right_person_in_the_right_moment():
    world, off = waiting()
    # The order, Bo's reply and a later moment where only Ada is
    # present all appear, but only the first moment can support Bo.
    lines, eligible = sources(world)
    assert list(lines) == ["L1", "L2", "L3", "L4"]
    assert eligible == {"bo": {"L1": "Bo takes Ada's note.", "L3": "I'll take the message."}}
    for ref in ("L2", "L4", "L5", "1", "L3 | I'll take the message.", TRIP["evidence"]):
        review = Review(edits=[{**TRIP, "evidence": ref}])
        assert apply(world, off, review, cite_lines=True)[1]
        assert off.next_due() == 30
    for ref in ("L1", "L3"):
        review = Review(edits=[{**TRIP, "evidence": ref}])
        applied, refused = apply(world, off.model_copy(deep=True), review, cite_lines=True)
        assert not refused and applied[0]["evidence"] == eligible["bo"][ref]


def test_reschedule_and_cancel_number_the_original_plan_even_after_sorting():
    world, off = waiting()
    off.agendas[0].who = "bo"
    replace = Edit(**{**TRIP, "replace": 1, "evidence": "Bo takes Ada's note."})
    cancel = Edit(who="bo", evidence="I'll take the message.", replace=2, after=0, where="", check="", unless="")
    first = off.agendas[0].model_copy(deep=True)
    applied, refused = apply(world, off, Review(edits=[replace, cancel, cancel]))
    assert [e["retired"]["at"] for e in applied] == [30, 300]
    assert len(refused) == 1
    assert [s.at for s in off.agendas[0].steps] == [6]
    # Nobody can retire an item already owed to the World.
    off.agendas = [first]
    off.now = 30
    assert apply(world, off, Review(edits=[replace]))[1]
    assert off.due()


def test_bad_edits_do_not_delete_another_step():
    world, off = waiting()
    off.agendas[0].who = "bo"
    applied, refused = apply(world, off, Review(edits=[
        TRIP, {**TRIP, "replace": 2}, {**TRIP, "replace": 1, "after": 0}]))
    assert len(applied) == 1 and len(refused) == 2
    assert [s.at for s in off.agendas[0].steps] == [6, 30, 300]


def test_listener_withdrawal_at_a_later_scene_releases_the_clock():
    world, off = waiting()
    apply(world, off, Review(edits=[TRIP]))
    world.beats.append(BeatRecord(step=2, moments=[MomentRecord(action="Bo hands the note back.", in_scene=["bo"])]))
    cancel = Edit(who="bo", evidence="Bo hands the note back.", replace=4, after=0, where="", check="", unless="")
    _, refused = apply(world, off, Review(edits=[cancel]))
    assert not refused and off.next_due() == 30
    assert off.agendas == [Agenda(**a) for a in PLAN["agendas"]]


@pytest.mark.parametrize("cite_lines", [False, True])
def test_fork_shares_the_living_scene_then_reviews_before_the_next_instruction(runs, config, cite_lines):
    # The listener takes no part in the opening or the first two beats.
    def said(n):
        b = beat(n, spoke=n > 1)
        b["moments"][0].update(dialogue=[{"speaker": "bo", "line": "I'll take the message."}], ops=[])
        return dict(b, minutes=1 if n < 3 else 40)

    msgs = {"kind": "script", "script": {2: "Ask Bo to carry something.", 3: "Private next instruction."}}
    replies = {"genesis": [LIVING_GENESIS], "writer": [said(i) for i in range(1, 5)], "editor": [EDITOR] * 4,
               "world": [PLAN, {"events": [{"at": 4, "who": "bo", "where": "inn", "what": "Cy has left.",
                                             "known_by": ["bo"]}], "agendas": PLAN["agendas"]}]}
    parent = asyncio.run(run(config(engine="living", steps=2, roles={}, player=msgs, scripted=replies), quiet=True))
    trip = {**TRIP, "evidence": "L2"} if cite_lines else TRIP
    c = config(engine="relay", engine_settings={"first_scene": 2, "cite_lines": cite_lines}, player=msgs,
               steps=4, roles={}, scripted={**replies, "listener": [{"edits": [trip]}, {"edits": []}]})
    folder = asyncio.run(run(c, kind="fork", parent=parent, live_from=3, quiet=True))
    assert json.loads((folder / "summary.json").read_text())["divergence"] is None
    assert player_steps(folder)[:2] == player_steps(parent)
    assert events(folder, "clock")[2]["moved"] == 2
    assert events(folder, "world")[0]["events"][0]["what"] == "Cy has left."
    calls = read_jsonl(folder / "calls.jsonl")
    listen = next(c for c in calls if c["role"] == "listener")
    assert listen["step"] == 3
    user = message_text(folder, listen["messages"][1])
    assert "I'll take the message." in user and "Private next instruction" not in user
    assert "Ask Bo to carry" not in user
    system = message_text(folder, listen["messages"][0])
    assert ("L2 | Bo: I'll take the message." in user) is cite_lines
    assert ("give the label" in system) is cite_lines
    assert events(folder, "relay")[0]["applied"][0]["evidence"] == TRIP["evidence"]
    advance = next(c for c in calls if c["schema"] == "WorldAdvance")
    assert advance["step"] == 4 and TRIP["check"] in message_text(folder, advance["messages"][1])
    replay = asyncio.run(run(c, kind="replay", parent=folder, quiet=True))
    assert read_jsonl(folder / "states.jsonl") == read_jsonl(replay / "states.jsonl")
    assert all(c["prompt_matches"] for c in read_jsonl(replay / "calls.jsonl"))


def test_listener_failure_and_budget_halt_are_different(runs, config):
    from conftest import FakeTransport
    from lab.llm import TransportError

    scripted = {"genesis": [LIVING_GENESIS], "world": [PLAN], "editor": [EDITOR] * 2,
                "writer": [{**beat(1, False), "minutes": 1}] * 2}
    c = config(engine="relay", steps=2, player={"kind": "none"}, roles={"listener": role("fake")}, scripted=scripted)
    failed = FakeTransport([TransportError("rejected", "bad call")])
    folder = asyncio.run(run(c, transport=failed, quiet=True))
    assert events(folder, "relay")[0]["refused"] and len(player_steps(folder)) == 2
    c.budget_usd = 0.000001
    stopped = asyncio.run(run(c, transport=FakeTransport(), quiet=True))
    assert len(player_steps(stopped)) == 1 and events(stopped, "halt")

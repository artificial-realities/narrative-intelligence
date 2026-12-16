"""The living version offline: the World plans and advances off screen, the
clock moves by what each beat covers and never past the next step due, the
World cannot touch the scene, and a replay reproduces the run."""

from __future__ import annotations

import asyncio
import json

from engine.baseline.world import WorldModel
from engine.living import world as offscreen
from engine.living.schemas import Agenda, AgendaStep
from engine.living.writer import system_prompt
from lab.durable import read_jsonl
from lab.record import message_text
from lab.run import run

from conftest import EDITOR, GENESIS, beat, role

LIVING_GENESIS = {**GENESIS, "characters": GENESIS["characters"] + [
    {"handle": "cy", "name": "Cy", "look": "a tall woman in an apron", "personality": "Brisk.", "voice": "quick",
     "state": "wiping tables", "place": "inn"}]}

PLAN = {"opens_at": 990, "agendas": [
    {"who": "cy", "wants": "to close the inn early", "steps": [
        {"at": 30, "where": "inn", "what": "Cy puts the chairs up.", "unless": ""},
        {"at": 300, "where": "dock", "what": "Cy walks to the dock.", "unless": "Ada asks her to stay"}]},
    {"who": "the mail boat", "wants": "to reach the dock", "steps": [
        {"at": 90, "where": "dock", "what": "The mail boat ties up.", "unless": "the fog thickens"}]}]}


class LivingTransport:
    """Valid replies for the living version's schemas. Each beat asks for 45
    minutes; the World resolves what is due, moves Cy, tries to move Bo (in
    the scene) and keeps one step two hours ahead."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, list[dict]]] = []
        self.writes = 0

    async def __call__(self, model, messages, schema, role):
        self.calls.append((model, messages))
        title = (schema or {}).get("title")
        if title == "Genesis":
            data = LIVING_GENESIS
        elif title == "TimedBeat":
            self.writes += 1
            data = {**beat(self.writes, False), "minutes": 45}
            data["moments"][0]["ops"] = []
        elif title == "EditorUpdate":
            data = EDITOR
        elif title == "WorldPlan":
            data = PLAN
        elif title == "WorldAdvance":
            now = int(messages[1]["content"].split("(minute ")[1].split(")")[0])
            op = {"op": "update", "entity": "cy", "name": "", "kind": "character", "look": "", "personality": "",
                  "voice": "", "state": f"busy at minute {now}", "location": "inn", "present": None}
            bo = {**op, "entity": "bo", "state": "carried off", "location": "inn"}
            data = {"events": [{"at": now, "who": "cy", "where": "inn", "what": f"Something happens at {now}.",
                                "known_by": ["cy"], "ops": [op, bo]}],
                    "agendas": [{"who": "cy", "wants": "to close up", "steps": [
                        {"at": now - 5, "where": "inn", "what": "already past", "unless": ""},
                        {"at": now + 120, "where": "inn", "what": "Cy locks the door.", "unless": ""}]}]}
        else:
            data = {"answers": []}
        return {"text": json.dumps(data), "finish_reason": "stop", "refusal": "", "served_model": model, "id": "x",
                "usage": {"input": 1000, "cached": 200, "output": 300, "reasoning": 100}}


def living(config, **over):
    return config(engine="living", roles={r: role("fake") for r in ("genesis", "writer", "editor", "world")},
                  player={"kind": "none"}, **over)


def events(folder, kind):
    return [e["data"] for e in read_jsonl(folder / "events.jsonl") if e["kind"] == kind]


def test_world_runs_off_screen_and_the_clock_stops_at_what_is_due(runs, config):
    folder = asyncio.run(run(living(config, steps=6), transport=LivingTransport(), quiet=True))
    plan = events(folder, "world_plan")
    assert plan and plan[0]["opens_at"] == "Day 1, 16:30"

    clock = events(folder, "clock")
    assert [c["asked"] for c in clock] == [45] * 6
    # Minute 0 → 30 (Cy's first step is due) → 75 → 90 (the boat) → ...
    assert clock[0]["moved"] == 30 and clock[0]["now"] == "Day 1, 17:00"
    assert all(1 <= c["moved"] <= 45 for c in clock)

    world = events(folder, "world")
    assert world, "the World decided nothing"
    first = world[0]
    assert first["events"][0]["at"] == 30
    assert any("update cy" in c for c in first["events"][0]["changes"])
    assert any(r.startswith("update bo") for r in first["refused"]), "the World changed someone in the scene"
    assert any("not in the future" in r for r in first["refused"])

    state = read_jsonl(folder / "states.jsonl")[-1]["state"]
    off = state["offscreen"]
    assert off["chronicle"] and all(s["at"] > off["now"] for a in off["agendas"] for s in a["steps"])
    ents = state["world"]["entities"]
    assert ents["cy"]["state"].startswith("busy at minute") and ents["bo"]["state"] != "carried off"


def test_the_writer_reads_the_clock_and_off_screen(runs, config):
    folder = asyncio.run(run(living(config, steps=3), transport=LivingTransport(), quiet=True))
    calls = [c for c in read_jsonl(folder / "calls.jsonl") if c["role"] == "writer"]
    user = message_text(folder, calls[1]["messages"][1])
    assert "## The clock\nDay 1, 17:00" in user
    assert "**Since the last beat:**\n- Day 1, 17:00 at `inn` (cy): Something happens at 30." in user
    assert "Next thing due:" in user and c_schema(calls) == {"TimedBeat"}


def c_schema(calls):
    return {c["schema"] for c in calls}


def test_replay_reproduces_a_living_run(runs, config):
    c = living(config, steps=4)
    live = asyncio.run(run(c, transport=LivingTransport(), quiet=True))
    never = LivingTransport()
    replay = asyncio.run(run(c, kind="replay", parent=live, transport=never, quiet=True))
    assert never.calls == []
    same = [s["state"] for s in read_jsonl(live / "states.jsonl")]
    assert [s["state"] for s in read_jsonl(replay / "states.jsonl")] == same


def test_the_writer_prompt_has_every_placeholder_filled():
    world = WorldModel()
    for silence in ("pass", "wait"):
        text = system_prompt(world, 4, silence)
        assert "{" not in text.split("# Technical contract")[1].replace("{max_moments}", "")
        assert "`minutes`" in text
    from engine.baseline.prompts import prompt as baseline
    lingering = baseline("writer.system").split("**When the protagonist has nothing to do, they linger.**")[1]
    lingering = lingering.split("\n\n")[0]
    assert lingering in system_prompt(world, 4, "wait") and lingering not in system_prompt(world, 4, "pass")


def test_an_arrival_where_the_protagonist_is_is_marked_for_the_writer():
    world = WorldModel(here="dock")
    off = offscreen.Offscreen(agendas=[Agenda(who="cy", wants="x", steps=[
        AgendaStep(at=60, where="dock", what="Cy arrives.", unless="")])])
    h = offscreen.Happened(step=1, at=0, who="cy", where="inn", what="Cy sets out.",
                           changes=["update cy: state=walking, location=dock"])
    text = offscreen.format_offscreen(world, off, [h])
    assert "← HERE" in text and "in 1 h" in text


def test_the_world_moves_someone_the_writer_showed_leaving():
    from engine.baseline.schemas import EntityOp, Genesis
    from engine.baseline.world import BeatRecord, MomentRecord

    world = WorldModel.from_genesis(Genesis(**LIVING_GENESIS), "")
    world.entities["cy"].present, world.entities["cy"].location = True, "dock"  # a stale flag
    world.beats.append(BeatRecord(step=1, moments=[MomentRecord(action="Cy walks off.", in_scene=["ada", "bo"])]))
    ops = [EntityOp(op="update", entity="cy", state="at the inn", location="inn"),
           EntityOp(op="update", entity="bo", state="gone home", location="inn")]
    applied, refused = offscreen.apply_offscreen(world, ops, step=2)
    assert world.entities["cy"].location == "inn" and not world.entities["cy"].present
    assert any("left the scene" in a for a in applied)
    assert refused and refused[0].startswith("update bo") and world.entities["bo"].location == "dock"


class SwitchedOwner(LivingTransport):
    """A boat arrives. The rewrite puts Cy's unchanged plan under Ada's name."""

    async def __call__(self, model, messages, schema, role):
        reply = await super().__call__(model, messages, schema, role)
        cy, boat = PLAN["agendas"]
        boat = {**boat, "steps": [{**boat["steps"][0], "at": 5}]}
        if schema["title"] == "WorldPlan":
            reply["text"] = json.dumps({"opens_at": 990, "agendas": [cy, boat, {**cy, "who": "Ada"}]})
        elif schema["title"] == "WorldAdvance":
            event = json.loads(reply["text"])["events"][0]
            reply["text"] = json.dumps({
                "events": [{**event, "who": "ada", "what": "Ada hires Cy."},
                           {**event, "who": boat["who"], "what": "The boat docks.", "ops": [], "known_by": ["ada"]}],
                "agendas": [{**cy, "who": "ada"}],
            })
        return reply


def test_ownership_keeps_the_player_out_of_world_plans_and_events(runs, config):
    for mode in ("unchecked", "veto", "restore"):
        c = living(config, steps=2, engine_settings={"world_ownership": mode})
        folder = asyncio.run(run(c, transport=SwitchedOwner(), quiet=True))
        plan, advance = events(folder, "world_plan")[0], events(folder, "world")[0]
        if mode == "unchecked":
            assert len(plan["agendas"]) == 3
            assert advance["agendas"][0]["who"] == "ada" and len(advance["events"]) == 2
            continue
        assert [a["who"] for a in plan["agendas"]] == ["cy", "the mail boat"]
        assert [e["what"] for e in advance["events"]] == ["The boat docks."]
        assert advance["events"][0]["known_by"] == ["ada"]
        state = read_jsonl(folder / "states.jsonl")[-1]["state"]
        assert state["world"]["entities"]["cy"]["state"] == "wiping tables"
        assert advance["agendas"] == ([PLAN["agendas"][0]] if mode == "restore" else [])
        assert len(events(folder, "world_veto")) == (2 if mode == "restore" else 3)
        assert bool(events(folder, "world_restore")) == (mode == "restore")


def test_restoration_needs_one_matching_live_owner_without_a_new_plan():
    from engine.baseline.schemas import Genesis

    world = WorldModel.from_genesis(Genesis(**LIVING_GENESIS), "")
    cy = Agenda(**PLAN["agendas"][0])
    switched = cy.model_copy(update={"who": "ada"})

    class Trace:
        def event(self, kind, **data):
            assert kind == "world_veto"

    def restore(previous, *other):
        return offscreen._owners(world, previous, [switched, *other], "restore", Trace())

    assert not restore([cy, cy.model_copy(update={"who": "bo"})])
    assert not restore([cy.model_copy(update={"steps": cy.steps[:1]})])
    assert not restore([cy.model_copy(update={"wants": "different"})])
    assert restore([cy], cy) == [cy]
    world.entities["cy"].gone = True
    assert not restore([cy])

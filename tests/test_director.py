"""The director version offline: the Director runs from the second step, a
cut moves the clock and the World decides what came due on the way, a press
joins an agenda within its limits, the Writer reads the Director's note, the
fronts World replaces one paragraph, and a replay reproduces the run."""

from __future__ import annotations

import asyncio
import json

from engine.baseline.world import Entity, WorldModel
from engine.director import director
from engine.director.engine import ORDINARY, fronts_prompt
from engine.director.schemas import Direction, Press
from engine.living import world as offscreen
from engine.living.schemas import Agenda, AgendaStep
from engine.living.writer import system_prompt as living_writer
from lab.durable import read_jsonl
from lab.record import message_text
from lab.run import run

from conftest import role
from test_living import LivingTransport, events

HOLD = {"reading": "alive", "reading_why": "a quarrel", "last_turn": 0, "threads": [], "move": "hold", "cut_to": 0, "press": [], "why": "the scene plays",
        "frame": ""}


def press(who: str, at: int, what: str = "Cy comes to ask a favour.") -> dict:
    return {"who": who, "wants": "a favour", "at": at, "where": "inn", "what": what, "unless": "",
            "why_now": "she needs it today"}


class DirectedTransport(LivingTransport):
    """The living replies, and Directions in turn: a cut of five hours, a
    press for Cy, a second press too soon, then holds with a note."""

    def __init__(self) -> None:
        super().__init__()
        self.directions = 0

    async def __call__(self, model, messages, schema, role):
        if (schema or {}).get("title") != "Direction":
            return await super().__call__(model, messages, schema, role)
        self.calls.append((model, messages))
        self.directions += 1
        now = int(messages[1]["content"].split("(minute ")[1].split(")")[0])
        thread = {"question": "Will Cy close the inn?", "stakes": "Ada's bed", "who": ["cy"],
                  "player_knows": "a hint", "heat": 1}
        data = {**HOLD, "threads": [thread]}
        if self.directions == 1:
            data.update(move="cut", cut_to=now + 300, why="a flat evening")
        elif self.directions == 2:
            data.update(move="press", press=[press("cy", now)], why="Cy's want is cold")
        elif self.directions == 3:
            data.update(move="press", press=[press("cy", now + 10, "Cy asks again.")])
        else:
            data.update(frame="Let Cy's tiredness show.")
        return {"text": json.dumps(data), "finish_reason": "stop", "refusal": "", "served_model": model, "id": "x",
                "usage": {"input": 1000, "cached": 200, "output": 300, "reasoning": 100}}


def directed(config, settings=None, **over):
    return config(engine="director", engine_settings=settings or {}, player={"kind": "none"},
                  roles={r: role("fake") for r in ("genesis", "writer", "editor", "world", "director")}, **over)


def test_the_director_cuts_presses_and_leaves_a_note(runs, config):
    folder = asyncio.run(run(directed(config, steps=6), transport=DirectedTransport(), quiet=True))
    moves = events(folder, "director")
    assert len(moves) == 5, "the Director runs from the second step"
    assert [m["done"] for m in moves[:4]] == ["cut", "press", "hold", "hold"]
    assert moves[2]["refused"] and "wait 3 steps" in moves[2]["refused"][0]

    clock = events(folder, "clock")
    # Step 1 moves to Cy's first step (minute 30); step 2 cuts five hours ahead.
    assert clock[1]["began"] == "Day 1, 22:00"
    world = events(folder, "world")
    assert any(w["now"] == "Day 1, 22:00" for w in world), "the World did not decide what came due in the cut"

    calls = [c for c in read_jsonl(folder / "calls.jsonl") if c["role"] == "writer"]
    assert "# The Director" in message_text(folder, calls[1]["messages"][0])
    assert "**The story cuts ahead** 5 h, from Day 1, 17:00 to Day 1, 22:00." in message_text(
        folder, calls[1]["messages"][1])
    assert "**The Director's note for this beat:** Let Cy's tiredness show." in message_text(
        folder, calls[4]["messages"][1])

    state = read_jsonl(folder / "states.jsonl")[-1]["state"]
    assert state["director"]["threads"][0]["question"] == "Will Cy close the inn?"


def test_switched_off_it_is_the_living_engine(runs, config):
    t = DirectedTransport()
    folder = asyncio.run(run(directed(config, {"direct": False}, steps=3), transport=t, quiet=True))
    assert t.directions == 0 and not events(folder, "director")
    calls = [c for c in read_jsonl(folder / "calls.jsonl") if c["role"] == "writer"]
    system = message_text(folder, calls[0]["messages"][0])
    assert "# The Director" not in system
    assert system.split("# This world")[0] == living_writer(WorldModel(), 4, "pass").split("# This world")[0]


def test_replay_reproduces_a_directed_run(runs, config):
    c = directed(config, {"world": "fronts"}, steps=5)
    live = asyncio.run(run(c, transport=DirectedTransport(), quiet=True))
    never = DirectedTransport()
    replay = asyncio.run(run(c, kind="replay", parent=live, transport=never, quiet=True))
    assert never.calls == []
    assert ([s["state"] for s in read_jsonl(replay / "states.jsonl")]
            == [s["state"] for s in read_jsonl(live / "states.jsonl")])
    world_calls = [x for x in read_jsonl(live / "calls.jsonl") if x["role"] == "world"]
    system = message_text(live, world_calls[0]["messages"][0])
    assert "**Fronts.**" in system and ORDINARY not in system


def test_the_fronts_world_replaces_one_paragraph():
    world = WorldModel()
    plain, fronts = offscreen.system_prompt(world), fronts_prompt(world)
    assert ORDINARY in plain and ORDINARY not in fronts
    assert "**Fronts.**" in fronts and "{" not in fronts.split("# Technical contract")[1]
    assert plain.split("**Ordinary is fine.**")[0] == fronts.split("**Fronts.**")[0]


def _world() -> tuple[WorldModel, offscreen.Offscreen]:
    world = WorldModel()
    world.protagonist = "ada"
    world.step = 5
    for eid, kind in (("ada", "character"), ("cy", "character"), ("bo", "character"), ("inn", "location")):
        world.entities[eid] = Entity(id=eid, name=eid.title(), kind=kind, present=eid in ("ada", "bo"))
    off = offscreen.Offscreen(now=100, agendas=[Agenda(who="the mail boat", wants="to reach the dock", steps=[
        AgendaStep(at=400, where="dock", what="The boat ties up.", unless="")])])
    return world, off


def _direction(**over) -> Direction:
    return Direction(**{**HOLD, **over})


def test_a_press_joins_an_agenda_within_its_limits():
    world, off = _world()
    notes = director.Notes()
    for who, at, why in (("ada", 120, "the protagonist"), ("bo", 120, "in the scene"),
                         ("nobody", 120, "no agenda"), ("cy", 50, "not between"), ("cy", 100 + 2000, "not between")):
        done, refused, _ = director.apply(_direction(move="press", press=[Press(**press(who, at))]), world, off,
                                          notes, longest_cut=1440, press_gap=3)
        assert done == "hold" and why in refused[0], (who, refused)
    done, refused, _ = director.apply(_direction(move="press", press=[Press(**press("the mail boat", 150))]),
                                      world, off, notes, longest_cut=1440, press_gap=3)
    assert done == "press" and not refused
    assert [s.at for s in off.agendas[0].steps] == [150, 400]
    world.step = 8
    done, _, _ = director.apply(_direction(move="press", press=[Press(**press("cy", 150))]), world, off, notes,
                                longest_cut=1440, press_gap=3)
    assert done == "press" and off.agendas[-1].who == "cy" and off.agendas[-1].wants == "a favour"


def test_a_cut_moves_the_clock_forward_only_and_not_too_far():
    world, off = _world()
    notes = director.Notes()
    done, refused, note = director.apply(_direction(move="cut", cut_to=90), world, off, notes, longest_cut=600,
                                         press_gap=3)
    assert done == "hold" and refused and off.now == 100 and note == ""
    done, _, note = director.apply(_direction(move="cut", cut_to=5000, frame="Close the evening."), world, off,
                                   notes, longest_cut=600, press_gap=3)
    assert done == "cut" and off.now == 700
    assert note.startswith(" **The story cuts ahead** 10 h") and note.endswith("Close the evening.")
    assert [m.move for m in notes.moves] == ["cut (refused)", "cut"]


def test_steps_without_a_turn_make_the_proposed_press():
    world, off = _world()
    notes = director.Notes()
    candidate = [Press(**press("cy", 150))]
    done = []
    # A turn at step 4; the Director's reading does not decide the timing.
    for step in range(5, 10):
        world.step = step
        d, _, _ = director.apply(_direction(reading="alive", last_turn=4, press=candidate), world, off, notes,
                                 longest_cut=600, press_gap=3, press_after=5)
        done.append(d)
    assert done == ["hold"] * 4 + ["rhythm press"]
    assert notes.moves[-1].move == "rhythm press" and notes.last_press() == 9 and notes.pressed == [150]
    assert any(s.what == "Cy comes to ask a favour." for a in off.agendas for s in a.steps)
    # Not again while the pressed step is still to come, even past the gap.
    for step in range(10, 16):
        world.step = step
        d, _, _ = director.apply(_direction(last_turn=4, press=candidate), world, off, notes, longest_cut=600,
                                 press_gap=3, press_after=5)
        assert d == "hold"
    # Once it has come, five quiet steps after the last press press again.
    off.now = 151
    world.step = 16
    d, _, _ = director.apply(_direction(last_turn=4, press=[Press(**press("cy", 160))]), world, off, notes,
                             longest_cut=600, press_gap=3, press_after=5)
    assert d == "rhythm press" and notes.pressed == [160]
    # Never on rhythm with press_after 0.
    fresh = director.Notes()
    for step in range(20, 30):
        world.step = step
        d, _, _ = director.apply(_direction(reading="flat", press=candidate), world, off, fresh, longest_cut=600,
                                 press_gap=3, press_after=0)
        assert d == "hold"

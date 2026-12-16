import asyncio
import json
import random

import pytest

from engine.crossing import create
from engine.crossing.engine import Dock
from engine.interface import Context, Halt, Reply


class Stub:
    def __init__(self, *moves):
        self.moves = iter(moves)
        self.prompts = []
        self.events = []

    async def call(self, role, messages, schema, *, key):
        self.prompts.append(json.loads(messages[-1]["content"]))
        move = next(self.moves)
        if move == "halt":
            raise Halt()
        if isinstance(move, str):
            move = dict(move=move, memory=f"secret of {key}", say="Morning.")
        return Reply(parsed=move)

    def event(self, kind, **data):
        self.events.append((kind, data))


def story(mode, *moves):
    stub = Stub(*moves)
    settings = dict(mode=mode, first="Ada", histories={"Ada": "a", "Bram": "b", "Kit": "k"})
    return create("dock", settings, Context(stub, stub, random.Random(1))), stub


def test_dependencies():
    dock = Dock()
    dock.work("Ada", "apples")
    dock.work("Ada", "row")
    dock.work("Bram", "tiles")
    assert dock.boat.loader == "Ada" and not dock.apples
    dock.work("Bram", "clear")
    dock.work("Kit", "row")
    assert not dock.apples and not dock.tiles and not dock.boat
    dock.work("Kit", "tiles")
    dock.work("Ada", "row")
    assert dock.tiles == 1 and not dock.boat


@pytest.mark.parametrize("mode", ["people", "crew"])
def test_what_reaches_each_worker_and_clerk(mode):
    engine, stub = story(mode, "apples", "row", "wait", "row")
    away = asyncio.run(engine.step(["/away"]))
    assert "apples" not in away
    asyncio.run(engine.step(["/tiles"]))
    assert stub.prompts[1]["clerk_now"] == ""
    assert ("Ada" in stub.prompts[1]["histories"]) == (mode == "crew")
    assert ("secret of Ada" in str(stub.prompts[1])) == (mode == "crew")
    assert "Ada loads apples" in str(stub.prompts[1])
    arrival = asyncio.run(engine.step(["/back"]))
    assert "Delivered 1" in arrival and "Bram delivers" not in arrival and "secret" not in arrival
    result = asyncio.run(engine.step(["/tiles"]))
    assert "secret of Ada" in str(stub.prompts[3])
    assert "Ada delivers Clerk’s tiles" in result


def test_only_world_can_change_the_dock_after_work():
    choice = dict(move="tiles", memory="", say="", event=dict(news="Cart.", extra_delivery="apples", empty_ferry=True))
    world, _ = story("world", choice)
    assert "Cart." in asyncio.run(world.step([]))
    assert world.dock.apples == 1 and world.dock.boat is None
    crew, stub = story("crew", choice, None, "halt")
    asyncio.run(crew.step([]))
    assert crew.dock == Dock() and stub.events[0][0] == "failed_reply"
    asyncio.run(crew.step([]))
    with pytest.raises(Halt):
        asyncio.run(crew.step([]))


def test_rejected_speech_does_not_reach_workers():
    engine, stub = story("people", dict(declined_reason="abuse", words=""), "wait")
    asyncio.run(engine.step(["bad line"]))
    assert "bad line" not in str(stub.prompts[1]) + str(engine.state())
    assert stub.events[0][0] == "declined"

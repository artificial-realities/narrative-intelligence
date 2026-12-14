"""Synthetic player-memory sections only. Run from the root with PYTHONPATH=."""

from engine.baseline.context import format_player, format_player_editor
from engine.baseline.player import Outcome, PlayerMemory
from engine.baseline.schemas import EditorUpdate, NewMark
from engine.baseline.world import BeatRecord, Entity, MomentRecord, WorldModel


def history(count):
    hero = Entity(id="jo", name="Jo", kind="character", present=True)
    world = WorldModel(protagonist=hero.id, entities={hero.id: hero})
    memory = PlayerMemory()
    for n in range(count):
        # Separate visits. Jo stands alone immediately before each naming.
        boat = f"boat{n}"
        world.entities[boat] = Entity(id=boat, name=boat, kind="thing")
        step = world.step = 2 * n + 2
        name = "Kestrel" if not n else f"Swift{n}"
        text = f"Call {boat} {name}."
        line = memory.hear(text, step=step - 1, during="", entities={"jo"} | world.mentions(text))
        moment = MomentRecord(action=text, in_scene=["jo", boat])
        world.beats.append(BeatRecord(step=step, moments=[moment]))
        memory.add(Outcome(inputs=[line.id], step=step, outcome="absorbed"))
        mark = NewMark(mark=f"{boat} became {name}.", inputs=[line.id], replaces=0)
        update = EditorUpdate(notebook=world.notebook, marks=[mark])
        memory.land(update, world, at_step=step, seen=len(memory.records))
    assert len(memory.marks()) == count
    assert all(set(m.entities) == {"jo", f"boat{i}"} for i, m in enumerate(memory.marks()))
    return world, memory


def probe(newer, strip_marks=False, strip_inputs=False, cue="boat0"):
    world, memory = history(newer + 1)
    if strip_marks:
        for mark in memory.marks():
            mark.entities.remove("jo")
    if strip_inputs:
        for line in memory.inputs():
            line.entities.remove("jo")
    world.step += 1
    text = f"What did I call {cue}?"
    line = memory.hear(text, step=world.step - 1, during="", entities={"jo"} | world.mentions(text))
    world.add_input(world.step, text, [line.id])
    writer = format_player(world, memory, text)
    editor = format_player_editor(world, memory, upto=len(memory.records))
    return ("boat0 became Kestrel." in writer, "[mark 1]" in editor, "Call boat0 Kestrel." in editor)


if __name__ == "__main__":
    print("Number of newer marks for which the original survives (0..12 tested)")
    print("remove Jo from       Writer mark     Editor mark     Editor input")
    for label, args in [
        ("neither", {}),
        ("marks", dict(strip_marks=True)),
        ("inputs", dict(strip_inputs=True)),
        ("both", dict(strip_marks=True, strip_inputs=True)),
        ("neither, no ID cue", dict(cue="that boat")),
        ("both, no ID cue", dict(strip_marks=True, strip_inputs=True, cue="that boat")),
    ]:
        results = [probe(n, **args) for n in range(13)]
        for column in zip(*results):
            assert list(column) == sorted(column, reverse=True)
        print(f"{label:20}", *(f"0..{sum(col) - 1:<12}" for col in zip(*results)))

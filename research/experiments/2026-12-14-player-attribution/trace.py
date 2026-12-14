"""Check the opportunity to respond behind the empty-chair player records. Offline."""

import json

from lab.durable import read_jsonl
from lab.record import find_run, message_text

LINE = "Keep to your usual work and let a few hours pass."
# From the dialogue, before reading the comparison updates. Each row is
# (first output of this appeal, distinctive substring, Editor step).
APPEALS = {
    ("203137", "fair"): [
        (17, "Is anyone going to make them stop?", 18),
        (19, "Will you order the Vales", 20),
        (21, "are you going to tell the Vales", 22),
    ],
    ("203758", "fair"): [
        (13, "They want you there, Bailiff.", 14),
        (21, "Will you come now?", 22),
    ],
    ("203137", "caravan"): [
        (18, "Neri, check those bundles", 18),
        (22, "Neri, give me a hand", 22),
    ],
}


def user(run, call):
    return next(message_text(run, m) for m in call["messages"] if m["role"] == "user")


def check(time, mode, seed):
    run = find_run(f"20261213-{time}-empty-chair-{mode}-{seed}")
    manifest = json.loads((run / "run.json").read_text())
    assert manifest["kind"] == "run" and not manifest["human"]
    assert manifest["code"]["commit"].startswith("b522d5fd") and not manifest["code"]["dirty"]
    waiting = mode == "waiting"
    player = manifest["config"]["player"]
    assert player["kind"] == ("script" if waiting else "none")
    expected = {str(i): LINE for i in range(2, 25)} if waiting else {}
    assert player["script"] == expected
    events = read_jsonl(run / "events.jsonl")
    inputs = [e for e in events if e["kind"] == "input"]
    assert [(str(e["step"]), e["data"]["texts"]) for e in inputs] == [(s, [t]) for s, t in expected.items()]
    outputs = [e for e in events if e["kind"] == "output"]
    assert [e["step"] for e in outputs] == list(range(1, 25))
    for e in inputs:
        assert outputs[e["step"] - 2]["n"] < e["n"] < outputs[e["step"] - 1]["n"]

    calls = read_jsonl(run / "calls.jsonl")
    states = read_jsonl(run / "states.jsonl")
    assert [s["step"] for s in states] == list(range(1, 25))
    memory = states[22]["state"]["player"]  # after 23, before the last Writer
    updates = {r["step"]: r for r in memory if r["kind"] == "understanding"}
    marks = [r for r in memory if r["kind"] == "mark"]
    assert [r["step"] for r in memory if r["kind"] == "input"] == [e["step"] - 1 for e in inputs[:-1]]
    last = updates[22 if waiting else 20]
    assert max(updates) == last["step"]
    assert [r["grounds"] for r in last["readings"]] == ([list(range(1, 22))] if waiting else [])
    writer, = [c for c in calls if c["role"] == "writer" and c["step"] == 24]
    section = user(run, writer).split("## The player\n")[1].split("\n##")[0]
    for item in [last["lately"], last["unknown"], *(r["reading"] for r in last["readings"]),
                 *(m["mark"] for m in marks)]:
        assert item in section
    print(f"\n{run.name}  Writer call {writer['n']}  update {last['step']}")
    print(section.split("The Editor's understanding of them (each reading with the inputs it rests on):\n")[1])
    if not waiting:
        return

    for shown, line, end in APPEALS.get((time, seed), []):
        offer, = [e for e in outputs if line in e["data"]["text"]]
        assert offer["step"] == shown
        editor, = [c for c in calls if c["role"] == "editor" and c["step"] == end]
        message = user(run, editor)
        beats = message.split("## Beats since")[1].split("## World now")[0]
        assert line in beats and beats.count("  player: ") == 2
        seen = [e["step"] for e in inputs if end - 2 < e["step"] <= end and e["n"] > offer["n"]]
        assert beats.split(line)[1].count("  player: ") == len(seen)
        for s in [end - 1, end]:
            assert f"#{s - 1} (after step {s - 1}, while:" in message
        update = updates[end]
        forwarded = [c["n"] for c in calls if c["role"] == "writer" and c["step"] in (end + 1, end + 2)
                     and update["lately"] in user(run, c)]
        print(f"Shown {shown}, Editor {end} (call {editor['n']}), later input steps {seen}, Writers {forwarded}")
        for r in update["readings"]:
            print(" ", r["reading"], r["grounds"])
        print(" ", update["lately"], "\n ", update["unknown"])


if __name__ == "__main__":
    for seed in ("lighthouse", "caravan", "fair"):
        for mode in ("silent", "waiting"):
            first = "202852" if (mode, seed) == ("silent", "lighthouse") else "203137"
            for time in (first, "203758"):
                check(time, mode, seed)

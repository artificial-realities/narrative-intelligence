"""The town's benchmarks, from small made-up records."""

import json

from lab.ga import bench, interview
from lab.ga.interview import MAYOR, PARTY, WHEN

ANN, BO, HOST = "Ann Lee", "Bo Kim", bench.HOST


def step(n, time, **at):
    return {"step": n, "time": f"February 14, 2023, {time}", "personas": {
        k.replace("_", " "): {"at": v[0], "action": v[1]} for k, v in at.items()}}


def test_meeting_needs_the_same_room_and_both_awake():
    cafe = ("Hobbs Cafe:cafe:counter", "eating")
    s = [step(i, f"17:0{i}:00", Ann_Lee=cafe, Bo_Kim=cafe, Cy_Poe=("Hobbs Cafe:cafe:seat", "sleeping"),
              Di_Fox=("Park:park:", "walking")) for i in range(6)]
    s.append(step(6, "20:00:00", Ann_Lee=("Park:park:", "walking"), Di_Fox=("Park:park:bench", "sitting")))
    got = bench.meetings(s)
    assert dict(got["met"]) == {frozenset((ANN, BO)): 6, frozenset((ANN, "Di Fox")): 1}
    assert got["party_minutes"] == {ANN: 1, BO: 1} and got["steps"] == 7 and got["joined_minutes"] == {ANN: 0, BO: 0}
    party = ("Hobbs Cafe:cafe:counter", "at the Valentine's Day Party")
    assert bench.meetings(step(i, f"17:0{i}:00", Ann_Lee=party) for i in range(6))["joined_minutes"] == {ANN: 1}


def event(minute, text):
    return {"type": "event", "created": f"2023-02-13 10:{minute:02}:00", "description": text}


def test_repeats_count_only_when_soon():
    nodes = [event(0, "desk is used"), event(5, "desk is used"), event(20, "desk is used"), event(21, "cup is used"),
             {"type": "thought", "created": "2023-02-13 10:22:00", "description": "cup is used"}]
    assert bench.repeats_soon(nodes) == (1, 4)


def chat(a, b, when, *lines):
    return {"type": "chat", "created": when, "subject": a, "object": b, "description": "talk",
            "filling": [[a, x] for x in lines]}


def test_told_means_before_the_party_ended_and_never_the_host():
    nodes = {HOST: [chat(HOST, ANN, "2023-02-13 10:00:00", "Come to my party!"),
                    chat(HOST, ANN, "2023-02-13 12:00:00", "Hello again"),
                    chat(HOST, BO, "2023-02-14 20:00:00", "The party was fun")]}
    got = bench.talk(nodes)
    assert got["told"] == {ANN} and got["again"] == 1 and got["conversations"] == 3
    assert got["pairs"] == {frozenset((HOST, ANN)), frozenset((HOST, BO))}


def test_answers_need_both_sides_to_know_each_other():
    rows = [{"agent": a, "question": q, "label": v} for a, q, v in [
        (ANN, PARTY, "yes"), (BO, PARTY, "no"), (ANN, WHEN, "past"), (BO, WHEN, "coming"), (ANN, MAYOR, "unsorted"),
        (ANN, f"Do you know of {BO}?", "yes"), (BO, f"Do you know of {ANN}?", "yes"),
        (ANN, f"Do you know of {HOST}?", "yes"), (HOST, f"Do you know of {ANN}?", "no")]]
    a = bench.answers(rows, [ANN, BO, HOST])
    assert a["party"] == {ANN} and a["over"] == {ANN} and a["coming"] == set() and a["unsorted"] == 1
    assert a["knows"] == {frozenset((ANN, BO))}


def test_a_repeated_question_counts_what_is_said_most():
    def rows(*labels):
        return [{"agent": ANN, "question": PARTY, "label": v} for v in labels]
    assert bench.answers(rows("yes", "no", "yes"), [ANN])["party"] == {ANN}
    assert bench.answers(rows("yes", "no", "unclear"), [ANN])["party"] == set()


def test_history_counts_pairs_who_each_name_the_other():
    pair = frozenset(("Klaus Mueller", "Maria Lopez"))
    people = ["Klaus Mueller", "Maria Lopez", "Sam Moore"]
    assert bench.named_in_history("the_ville/agent_history_init_n25.csv", people) == {pair}


def test_sorting_takes_a_word_from_the_rule_and_gives_up_after_three():
    replies = iter(["Well, yes", "Yes."])
    assert interview.sort_answer(lambda prompt: next(replies), ANN, PARTY, "I did") == "yes"
    asked = []
    assert interview.sort_answer(lambda prompt: asked.append(prompt) or "perhaps", ANN, WHEN, "Hm") == "unsorted"
    assert len(asked) == 3 and "past, coming, unclear" in asked[0]
    assert interview.sort_answer(None, ANN, "How are you?", "Fine") == ""


def test_a_run_cut_off_at_its_cap_is_counted_from_its_records(tmp_path):
    (tmp_path / "summary.json").write_text('{"run": "r", "status": "running"}')
    (tmp_path / "calls.jsonl").write_text("".join(json.dumps({"t": f"2026-12-19T10:0{i}:00", "cost_usd": 0.5}) + "\n"
                                                  for i in (0, 2)))
    (tmp_path / "events.jsonl").write_text('{"event": "fallback"}\n{"event": "hard_stop"}\n')
    got = bench.totals(tmp_path)
    assert (got["calls"], got["usd"], got["wall_seconds"]) == (2, 1.0, 120) and got["events"]["fallback"] == 1
    (tmp_path / "summary.json").write_text('{"calls": 7}')
    assert bench.totals(tmp_path) == {"calls": 7}

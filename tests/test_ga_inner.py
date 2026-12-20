"""What people want and agree to (cognitive_modules/inner.py), without a model."""

import datetime as dt
import json
import types

import pytest
from test_ga_robust import theirs  # noqa: F401  (a fixture)

from lab.ga import run as ga_run

ANN, BO = "Ann Lee", "Bo Kim"


@pytest.fixture
def inner(theirs, monkeypatch):  # noqa: F811
    import importlib

    mod = importlib.import_module("persona.cognitive_modules.inner")
    mod.seen = []
    monkeypatch.setattr(mod.ga_hook, "event", lambda kind, **f: mod.seen.append((kind, f)))
    return mod


def someone(name, when="2023-02-13 12:00:00", tile=(0, 0), schedule=None):
    s = types.SimpleNamespace(
        name=name, curr_time=dt.datetime.fromisoformat(when), curr_tile=tile, chat_place="Cafe", chatting_with=None,
        act_address="x", act_description="reading", act_start_time=dt.datetime.fromisoformat(when), act_duration=120, currently=f"{name} is busy.",
        f_daily_schedule=schedule or [["sleeping", 420], ["working", 600], ["relaxing", 240], ["sleeping", 180]],
        inner={"wants": "peace", "hides": "a secret", "stands": {}, "where": {}, "dates": []},
        get_str_firstname=lambda: name.split()[0], get_str_iss=lambda: f"Name: {name}")
    return types.SimpleNamespace(name=name, scratch=s, s_mem=types.SimpleNamespace(tree={"ville": {"Cafe": {}, "Park": {}}}),
                                 a_mem=types.SimpleNamespace(seq_event=[], seq_thought=[], seq_chat=[]))


MAZE = types.SimpleNamespace(access_tile=lambda t: {"sector": {0: "Cafe", 1: "Park"}[t[0]], "arena": "room"})


def replies(inner, monkeypatch, *texts):
    texts = list(texts)
    asked = []
    monkeypatch.setattr(inner.ga_hook, "chat", lambda prompt: asked.append(prompt) or texts.pop(0))
    return asked


def test_an_appointment_is_cut_into_the_day_and_the_day_keeps_its_length(inner):
    day = [["sleeping", 420], ["working", 600], ["relaxing", 240], ["sleeping", 180]]
    got = inner.cut_in(day, 900, 1030, "meeting Bo")
    assert got == [["sleeping", 420], ["working", 480], ["meeting Bo", 130], ["relaxing", 230], ["sleeping", 180]]
    assert sum(d for _, d in inner.cut_in([["sleeping", 60]], 100, 130, "x")) == 130
    inside = inner.cut_in(day, 600, 660, "x")
    assert inside[1:4] == [["working", 180], ["x", 60], ["working", 360]]


def agreed(**k):
    return {"what": "having coffee", "day": "2023-02-13", "from": "15:00", "to": "16:00", "place": "Cafe", "sure": True, **k}


def test_both_hold_what_they_agreed_and_it_enters_the_day_once(inner, monkeypatch):
    a, b = someone(ANN), someone(BO)
    replies(inner, monkeypatch, "Sure: " + json.dumps({"agreed": [
        agreed(), agreed(place="the moon"), agreed(day="2023-02-12"), agreed(day="soon")]}))
    inner.agree(MAZE, a, b, [[ANN, "Coffee at three?"], [BO, "Yes."]])
    assert [d["with"] for d in a.scratch.inner["dates"]] == [[BO]] and b.scratch.inner["dates"][0]["with"] == [ANN]
    for _ in range(2):
        inner.overlay(a)
    assert a.scratch.f_daily_schedule[1:4] == [["working", 470], ["having coffee", 70], ["working", 60]]
    a.scratch.curr_time = dt.datetime(2023, 2, 13, 14, 55)
    assert inner.place_for(a, "having coffee (ordering)") == "Cafe" and inner.place_for(a, "working") is None


def test_the_current_action_ends_in_time(inner):
    a = someone(ANN, when="2023-02-13 13:00:00")   # two hours from 13:00
    inner.add_date(a, {"what": "seeing Bo", "day": "2023-02-13", "start": "14:00", "end": "14:30", "place": "Park",
                       "with": [BO], "why": "", "own": True, "sure": False})
    inner.overlay(a)
    assert a.scratch.act_duration == 50


def test_nobody_sets_out_to_see_whom_they_meet_then_anyway(inner):
    a = someone(ANN)
    lunch = {"what": "having lunch", "day": "2023-02-13", "start": "14:00", "end": "15:00", "place": "Cafe",
             "with": [BO], "why": "", "own": False, "sure": True}
    assert inner.add_date(a, lunch) and inner.add_date(a, {**lunch, "own": True, "start": "14:30"}) is None
    assert inner.add_date(a, {**lunch, "own": True, "start": "15:00", "end": "16:00"})


def test_one_party_is_one_appointment_with_all_its_guests(inner):
    a = someone(ANN)
    for who, sure in ((BO, False), ("Cy Poe", True)):
        inner.add_date(a, {"what": "holding the party", "day": "2023-02-14", "start": "17:00", "end": "19:00",
                           "place": "Cafe", "with": [who], "why": "", "own": False, "sure": sure})
    assert len(a.scratch.inner["dates"]) == 1
    assert a.scratch.inner["dates"][0]["with"] == [BO, "Cy Poe"] and a.scratch.inner["dates"][0]["sure"]


@pytest.mark.parametrize("bo_tile, told", [((0, 1), []), ((1, 0), ["Bo Kim did not turn up for having coffee"])])
def test_who_did_not_turn_up_is_remembered(inner, monkeypatch, bo_tile, told):
    import persona.cognitive_modules.reflect as reflect

    kept = []
    monkeypatch.setattr(reflect, "add_thoughts", lambda p, t: kept.extend(x for x, _ in t))
    a, b = someone(ANN, "2023-02-13 14:55:00"), someone(BO, "2023-02-13 14:55:00", tile=bo_tile)
    inner.add_date(a, {"what": "having coffee", "day": "2023-02-13", "start": "15:00", "end": "16:00", "place": "Cafe",
                       "with": [BO], "why": "", "own": False, "sure": True})
    for when in ("15:10", "16:00", "16:01"):
        a.scratch.curr_time = dt.datetime.fromisoformat(f"2023-02-13 {when}:00")
        inner.watch(a, MAZE, {ANN: a, BO: b})
    assert [k[:len(t)] for k, t in zip(kept, told)] == told and len(kept) == len(told)
    assert bool(a.scratch.inner["stands"].get(BO)) == bool(told)


def test_a_conversation_changes_the_sheet_and_a_bad_reply_does_not(inner, monkeypatch):
    a = someone(ANN)
    a.scratch.chatting_with = BO
    replies(inner, monkeypatch, "nonsense", json.dumps({
        "note": "Bo knows now.", "changed": {"stands": "Bo Kim, to Ann: He laughed.", "wants": "", "hides": ""}}))
    assert inner.after_talk(a, [[ANN, "I have a secret."]]) == ["Bo knows now."]
    assert a.scratch.inner["stands"] == {BO: "He laughed."} and a.scratch.inner["hides"] == ""
    assert a.scratch.inner["wants"] == "peace"
    replies(inner, monkeypatch, "no", "no", "no")
    assert inner.after_talk(a, []) == [] and a.scratch.inner["stands"] == {BO: "He laughed."}


def test_the_other_is_never_shown_what_one_hides(inner, monkeypatch):
    a, b = someone(ANN), someone(BO)
    b.scratch.inner["hides"] = "Bo stole the bike."
    b.scratch.act_description = "waiting"
    asked = replies(inner, monkeypatch, json.dumps({"thinks": "hm", "says": "Hi.", "ends": False}))
    assert inner.say(MAZE, a, b, {}, []) == ("Hi.", False)
    assert "a secret" in asked[0] and "stole" not in asked[0]


def test_the_morning_sets_out_to_see_someone(inner, monkeypatch):
    a = someone(ANN, "2023-02-13 00:00:00")
    a.scratch.inner["where"] = {BO: "in the park"}
    inner.add_date(a, {"what": "having coffee", "day": "2023-02-13", "start": "15:00", "end": "16:00", "place": "Cafe",
                       "with": [BO], "why": "", "own": False, "sure": True})
    replies(inner, monkeypatch, json.dumps({"not_keeping": [{"number": 1, "why": "too angry"}], "does": [
        {"do": "walking in the park", "why": "to tell Bo", "with": BO, "place": "Park", "from": "09:00", "to": "10:00"}]}))
    inner.morning(a)
    assert [x for x, _ in a.scratch.f_daily_schedule].count("walking in the park") == 1
    assert "having coffee" not in [x for x, _ in a.scratch.f_daily_schedule]


def test_the_sheet_names_only_people_in_town(tmp_path):
    for n in (ANN, BO):
        (tmp_path / "personas" / n / "bootstrap_memory").mkdir(parents=True)
        (tmp_path / "personas" / n / "bootstrap_memory" / "scratch.json").write_text("{}")
    (tmp_path / "reverie").mkdir()
    (tmp_path / "reverie" / "meta.json").write_text(json.dumps({"persona_names": [ANN, BO]}))
    sheet = {"wants": "w", "stands": {BO: "fine", "Cy Poe": "gone"}}
    ga_run.add_inner(tmp_path, {"people": {ANN: sheet, BO: {"wants": "v"}}, "where": {ANN: "home", "Cy Poe": "away"}})
    got = json.loads((tmp_path / "personas" / ANN / "bootstrap_memory" / "scratch.json").read_text())["inner"]
    assert got["stands"] == {BO: "fine"} and got["where"] == {} and got["dates"] == []


def test_a_revised_schedule_is_as_long_as_what_it_replaces(theirs):  # noqa: F811
    import importlib

    same = importlib.import_module("persona.cognitive_modules.plan").same_length
    replaced = [["reading", 94], ["sharing ideas", 180]]  # the window ends 26 minutes into the last block
    assert same([["reading", 90], ["talking", 4], ["sharing ideas", 26]], replaced) == [
        ["reading", 90], ["talking", 4], ["sharing ideas", 180]]
    assert same([["reading", 100]], replaced) == [["reading", 100], ["sharing ideas", 174]]
    assert same([["reading", 200], ["sharing ideas", 80], ["x", 4]], replaced) == [["reading", 200], ["sharing ideas", 74]]


def promise(inner, p, by, to, what="to tell Cy tonight", until="2023-02-13 20:00", avoid=""):
    return inner.add_word(p, by, to, what, until, avoid)


def test_a_promise_is_held_by_both_and_only_once(inner, monkeypatch):
    a, b = someone(ANN), someone(BO)
    said = json.dumps({"agreed": [], "promised": [
        {"who": BO, "what": "to tell Cy tonight.", "until": "2023-02-13 20:00"},
        {"who": BO, "what": "to be early", "until": "2023-02-12"}, {"who": "Cy Poe", "what": "x", "until": "2023-02-14"}]})
    replies(inner, monkeypatch, said, said)
    for _ in range(2):
        inner.agree(MAZE, a, b, [])
    assert [w["what"] for w in a.scratch.inner["words"]] == ["to tell Cy tonight"]
    assert "Bo has promised Ann Lee: to tell Cy tonight" in inner.private(b, "Cy Poe")
    assert "Bo Kim has promised Ann: to tell Cy tonight" in inner.private(a, "Cy Poe")


def test_the_one_who_was_promised_is_left_wondering(inner):
    a = someone(ANN)
    promise(inner, a, BO, ANN)
    a.scratch.curr_time = dt.datetime(2023, 2, 14, 9)
    inner.reckon(a)
    assert "does not know whether it was kept" in inner.private(a)
    a.scratch.curr_time = dt.datetime(2023, 2, 16, 9)
    assert inner.open_words(a) == []


@pytest.mark.parametrize("kept, told", [(True, 0), (False, 1)])
def test_a_broken_promise_becomes_a_memory_of_the_one_who_broke_it(inner, monkeypatch, kept, told):
    import persona.cognitive_modules.reflect as reflect

    notes = []
    monkeypatch.setattr(reflect, "add_thoughts", lambda p, t: notes.extend(x for x, _ in t))
    monkeypatch.setattr(inner, "new_retrieve", lambda *a: {})
    b = someone(BO)
    promise(inner, b, BO, ANN)
    replies(inner, monkeypatch, json.dumps({"kept": kept, "how": "Bo forgot."}))
    inner.reckon(b)
    assert b.scratch.inner["words"][0]["state"] == "open"
    b.scratch.curr_time = dt.datetime(2023, 2, 13, 20)
    inner.reckon(b)
    inner.reckon(b)   # asks once
    assert b.scratch.inner["words"][0]["state"] == ("kept" if kept else "broken") and len(notes) == told


def test_after_a_quarrel_one_keeps_away_and_goes_to_a_friend(inner, monkeypatch):
    a, b = someone(ANN), someone(BO)
    a.scratch.inner["where"] = {BO: "in the park", "Cy Poe": "in the park"}
    a.scratch.chatting_with = BO
    promise(inner, a, BO, ANN)
    reply = json.dumps({"note": "Bo lied.", "settled": [{"number": 1, "how": "broken"}, {"number": 7, "how": "kept"}],
                        "decides": [{"what": "to keep away from Bo", "until": "2023-02-14", "avoid": BO}],
                        "does": [{"do": "sitting in the park", "why": "to tell Cy", "with": "Cy Poe", "place": "Park",
                                  "day": "2023-02-13", "from": "14:00", "to": "15:00"}]})
    replies(inner, monkeypatch, reply, reply)
    inner.after_talk(a, [])
    assert a.scratch.inner["words"][0]["state"] == "broken" and inner.avoids(a, b) and not inner.avoids(b, a)
    assert "sitting in the park" in [x for x, _ in a.scratch.f_daily_schedule]
    inner.after_talk(a, [])     # one errand at a time
    assert len(a.scratch.inner["dates"]) == 1
    a.scratch.curr_time = dt.datetime(2023, 2, 15, 1)
    assert not inner.avoids(a, b)


def test_a_promise_not_to_is_not_kept_before_its_time(inner, monkeypatch):
    a = someone(ANN)
    a.scratch.chatting_with = BO
    promise(inner, a, ANN, BO, what="not to tell Cy")
    replies(inner, monkeypatch, json.dumps({"note": "n", "settled": [{"number": 1, "how": "kept"}]}))
    inner.after_talk(a, [])
    assert a.scratch.inner["words"][0]["state"] == "open"


def test_how_a_notice_ended_is_learned_where_it_hangs(inner, monkeypatch):
    import persona.cognitive_modules.reflect as reflect

    kept = []
    monkeypatch.setattr(reflect, "add_thoughts", lambda p, t: kept.append((p.name, t[0][0])))
    monkeypatch.setattr(inner, "new_retrieve", lambda *a: {})
    notice = {"text": "The list closes at 15:00.", "until": "2023-02-13 15:00", "place": "Cafe", "who": [BO],
              "did": "sign the list", "result": None, "known": False}
    people = {n: someone(n, "2023-02-13 14:59:00", tile=(1, 0)) for n in (ANN, BO)}
    for p in people.values():
        p.scratch.inner["notices"] = [dict(notice)]
    asked = replies(inner, monkeypatch, json.dumps({"did": True, "how": "Bo signed."}))

    def step(when):
        for p in people.values():
            p.scratch.curr_time = dt.datetime.fromisoformat(f"2023-02-13 {when}:00")
            inner.watch(p, MAZE, people)
    step("14:59")
    assert not asked and "The whole town knows, Ann too" in inner.private(people[ANN])
    step("15:00")
    assert len(asked) == 1 and kept == [(BO, "Bo Kim did sign the list.")]
    assert "has not heard how it ended" in inner.private(people[ANN])
    people[ANN].scratch.curr_tile = (0, 0)
    step("15:10")
    step("15:20")
    assert [n for n, _ in kept] == [BO, ANN] and "Bo Kim did sign the list" in inner.private(people[ANN])

"""Generative Agents: calls made at once or ahead of time ask the same
questions, and a town of fewer people knows nobody who is not there."""

import copy
import datetime as dt
import importlib
import json
import random
import shutil
import types
from concurrent.futures import ThreadPoolExecutor

import pytest

from lab.ga import run as ga_run


@pytest.fixture
def town(monkeypatch, tmp_path):
    """Their modules, one awake persona in their map, and a model whose
    replies depend only on the prompt. `asked` collects the prompts sent."""
    for p in (str(ga_run.HERE), str(ga_run.BACKEND)):
        monkeypatch.syspath_prepend(p)
    monkeypatch.chdir(ga_run.BACKEND)
    hook = importlib.import_module("ga_hook")
    plan = importlib.import_module("persona.cognitive_modules.plan")
    persona_mod = importlib.import_module("persona.persona")
    maze_mod = importlib.import_module("maze")
    asked = []

    def send(kind, role, request, reserve):
        prompt = request["messages"][-1]["content"]
        asked.append(prompt)
        text = ('{"output": "busy"}' if kind == "chat" else
                "{Hobbs Cafe}" if "Area options" in prompt and "Hobbs Cafe" in prompt else "cafe}")
        msg = types.SimpleNamespace(message=types.SimpleNamespace(content=text), finish_reason="stop")
        return types.SimpleNamespace(choices=[msg], usage=None, model="m"), [], 1, ""

    role = {"model": "m", "instruction": "go on", "max_output_tokens": 10}
    files = {k: open(tmp_path / k, "w") for k in ("calls", "events", "vectors")}
    monkeypatch.setattr(hook, "STATE", {
        "step": 1, "game_time": "t", "n": 0, "totals": {}, "variants": {}, "ledgers": [], "embedded": {},
        "ahead": {"made": 0, "used": 0}, "models": {"chat": role, "completion": role},
        "prices": {"m": {"input": 0, "output": 0}}, **files})
    monkeypatch.setattr(hook, "_send", send)
    folder = tmp_path / "isabella"
    shutil.copytree(ga_run.BASES / "base_the_ville_n25" / "personas" / "Isabella Rodriguez", folder)
    p = persona_mod.Persona("Isabella Rodriguez", str(folder))
    s = p.scratch
    s.curr_time = dt.datetime(2023, 2, 13, 9, 0)
    s.act_start_time, s.act_duration, s.curr_tile = s.curr_time, 30, (72, 14)
    s.act_address = "the Ville:Hobbs Cafe:cafe:behind the cafe counter"
    s.f_daily_schedule = [["sleeping", 480], ["opening", 90], ["serving", 30], ["lunch", 30], ["resting", 810]]
    s.f_daily_schedule_hourly_org = copy.deepcopy(s.f_daily_schedule)
    yield types.SimpleNamespace(hook=hook, plan=plan, p=p, maze=maze_mod.Maze("the_ville"), asked=asked,
                                events=tmp_path / "events")
    for f in files.values():
        f.close()


def act(town, p):
    random.seed(1)  # the runner gives both the same draws (lab/ga/parallel.py)
    town.plan._determine_action(p, town.maze)
    s = p.scratch
    return s.act_address, s.act_description, s.act_event, s.act_obj_description, s.f_daily_schedule


def test_an_action_foreseen_is_chosen_without_a_new_call(town):
    from lab.ga import parallel

    p, s = town.p, town.p.scratch
    end = parallel.action_end(s)
    assert end == dt.datetime(2023, 2, 13, 9, 30)
    before = copy.deepcopy(s.__dict__)
    other = parallel.ahead_of(p, s.curr_tile, end)
    foreseen = act(town, other)
    assert s.__dict__ == before  # the copy left the persona alone
    made = len(town.asked)
    assert made and town.hook.STATE["ahead"] == {"made": made, "used": 0}

    s.curr_time, p.foreseen = end, other.ahead
    assert act(town, p) == foreseen
    assert len(town.asked) == made and town.hook.STATE["ahead"]["used"] == made
    town.hook.STATE["events"].flush()
    assert sum('"ahead_used"' in x for x in town.events.read_text().splitlines()) == made


def test_a_changed_schedule_asks_again_and_used_replies_are_gone(town):
    from lab.ga import parallel

    p, s = town.p, town.p.scratch
    other = parallel.ahead_of(p, s.curr_tile, parallel.action_end(s))
    act(town, other)
    s.curr_time, p.foreseen = other.scratch.curr_time, other.ahead
    s.f_daily_schedule[2][0] = "talking to a customer"
    town.asked.clear()
    act(town, p)
    assert any("talking to a customer" in x for x in town.asked)
    p.foreseen = {("chat", "q", 10): [(7, "first"), (8, "second")]}
    town.asked.clear()

    def ask(persona):
        return town.hook.chat("q")
    assert [ask(p), ask(p)] == ["first", "second"] and not town.asked
    ask(p)
    assert town.asked == ["q"]


def test_calls_at_once_ask_and_give_the_same(town, monkeypatch):
    one = act(town, copy.deepcopy(town.p))
    asked = sorted(town.asked)
    town.asked.clear()
    with ThreadPoolExecutor(8) as pool:
        monkeypatch.setattr(town.plan, "map_calls", pool.map)
        assert act(town, copy.deepcopy(town.p)) == one
    assert sorted(town.asked) == asked


def test_an_event_is_rated_once_per_identity(town, monkeypatch):
    perceive = importlib.import_module("persona.cognitive_modules.perceive")
    rated = []
    monkeypatch.setattr(perceive, "run_gpt_prompt_event_poignancy", lambda p, d: rated.append(d) or [len(rated)])
    score = perceive.generate_poig_score
    assert [score(town.p, "event", x) for x in ("a", "b", "a")] == [1, 2, 1]
    town.p.scratch.curr_time += dt.timedelta(days=1)  # the identity names the date
    assert score(town.p, "event", "a") == 3


def test_relevance_is_the_cosine_and_follows_a_replaced_vector(town):
    retrieve = importlib.import_module("persona.cognitive_modules.retrieve")
    node = types.SimpleNamespace(node_id="n", embedding_key="k")
    p = types.SimpleNamespace(a_mem=types.SimpleNamespace(embeddings={"k": [1.0, 2.0]}, unit_embeddings={}))
    for vec in ([1.0, 2.0], [3.0, -1.0]):
        p.a_mem.embeddings["k"] = vec
        got = retrieve.extract_relevance(p, [node], "x", [0.5, 0.25])["n"]
        assert got == pytest.approx(retrieve.cos_sim(vec, [0.5, 0.25]))


def test_a_smaller_town_keeps_its_people_and_forgets_the_rest(tmp_path):
    sim = tmp_path / "sim"
    shutil.copytree(ga_run.BASES / "base_the_ville_n25", sim)
    people = ["Sam Moore", "Jennifer Moore", "Isabella Rodriguez"]
    ga_run.keep_people(sim, people)
    meta = json.loads((sim / "reverie" / "meta.json").read_text())
    assert meta["persona_names"] == ["Isabella Rodriguez", "Sam Moore", "Jennifer Moore"]
    assert sorted(d.name for d in (sim / "personas").iterdir()) == sorted(people)
    assert set(json.loads((sim / "environment" / "0.json").read_text())) == set(people)
    with pytest.raises(SystemExit, match="Nobody Known"):
        ga_run.keep_people(sim, ["Nobody Known"])


def test_whispers_about_the_absent_are_left_out():
    rows = [["Sam Moore", "You like stories; Adam Smith is a friend; Jennifer Moore is your wife; You know Haily Lin"],
            ["Jennifer Moore", "You paint"], ["Adam Smith", "You think"], ["Hailey Lin", "You write"]]
    assert ga_run.whispers_for(rows, ["Sam Moore", "Jennifer Moore"]) == [
        ["Sam Moore", "You like stories"], ["Sam Moore", "Jennifer Moore is your wife"], ["Jennifer Moore", "You paint"]]
    assert len(ga_run.whispers_for(rows, [r[0] for r in rows])) == 7


def test_memories_are_recalled_with_their_time_and_the_latest_is_most_recent(town):
    retrieve = importlib.import_module("persona.cognitive_modules.retrieve")
    old, new = (types.SimpleNamespace(node_id=k, created=dt.datetime(2023, 2, d, 17, 5), embedding_key="the party is "
                                      "tomorrow") for k, d in (("old", 13), ("new", 14)))
    assert retrieve.recall(old) == "[Monday February 13, 5:05 PM] the party is tomorrow"
    got = retrieve.extract_recency(town.p, [old, new])
    assert got["new"] > got["old"]


def test_a_conversation_knows_the_hour_and_the_last_talk_of_the_day(town, monkeypatch):
    converse = importlib.import_module("persona.cognitive_modules.converse")
    p, s = town.p, town.p.scratch
    s.curr_time, s.act_description = dt.datetime(2023, 2, 14, 17, 10), "hosting"
    other = types.SimpleNamespace(scratch=types.SimpleNamespace(name="Sam Moore", act_description="sitting"))

    def talked(who, hours_ago):
        return types.SimpleNamespace(object=who, description=f"conversing with {who} about tea.",
                                     created=s.curr_time - dt.timedelta(hours=hours_ago))
    def prompt(*chats):  # newest first, as they keep them
        p.a_mem.seq_chat = list(chats)
        town.asked.clear()
        converse.generate_one_utterance(town.maze, p, other, {}, [])
        return town.asked[0]
    asked = prompt(talked("Sam Moore", 2), talked("Maria Lopez", 30))
    assert "It is Tuesday February 14, 5:10 PM." in asked and "120 minutes ago" in asked
    assert "minutes ago" not in prompt(talked("Maria Lopez", 1), talked("Sam Moore", 9))


def test_what_is_still_going_on_is_not_stored_again_within_the_hour(town):
    a, now = town.p.a_mem, town.p.scratch.curr_time
    desk = ("the Ville:cafe:desk", "is", "used")

    def store(spo, when):
        a.add_event(when, None, *spo, "desk is used", {"desk"}, 1, ("desk is used", [1.0]), [])
    store(desk, now)
    for i in range(9):  # more than the 8 latest they look at
        store((f"the Ville:cafe:cup {i}", "is", "used"), now)
    later = [now + dt.timedelta(minutes=m) for m in (1, 59, 60)]
    assert [a.is_new_event(desk, t, 8) for t in later] == [False, False, True]
    assert a.is_new_event(("the Ville:cafe:desk", "is", "broken"), now, 8)


def test_habits_of_the_history_file_reach_the_lifestyle(tmp_path):
    rows = ga_run.history_rows("the_ville/agent_history_init_n25.csv")
    habits = ga_run.habits_for(ga_run.whispers_for(rows, [r[0] for r in rows]))
    assert habits["Tom Moreno"] == "Tom Moreno frequents The Rose and Crown Pub at night."
    assert habits["Latoya Williams"] == ("Latoya Williams sometimes spends time at The Rose and Crown Pub when it's "
                                         "late.")
    assert "John Lin" not in habits and all(" you" not in h for h in habits.values())
    sim = tmp_path / "sim"
    shutil.copytree(ga_run.BASES / "base_the_ville_n25", sim)
    ga_run.add_habits(sim, {"Tom Moreno": habits["Tom Moreno"]})
    scratch = json.loads((sim / "personas" / "Tom Moreno" / "bootstrap_memory" / "scratch.json").read_text())
    assert scratch["lifestyle"].endswith("eats dinner around 5pm. Tom Moreno frequents The Rose and Crown Pub at night.")

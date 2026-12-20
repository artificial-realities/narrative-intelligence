"""Generative Agents: splitting the day, reading replies, and going on after
a crash. Their code runs as it is, with a fake model."""

import datetime as dt
import importlib
import json
import os
import subprocess
import sys
import time
import types

import pytest
import yaml

from lab.budget import Ledger
from lab.ga import analyze
from lab.ga import run as ga_run

COUNTER = "working at the counter"


@pytest.fixture
def theirs(monkeypatch):
    """Their modules, importable, with no model behind them."""
    for p in (str(ga_run.HERE), str(ga_run.BACKEND)):
        monkeypatch.syspath_prepend(p)
    monkeypatch.chdir(ga_run.BACKEND)  # their templates are read relative to here
    hook = importlib.import_module("ga_hook")
    monkeypatch.setattr(hook, "STATE", {"step": None, "game_time": None, "n": 0, "totals": {}})
    plan = importlib.import_module("persona.cognitive_modules.plan")
    prompts = importlib.import_module("persona.prompt_template.run_gpt_prompt")
    return types.SimpleNamespace(hook=hook, plan=plan, prompts=prompts)


def person(schedule, hourly, now="16:33"):
    h, m = map(int, now.split(":"))
    s = types.SimpleNamespace(
        name="Isabella Rodriguez", f_daily_schedule=schedule, f_daily_schedule_hourly_org=hourly,
        curr_time=dt.datetime(2023, 2, 13, h, m), get_str_iss=lambda: "Name: Isabella",
        get_str_firstname=lambda: "Isabella", get_f_daily_schedule_hourly_org_index=lambda: 1)
    return types.SimpleNamespace(name=s.name, scratch=s)


def lines(*items):
    """A reply to the task decomposition prompt: its first line has no number."""
    out, left = [], sum(d for _, d in items)
    for i, (task, dur) in enumerate(items):
        left -= dur
        out.append(("" if i == 0 else f"{i + 1}) Isabella is ") + f"{task}. (duration in minutes: {dur}, "
                   f"minutes left: {left})")
    return "\n".join(out)


def test_a_long_shift_is_split_two_hours_at_a_time(theirs, monkeypatch):
    asked = []

    def decomp(persona, task, duration, start_min=None):
        asked.append((task, duration, start_min))
        return [[f"{task} (serving)", 30], [f"{task} (tidying)", duration - 30]]

    monkeypatch.setattr(theirs.plan, "generate_task_decomp", decomp)
    hourly = [["sleeping", 540], [COUNTER, 660], ["closing", 60]]
    p = person([list(x) for x in hourly], hourly)
    theirs.plan.split_block(p, 1)
    assert asked == [(COUNTER, 120, 540)]
    assert p.scratch.f_daily_schedule == [["sleeping", 540], [f"{COUNTER} (serving)", 30],
                                          [f"{COUNTER} (tidying)", 90], [COUNTER, 540], ["closing", 60]]
    theirs.plan.split_block(p, 2)  # a subtask of 90 minutes stays as it is
    theirs.plan.split_block(p, 0)  # so does sleep
    assert len(asked) == 1
    theirs.plan.split_block(p, 3)
    assert asked[1] == (COUNTER, 120, 660)
    assert sum(d for _, d in p.scratch.f_daily_schedule) == 1260


def test_a_remainder_too_short_to_split_goes_with_the_block(theirs, monkeypatch):
    asked = []
    monkeypatch.setattr(theirs.plan, "generate_task_decomp",
                        lambda p, t, d, s=None: asked.append(d) or [[f"{t} (x)", d]])
    theirs.plan.split_block(person([["reading", 150]], [["reading", 150]]), 0)
    assert asked == [150]


def test_a_stretched_last_subtask_goes_back_to_its_block(theirs, monkeypatch):
    """The saved 25-person town has Isabella serving one order for 430 minutes."""
    asked = []
    monkeypatch.setattr(theirs.plan, "generate_task_decomp",
                        lambda p, t, d, s=None: asked.append((t, d)) or [[f"{t} (x)", d]])
    p = person([["a", 768], [f"{COUNTER} (serving the order)", 430]], [["a", 540], [COUNTER, 660]])
    theirs.plan.split_block(p, 1)
    assert asked == [(COUNTER, 120)]
    assert p.scratch.f_daily_schedule[1:] == [[f"{COUNTER} (x)", 120], [COUNTER, 310]]


@pytest.mark.parametrize("reply, tries", [("", 5), ("I'm sorry, I can't help with that.", 5),
                                          ("TOKEN LIMIT EXCEEDED", 5), ("serving. (duration in minutes:", 5),
                                          ("serving. (duration in minutes: 0, minutes left: 0)", 5)])
def test_an_unusable_task_list_is_retried_then_the_block_stays_whole(theirs, monkeypatch, reply, tries):
    calls = []
    monkeypatch.setattr(theirs.hook, "complete", lambda prompt, params: calls.append(prompt) or reply)
    day = [["sleeping", 540], [COUNTER, 120], ["closing", 60], ["dinner", 60]]
    p = person(day, day)
    assert theirs.plan.generate_task_decomp(p, COUNTER, 120, 540) == [[COUNTER, 120]]
    assert len(calls) == tries
    assert "from 09:00AM ~ 11:00AM (total duration in minutes 120)" in calls[0]


@pytest.mark.parametrize("items, want", [
    ([("serving", 60), ("tidying", 60)], [["serving", 60], ["tidying", 60]]),
    ([("serving", 200)], [["serving", 120]]),                      # longer than the block
    ([("serving", 60), ("tidying", 90)], [["serving", 60], ["tidying", 60]]),
    ([("serving", 60), ("tidying", 15)], [["serving", 60], ["tidying", 60]]),  # short: the last one fills
])
def test_task_lists_always_fill_the_block_exactly(theirs, monkeypatch, items, want):
    monkeypatch.setattr(theirs.hook, "complete", lambda prompt, params: lines(*items))
    p = person([["sleeping", 540], [COUNTER, 120]], [["sleeping", 540], [COUNTER, 120]])
    assert theirs.plan.generate_task_decomp(p, COUNTER, 120, 540) == [[f"{COUNTER} ({t})", d] for t, d in want]


def test_event_triples_keep_commas_and_drop_empty_pieces(theirs, monkeypatch):
    p = person([], [])
    for reply, want in [("is, cooking)", ("is", "cooking")), (", work, shift)", ("work", "shift")),
                        ("stock, cups, napkins, and lids)", ("stock", "cups, napkins, and lids")),
                        ("workspace)", ("is", "idle"))]:
        monkeypatch.setattr(theirs.hook, "complete", lambda prompt, params, r=reply: r)
        assert theirs.prompts.run_gpt_prompt_event_triple("x", p)[0][1:] == want


def test_reflection_takes_a_json_list_and_skips_a_cut_off_insight(theirs, monkeypatch):
    p = person([], [])
    for out in (["Who is she?", "What's next?"], '["Who is she?", "What\'s next?"]'):
        monkeypatch.setattr(theirs.hook, "chat", lambda prompt, o=out: json.dumps({"output": o}))
        assert theirs.prompts.run_gpt_prompt_focal_pt(p, "s", 3)[0] == ["Who is she?", "What's next?"]
    reply = " Ann likes tea. A lot (because of 1, 2)\n2. Bo is Dr. Li's friend (because of 3)\n3. Ann is"
    monkeypatch.setattr(theirs.hook, "complete", lambda prompt, params: reply)
    assert theirs.prompts.run_gpt_prompt_insight_and_guidance(p, "s", 5)[0] == {
        "Ann likes tea. A lot": [1, 2], "Bo is Dr. Li's friend": [3]}
    reflect = importlib.import_module("persona.cognitive_modules.reflect")
    nodes = [types.SimpleNamespace(embedding_key=k, node_id=f"node_{k}", created=dt.datetime(2023, 2, 13)) for k in "abc"]
    assert reflect.generate_insights_and_evidence(p, nodes) == {
        "Ann likes tea. A lot": ["node_b", "node_c"], "Bo is Dr. Li's friend": []}
    monkeypatch.setattr(theirs.hook, "complete", lambda prompt, params: "no idea")
    assert reflect.generate_insights_and_evidence(p, nodes) == {}


def test_a_chat_that_was_never_stored_does_not_stop_its_reflection(theirs, monkeypatch):
    reflect = importlib.import_module("persona.cognitive_modules.reflect")
    seen = []
    for name, value in {"reflection_trigger": False, "generate_memo_on_convo": "met Bo", "generate_action_event_triple": ("a", "b", "c"),
                        "generate_poig_score": 3, "get_embedding": [0.0]}.items():
        monkeypatch.setattr(reflect, name, lambda *a, v=value: v)
    monkeypatch.setattr(reflect, "generate_planning_thought_on_convo", lambda p, text: seen.append(text) or "see Bo")
    now, kept = dt.datetime(2023, 2, 13, 14, 43, 50), []
    p = types.SimpleNamespace(
        scratch=types.SimpleNamespace(name="Ann", curr_time=now, chatting_end_time=now + dt.timedelta(seconds=10),
                                      chatting_with="Bo", chat=[["Bo", "Hi"]], chat_place="Hobbs Cafe"),
        a_mem=types.SimpleNamespace(get_last_chat=lambda name: False, add_thought=lambda *a: kept.append(a)))
    reflect.reflect(p)
    assert [(a[5], a[-1]) for a in kept] == [("For Ann's planning: see Bo", []), ("Ann met Bo", [])]
    assert "at Hobbs Cafe)" in seen[0].splitlines()[0]   # the notes know where they talked


# -- the runner ---------------------------------------------------------------

# Runs lab.ga.run in its own process (their modules fix the storage folder on
# import) with a model that says nothing useful, so their fail-safes carry the
# day, and an error the first time each step in CRASH is reached ("always":
# every time).
DRIVER = """
import json, os, sys
from lab.ga import run as r
sys.path[:0] = [str(r.BACKEND), str(r.HERE)]
r.load_env = lambda: None
import ga_hook
ga_hook.complete = lambda prompt, params: "x"
ga_hook.chat = lambda prompt: "x"
ga_hook.embed = lambda text: [1.0, 0.5, 0.25]
crash, always = json.loads(os.environ["CRASH"]), "ALWAYS" in os.environ
set_step = ga_hook.set_step
def stepping(step, game_time):
    if step == int(os.environ.get("CTRL_C", -1)):
        os.kill(os.getpid(), 2)
    if step in crash:
        if not always:
            crash.remove(step)
        raise ValueError("a reply nobody foresaw")
    set_step(step, game_time)
ga_hook.set_step = stepping
r.main()
"""


def simulate(tmp_path, *argv, crash=(), always=False, ctrl_c=-1):
    runs = tmp_path / "runs"
    if not runs.exists():
        (runs / "ledgers").mkdir(parents=True)
        Ledger(runs / "ledgers" / "t.jsonl", 1.0)
    before = set(runs.glob("*-t"))
    env = {**os.environ, "LAB_RUNS": str(runs), "OPENAI_API_KEY": "not-a-key", "CRASH": json.dumps(list(crash)),
           "CTRL_C": str(ctrl_c),
           **({"ALWAYS": "1"} if always else {})}
    p = subprocess.run([sys.executable, "-c", DRIVER, *map(str, argv)], cwd=ga_run.REPO, env=env,
                       capture_output=True, text=True, timeout=300)
    new = set(runs.glob("*-t")) - before
    assert len(new) == 1, p.stderr[-3000:]
    run = new.pop()
    return run, json.loads((run / "summary.json").read_text())


def config(tmp_path, **over):
    cfg = {"name": "t", "fork": "base_the_ville_isabella_maria_klaus", "steps": 12, "checkpoint_every": 4,
           "parallel": 3, "budget_usd": 1.0, "ledger": "t", "models": {}, "prices": {}, **over}
    f = tmp_path / "config.yaml"
    f.write_text(yaml.safe_dump(cfg))
    return f


def steps_of(run):
    return [json.loads(x)["step"] for x in (run / "steps.jsonl").read_text().splitlines()]


def test_a_crash_goes_back_to_the_last_save_and_the_run_finishes(tmp_path):
    run, summary = simulate(tmp_path, config(tmp_path), crash=[2, 10])
    assert summary["status"] == "finished" and summary["restarts"] == 2
    assert steps_of(run) == list(range(12)) and summary["end_step"] == 12
    restarts = [json.loads(x) for x in (run / "events.jsonl").read_text().splitlines() if '"restart"' in x]
    assert [(e["from_step"], e["crashed_at"], e["steps_lost"]) for e in restarts] == [(0, 2, 2), (8, 10, 2)]
    assert ga_run.saved_step(analyze.sim_of(run)) == 12
    assert (run / "traceback.txt").read_text().count("\nValueError: a reply nobody foresaw") == 2


def test_a_crash_that_repeats_ends_the_run_and_resume_goes_on_from_its_save(tmp_path):
    run, summary = simulate(tmp_path, config(tmp_path), crash=[6], always=True)
    assert summary["status"].startswith("crashed: ValueError") and summary["restarts"] == ga_run.MAX_TRIES - 1
    assert ga_run.saved_step(analyze.sim_of(run)) == 4
    time.sleep(1.1)  # run folders are named by the second
    more, summary = simulate(tmp_path, "--resume", run.name, "--steps", "3")
    assert steps_of(more) == [4, 5, 6] and summary["status"] == "finished"
    time.sleep(1.1)
    last, summary = simulate(tmp_path, "--resume", more.name)  # to where the first config wanted to go
    assert steps_of(last) == [7, 8, 9, 10, 11] and summary["end_step"] == 12
    with pytest.raises(SystemExit, match="already reached"):
        ga_run.resumed_config(last)


def test_ctrl_c_saves_the_step_it_is_on(tmp_path):
    run, summary = simulate(tmp_path, config(tmp_path), ctrl_c=5)
    assert summary["status"] == "stopped" and steps_of(run) == list(range(6))
    assert ga_run.saved_step(analyze.sim_of(run)) == 6


def test_a_reply_that_hit_the_output_limit_is_asked_again(theirs, monkeypatch):
    import httpx
    import openai

    def refuse(message):
        r = httpx.Response(400, request=httpx.Request("POST", "http://x"))
        return openai.BadRequestError(message, response=r, body=None)

    replies, stops = [refuse("Could not finish the message because max_tokens or model output limit was reached."), "ok",
                      refuse("bad model")], []

    def create(**request):
        got = replies.pop(0)
        if isinstance(got, Exception):
            raise got
        return got
    client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create)))
    client.with_options = lambda **k: client

    class Stopped(Exception):
        pass

    def stop(reason):
        stops.append(reason)
        raise Stopped
    for name, value in {"_reserve": lambda *a: [], "_settle": lambda *a: None, "_stop": stop}.items():
        monkeypatch.setattr(theirs.hook, name, value)
    monkeypatch.setattr(theirs.hook.time, "sleep", lambda s: None)
    monkeypatch.setitem(theirs.hook.STATE, "client", client)
    monkeypatch.setitem(theirs.hook.STATE, "step", 0)
    assert theirs.hook._send("chat", {"retries": 2}, {}, 0.1)[0] == "ok" and not stops
    with pytest.raises(Stopped):
        theirs.hook._send("chat", {"retries": 2}, {}, 0.1)
    assert "bad model" in stops[0]

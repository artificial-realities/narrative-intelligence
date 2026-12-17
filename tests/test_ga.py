"""Offline checks of the Generative Agents harness (lab/ga)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lab" / "ga"))

import ga_hook  # noqa: E402

from lab.ga import analyze  # noqa: E402


def test_drop_echo_removes_a_restated_prompt_tail():
    assert ga_hook._drop_echo("list:\n1) Klaus is", "1) Klaus is turning off") == " turning off"
    assert ga_hook._drop_echo("Activity: Isabella is", "Isabella is sleeping") == " sleeping"
    assert ga_hook._drop_echo("insights:\n1.", "1. Ann is kind") == " Ann is kind"
    assert ga_hook._drop_echo("Activity: Klaus is", "is reading") == " reading"


def test_drop_echo_leaves_a_true_continuation():
    assert ga_hook._drop_echo("the following area: {", "Hobbs Cafe}") == "Hobbs Cafe}"
    assert ga_hook._drop_echo("Activity: Klaus is", "reading") == "reading"
    assert ga_hook._drop_echo("", "x") == "x"


def test_stop_sequences_cut_at_the_first():
    assert ga_hook._truncate_at_stop("7am\nand more", ["\n"]) == "7am"
    assert ga_hook._truncate_at_stop("a, b) c", [")", ","]) == "a"
    assert ga_hook._truncate_at_stop("abc", None) == "abc"
    assert ga_hook._truncate_at_stop("a\"b", "\"") == "a"


def test_cost_counts_cached_and_written_tokens_at_their_prices():
    ga_hook.STATE["prices"] = {"m": {"input": 1.0, "cached_input": 0.1, "cache_write": 1.25, "output": 5.0}}
    usd = ga_hook._cost("m", {"input": 1000, "cached": 200, "cache_write": 100, "output": 10})
    assert abs(usd - (700 * 1.0 + 200 * 0.1 + 100 * 1.25 + 10 * 5.0) / 1e6) < 1e-12


def node(i, kind, s, p, o, d, created="2023-02-13 08:00:00"):
    return {"node_count": i, "type": kind, "subject": s, "predicate": p, "object": o, "description": d,
            "created": created}


def test_memory_counts_object_states_and_idleness_as_noise():
    nodes = [node(1, "event", "the Ville:cafe:bed", "is", "idle", "bed is idle"),
             node(2, "event", "Ann", "is", "idle", "Ann is idle"),
             node(3, "event", "Ann", "is", "cooking", "Ann is cooking"),
             node(4, "thought", "Ann", "be", "kind", "Ann is kind")]
    m = analyze.memory(nodes)
    assert m["noise"] == 2 and m["total"] == 4 and m["thought"] == 1


def test_thoughts_count_exact_and_near_repeats_and_skip_plans():
    nodes = [node(1, "thought", "Ann", "plan", "Monday", "This is Ann's plan"),
             node(2, "thought", "Ann", "be", "x", "Ann is a regular at Hobbs Cafe"),
             node(3, "thought", "Ann", "be", "x", "Ann is a regular at Hobbs Cafe."),
             node(4, "thought", "Ann", "be", "x", "Ann is a loyal regular at Hobbs Cafe"),
             node(5, "thought", "Ann", "be", "x", "Ann likes physics")]
    t = analyze.thoughts(nodes)
    assert (t["thoughts"], t["exact_repeats"], t["near_repeats"], t["distinct"]) == (4, 1, 1, 2)


def test_self_view_finds_an_owner_calling_herself_a_regular():
    scratch = {"name": "Isabella Rodriguez", "first_name": "Isabella",
               "learned": "Isabella Rodriguez is a cafe owner of Hobbs Cafe."}
    nodes = [node(1, "thought", "I", "be", "x", "Isabella Rodriguez is a regular at Hobbs Cafe"),
             node(2, "thought", "I", "be", "x", "Isabella Rodriguez is a hard-working employee at Hobbs Cafe"),
             node(3, "thought", "I", "be", "x", "Isabella Rodriguez serves the customers at Hobbs Cafe")]
    v = analyze.self_view(nodes, scratch)
    assert v["owns"] == ["Hobbs Cafe"] and v["regular"] == 1 and v["employee"] == 1 and "customer" not in v


def test_semantic_repeats_compare_each_thought_with_earlier_ones():
    import numpy as np

    def node(text, created="2023-02-13 10:00:00", predicate="is"):
        return {"type": "thought", "predicate": predicate, "created": created, "embedding_key": text}

    vecs = {analyze.sha("a"): np.array([1.0, 0.0]), analyze.sha("a again"): np.array([0.99, 0.05]),
            analyze.sha("b"): np.array([0.0, 1.0])}
    nodes = [node("seeded", created="2023-02-13 00:00:20"), node("a"), node("a again"), node("b"),
             node("plan", predicate="plan")]
    r = analyze.semantic_repeats(nodes, vecs, after="2023-02-13 00:01:00")
    assert r == {"thoughts": 3, ">=0.9": 0.333, ">=0.95": 0.333}
    assert analyze.semantic_repeats([node("unknown")], vecs, after="2023-02-13 00:01:00") is None


def test_chats_count_a_conversation_once_though_both_sides_store_it():
    turns = [["Maria Lopez", "Hi"], ["Klaus Mueller", "Hello"]]
    a = {"type": "chat", "created": "2023-02-13 11:40:30", "subject": "Maria Lopez", "object": "Klaus Mueller",
         "description": "chat", "filling": turns}
    b = {**a, "created": "2023-02-13 11:41:00", "subject": "Klaus Mueller", "object": "Maria Lopez"}
    assert len(analyze.chats({"Maria Lopez": [a], "Klaus Mueller": [b]})) == 1


def test_answer_decisions_variant_cuts_a_reasoned_reply_to_its_answer():
    talk, react = "run_gpt_prompt_decide_to_talk", "run_gpt_prompt_decide_to_react"
    reply = 'Maria is busy studying, so she would not.\nAnswer in "yes" or "no": No'
    assert ga_hook._decision(talk, reply) == "no"
    assert ga_hook._decision(talk, "They have not talked today.\nAnswer in yes or no: yes") == "yes"
    assert ga_hook._decision(react, "Klaus is eating.\nAnswer: Option 3") == "Answer: Option 3"
    assert ga_hook._decision(talk, "Maria is focused on her work and") == "Maria is focused on her work and"


def test_others_home_knows_own_rooms_family_houses_and_shared_bathrooms():
    assert analyze.others_home("Maria Lopez", "Isabella Rodriguez's apartment", "main room") == \
        "Isabella Rodriguez's apartment"
    assert analyze.others_home("Klaus Mueller", "Dorm for Oak Hill College", "Klaus Mueller's room") == ""
    assert analyze.others_home("Mei Lin", "Lin family's house", "kitchen") == ""
    assert analyze.others_home("Carmen Ortiz", "Tamara Taylor and Carmen Ortiz's house", "kitchen") == ""
    assert analyze.others_home("Klaus Mueller", "Dorm for Oak Hill College", "man's bathroom") == ""


def _phased_town(tmp_path, log):
    """Three stub personas whose methods log what they do, and a module of
    'their code' that draws from `random`."""
    import time
    import types

    from lab.ga import parallel

    backend = tmp_path / "backend"
    backend.mkdir(exist_ok=True)
    theirs = types.ModuleType("their_module")
    theirs.__file__ = str(backend / "their_module.py")
    theirs.random = __import__("random")
    theirs.map_calls = map
    sys.modules["their_module"] = theirs

    class P:
        def __init__(self, name, delay):
            self.name, self.delay = name, delay
            self.scratch = types.SimpleNamespace(chat=None)

        def think(self, maze, tile, now):
            time.sleep(self.delay)  # the slowest thinks first finishes last
            log.append(("think", self.name))
            return theirs.random.random()

        def react(self, maze, personas, focused):
            log.append(("react", self.name))
            return focused

        def execute(self, maze, personas, plan):
            log.append(("execute", self.name))
            return (0, 0), "", f"{plan:.6f}"

        def reflect(self):
            log.append(("reflect", self.name))

    rs = types.SimpleNamespace(personas={n: P(n, d) for n, d in [("a", 0.05), ("b", 0.0), ("c", 0.02)]},
                               personas_tile={"a": (0, 0), "b": (0, 0), "c": (0, 0)}, maze=None, curr_time=None,
                               step=7)
    return rs, parallel.install(rs, 3, 0, backend), theirs


def test_parallel_step_thinks_all_then_reacts_in_order_then_reflects(tmp_path):
    log = []
    rs, pools, theirs = _phased_town(tmp_path, log)
    try:
        out = rs.move_personas()
        assert theirs.map_calls is not map and list(theirs.map_calls(abs, [-1, -2])) == [1, 2]
    finally:
        for pool in pools:
            pool.shutdown()
        sys.modules.pop("their_module")
    phases = [k for k, _ in log]
    assert sorted(phases[:3]) == ["think"] * 3
    assert log[3:9] == [("react", "a"), ("execute", "a"), ("react", "b"), ("execute", "b"),
                        ("react", "c"), ("execute", "c")]
    assert sorted(log[9:]) == [("reflect", n) for n in "abc"]
    assert list(out) == ["a", "b", "c"] and set(out["a"]) == {"movement", "pronunciatio", "description", "chat"}
    assert theirs.random is not __import__("random")


def test_parallel_step_random_draws_do_not_depend_on_thread_timing(tmp_path):
    runs = []
    for _ in range(2):
        rs, pools, _ = _phased_town(tmp_path, [])
        try:
            runs.append({n: m["description"] for n, m in rs.move_personas().items()})
        finally:
            for pool in pools:
                pool.shutdown()
            sys.modules.pop("their_module")
    assert runs[0] == runs[1] and len(set(runs[0].values())) == 3

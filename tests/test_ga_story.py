"""Which conversation follows from which (lab.ga.story --follow), without a model."""

import json

from lab.ga import story


def talk(*people, friction=0, label=True):
    marks = {"friction": friction, **dict.fromkeys(story.YES_NO, False)}
    return {"when": "day", "people": sorted(people), "lines": [[people[0], "hm"]], "label": marks if label else None}


def test_a_talk_is_read_with_the_marked_ones_of_both_people_and_the_last_of_the_pair():
    rows = [talk("A", "B"), talk("A", "B"), talk("A", "B"), talk("A", "C", friction=2), talk("C", "D", friction=2),
            talk("B", "D"), talk("B", "C", label=False), talk("A", "B")]
    assert story.before(rows, 7) == [1, 2, 3]
    assert story.before(rows, 0) == []


def test_a_reply_that_points_nowhere_is_asked_again():
    rows = [talk("A", "B"), talk("A", "C", friction=1), talk("A", "B")]
    replies = [json.dumps(x) for x in ({"kind": "moves", "from": 0}, {"kind": "moves", "from": 9},
                                       {"kind": "moves", "from": 2, "how": "A told B."})]
    got = story.follow(lambda prompt: replies.pop(0), rows, 2)
    assert got == {"kind": "moves", "from": 1, "how": "A told B."} and not replies


def test_the_longest_thread():
    def f(kind, n):
        return {"follow": {"kind": kind, "from": n}}
    rows = [f("nothing", None), f("moves", 0), f("again", 1), f("moves", 1), f("moves", 2), {"follow": None}]
    assert story.longest_thread(rows) == [0, 1, 3]

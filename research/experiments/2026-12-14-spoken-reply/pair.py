"""Compare whole calls across two possible recipients of the same promise."""

import asyncio
import random

from variants import VARIANTS, trial

from engine.interface import Context, Reply

PEOPLE = ("Ari", "Bea")
INPUT = {
    "action": "Promise to cover the shift of the person who raised a hand.",
    "words": "Promise to cover the shift of the person who asked about dawn.",
    "delivery": "Promise to cover the shift of the person who whispered.",
}


def person(name):
    return dict(handle=name.lower(), name=name, look="work apron", personality="friendly",
                voice="warm", state="at the counter", place="cafe")


GENESIS = dict(
    protagonist=person("Jo"), characters=[person(n) for n in PEOPLE], things=[], truths=[],
    places=[dict(handle="cafe", name="Cafe", look="bright windows", about="Beside the station.")],
    briefing="You are Jo, a barista.", opening_place="cafe", in_opening=["ari", "bea"],
    opening="The three baristas stand at the counter.", tone="naturalistic",
)


def evidence(cue, name):
    return {
        "action": f"{name} raises a hand.",
        "words": f"{name}: Will you cover my dawn shift?",
        "delivery": f"{name} (in a whisper):",
    }[cue]


def offer(cue, target):
    action = evidence(cue, target) if cue == "action" else "Ari and Bea lean across the counter."
    lines = []
    for name, line in zip(PEOPLE, ["Could you cover my shift?", "Can you take mine too?"], strict=True):
        how = ""
        if cue == "words":
            line = "Will you cover my dawn shift?" if name == target else "Will you cover my noon shift?"
        if cue == "delivery":
            how = "in a whisper" if name == target else "in a clear voice"
        lines.append(dict(speaker=name.lower(), line=line, delivery=how))
    return action, lines


def beat(action, lines=(), *, promise=False):
    return dict(
        ruling=dict(attempt="Make a promise" if promise else "",
                    verdict="works" if promise else "nothing attempted", because="", waits_for_player=True),
        intent="Arrange cover", ends_on="The three are at the counter.",
        moments=[dict(action=action, dialogue=list(lines), in_scene=["jo", "ari", "bea"])],
        input="absorbed" if promise else "none",
    )


class Script:
    def __init__(self):
        self.calls = {}

    async def call(self, role, messages, schema, *, key=""):
        assert (self.step, role) not in self.calls
        self.calls[self.step, role] = messages
        return Reply(parsed=schema.model_validate(self.replies[role]).model_dump())

    def event(self, kind, **data):
        assert kind in {"genesis", "beat", "applied", "editor"} and not data.get("notes") and not data.get("warnings")


async def scene(variant, cue, target, at, every, copy):
    script = Script()
    ctx = Context(script, script, random.Random(0))
    story = trial("Cafe shifts", {"editor_every": every}, ctx, variant)
    answer = at + 1
    after = at == every  # If the offer was just summarized, wait out the two-step Editor gap.
    review = answer + int(after)
    for s in range(1, review + 1):
        script.step = s
        if s == at:
            reply = beat(*offer(cue, target))
        elif s == answer:
            to = target if copy == "answer" else "one of them"
            reply = beat(f"Jo nods to {to}.", [dict(speaker="jo", line="I'll take your shift.")], promise=True)
        else:
            reply = beat(["The till clicks.", "The kettle whistles.", "A train pulls in."][s-1]
                         if s < at else "Steam curls above the counter.")
        summary = "Ari and Bea each need a shift covered." if s == at else ""
        if s == at and copy == "summary":
            summary += " " + evidence(cue, target)
        script.replies = dict(genesis=GENESIS, editor=dict(summary=summary, notebook={}), writer=reply)
        text = await story.step([INPUT[cue]] if s == answer else [])
        if s == at:
            display = text
            state = story.state()
            assert evidence(cue, target) in display.replace(': "', ': ')
            assert (story.world.last_summary == at) == after
    return display, state, script.calls[answer, "writer"], script.calls[review, "editor"]


async def compare(variant, cue, at=4, every=4, copy="none"):
    a, b = [await scene(variant, cue, person, at, every, copy) for person in PEOPLE]
    assert a[0] != b[0]
    result = "S" if a[1] != b[1] else "-"
    for role, left, right in zip("WE", a[2:], b[2:], strict=True):
        assert left[0] == right[0] and len(left) == len(right) == 2
        if left == right:
            result += "-"
            continue
        for target, other, messages in [(PEOPLE[0], PEOPLE[1], left), (PEOPLE[1], PEOPLE[0], right)]:
            text = messages[1]["content"]
            assert INPUT[cue] in text
            # The "while" field strips final periods from the action.
            assert evidence(cue, other).removesuffix(".") not in text
            assert evidence(cue, target).removesuffix(".") in text or (
                role == "E" and copy == "answer" and f"Jo nods to {target}." in text)
        result += role
    return result


async def main():
    print("S = different state after offer, W/E = distinguishable role messages")
    for cue in INPUT:
        for at, every in [(3, 4), (4, 4), (4, 5)]:
            results = [await compare(v, cue, at, every) for v in VARIANTS]
            print(cue, at, every, dict(zip(VARIANTS, results, strict=True)))
    for copy in ("summary", "answer"):
        for v in VARIANTS:
            assert await compare(v, "words", copy=copy) == "SWE"
            _, _, _, editor = await scene(v, "words", "Ari", 4, 4, copy)
            text = editor[1]["content"]
            print(copy, v, "Editor quotes of dawn request:", text.count(evidence("words", "Ari")),
                  "recipient named in answer:", "Jo nods to Ari." in text)


if __name__ == "__main__":
    asyncio.run(main())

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


async def scene(variant, cue, target, at, every, copy, *, delay=0, gap=0, distract=False):
    script = Script()
    ctx = Context(script, script, random.Random(0))
    story = trial("Cafe shifts", {"editor_every": every}, ctx, variant)
    typed = at + 1 + gap
    answer = typed + delay
    for s in range(1, answer + every + 1):
        script.step = s
        if s == at:
            reply = beat(*offer(cue, target))
        elif s == answer:
            to = target if copy == "answer" else "one of them"
            reply = beat(f"Jo nods to {to}.", [dict(speaker="jo", line="I'll take your shift.")], promise=True)
            if delay:
                assert story.world.owed()[0].id == 1
                reply.update(input="none", owed=[dict(input=1, outcome="delivered", reason="The grinder stops.")])
        elif at < s < typed and distract and s == at + 1:
            reply = beat("Ari checks the urn.", [dict(speaker="ari", line="There's still coffee.")])
        elif typed <= s < answer:
            reply = beat("Jo waits for the grinder to stop.")
            reply["ruling"].update(attempt="Speak", verdict="fails", because="Too loud.", waits_for_player=False)
            if s == typed:
                reply.update(input="deferred", input_reason="The grinder drowns Jo out.")
        else:
            reply = beat(["The till clicks.", "The kettle whistles.", "A train pulls in."][s-1]
                         if s < at else "Steam curls above the counter.")
        summary = "Ari and Bea each need a shift covered." if s <= answer else "The cafe is quiet again."
        if s == at and copy == "summary":
            summary += " " + evidence(cue, target)
        script.replies = dict(genesis=GENESIS, editor=dict(summary=summary, notebook={}), writer=reply)
        text = await story.step([INPUT[cue]] if s == typed else [])
        if s == at:
            display = text
            state = story.state()
            assert evidence(cue, target) in display.replace(': "', ': ')
            assert (story.world.last_summary == at) == (at == every)
        if s >= answer and (s, "editor") in script.calls:
            assert not story.world.owed()
            return display, state, script.calls[answer, "writer"], script.calls[s, "editor"]
    raise AssertionError("No Editor saw the resolution")


async def compare(variant, cue, at=4, every=4, copy="none", **timing):
    a, b = [await scene(variant, cue, person, at, every, copy, **timing) for person in PEOPLE]
    assert a[0] != b[0]
    result = "S" if a[1] != b[1] else "-"
    for role, left, right in zip("WE", a[2:], b[2:], strict=True):
        assert left[0] == right[0] and len(left) == len(right) == 2
        assert all(INPUT[cue] in msg[1]["content"] for msg in (left, right))
        if left == right:
            result += "-"
            continue
        for target, other, messages in [(PEOPLE[0], PEOPLE[1], left), (PEOPLE[1], PEOPLE[0], right)]:
            text = messages[1]["content"].replace(': "', ': ')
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
            text = editor[1]["content"].replace(': "', ': ')
            print(copy, v, "Editor quotes of dawn request:", text.count(evidence("words", "Ari")),
                  "recipient named in answer:", "Jo nods to Ari." in text)
    for at in (3, 4):
        for delay, gap, distract in [
            (1, 0, False), (3, 0, False), (4, 0, False), (8, 0, False), (0, 1, False),
            (0, 1, True), (8, 1, True), (0, 3, True), (0, 4, True),
        ]:
            print(f"Offer {at}, delay {delay}, gap {gap}, remark {distract}. Action, words, delivery:")
            for v in ("baseline", "both", "linked", "latest", "window", "shared"):
                print(v, *[await compare(v, cue, at, delay=delay, gap=gap, distract=distract) for cue in INPUT])


if __name__ == "__main__":
    asyncio.run(main())

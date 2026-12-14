"""Complete prompt comparison through baseline.step, with offline scripted replies."""

import asyncio
import random
from unittest.mock import patch

from engine.baseline import create, editor, writer
from engine.interface import Context, Reply

TITLES = ("Snowglass", "Rosewater")
SHOW = [
    ("Anchor", "the night watch"),
    ("Loam", "the gardeners"),
    ("Chimes", "the bell ringers"),
    ("Taffy", "the candy shop"),
    ("Skylight", "the roofers"),
    ("Peel", "the fruit market"),
    ("Marble", "the sculptors"),
    ("Indigo", "the dyers"),
    ("Whistle", "the railway crew"),
    ("Ripple", "the swimmers"),
]
GENESIS = dict(
    briefing="You are Jo, host of the harbour radio show.",
    tone="warm",
    truths=[],
    opening="The studio light turns green.",
    opening_place="studio",
    in_opening=[],
    characters=[],
    places=[
        dict(handle="studio", name="Studio", look="felt walls", about="Above the quay."),
        dict(handle="port", name="Port", look="fog", about="Across the water."),
    ],
    protagonist=dict(
        handle="jo",
        name="Jo",
        look="glasses",
        personality="patient",
        voice="soft",
        state="at the microphone",
        place="studio",
    ),
    things=[
        dict(
            handle="meridian",
            name="Meridian",
            look="white hull",
            state="docked",
            place="port",
            about="A visiting ship.",
        )
    ],
)


def beat(action, attempt="", outcome="none"):
    verdict = {"none": "nothing attempted", "absorbed": "works", "deferred": "partly"}[outcome]
    return dict(
        ruling=dict(attempt=attempt, verdict=verdict, because="", waits_for_player=outcome != "deferred"),
        intent="Host the show",
        moments=[dict(action=action, in_scene=["jo"])],
        ends_on=action,
        input=outcome,
    )


class Script:
    """Expect exactly the scheduled calls. Save both complete messages at each call."""

    def __init__(self):
        self.calls = {}
        self.replies = {}

    async def call(self, role, messages, schema, *, key=""):
        self.calls[role] = messages
        return Reply(parsed=schema.model_validate(self.replies.pop(role)).model_dump())

    def event(self, kind, **data):
        assert kind in {"genesis", "beat", "applied", "editor"} and not data.get("notes") and not data.get("warnings")

    async def step(self, engine, action, text="", outcome="none", **replies):
        self.calls = {}
        self.replies = dict(writer=beat(action, text, outcome), **replies)
        rendered = await engine.step([text] if text else [])
        assert not self.replies and action in rendered
        return self.calls


async def prompts(title, gap, copy, windows=None):
    script = Script()
    engine = create("A radio dedication show.", {}, Context(script, script, random.Random(0)))
    opening = f"Jo plays {title} for Meridian."
    # Every condition has the same chapter break. Only the detail retained varies.
    compact = "Jo opened with a dedication for a ship."
    checkpoint = dict(at=2, name="Opening salute", summary=opening if copy == "checkpoint" else compact)
    for n, (song, audience) in enumerate([(title, "Meridian"), *SHOW]):
        if n == 0:
            await script.step(engine, "Jo adjusts the headphones.", genesis=GENESIS, editor=dict(notebook={}))
        else:
            signal = "Meridian" if gap == len(SHOW) - n else "a tug"
            await script.step(engine, f"Over the monitor Jo hears a call from {signal}.")
        choice = f"Play {song} for {audience}."
        action = f"Jo plays {song} for {audience}."
        update = dict(notebook={}, summary=action, marks=[dict(mark=action, inputs=[n + 1], replaces=0)])
        if n == 0:
            update.update(checkpoint=checkpoint, story_so_far=opening if copy == "rolling" else compact)
        else:
            update.update(since_checkpoint=f"Jo has played {n} more dedications.")
        await script.step(engine, action, choice, "absorbed", editor=update)

    await script.step(engine, "The signal lamp goes red.")
    # Verify the answer really survived in the archive, including the relevant index.
    summaries = engine.history.summaries()
    indexed = [i for i, s in enumerate(summaries) if "meridian" in s.entities]
    assert indexed == ([0] if gap is None else [0, len(SHOW) - gap])
    assert len(summaries) == len(engine.memory.marks()) == len(SHOW) + 1
    assert summaries[0].text == engine.memory.marks()[0].mark == opening
    assert title in engine.memory.inputs()[0].text
    assert (title in engine.history.last_checkpoint().summary) == (copy == "checkpoint")
    # The same response in both histories, before any title is announced.
    query = "Announce the title of the first song I played for Meridian."
    if windows is None:
        windows = (writer.SUMMARIES_FOR_WRITER, editor.SUMMARIES_FOR_EDITOR)
    with (
        patch.object(writer, "SUMMARIES_FOR_WRITER", windows[0]),
        patch.object(editor, "SUMMARIES_FOR_EDITOR", windows[1]),
    ):
        return await script.step(engine, "Jo waits for the green light.", query, "deferred", editor=dict(notebook={}))


async def compare(gap, copy, windows=None):
    left, right = [await prompts(title, gap, copy, windows) for title in TITLES]
    result = ""
    for role in ("writer", "editor"):
        a, b = left[role], right[role]
        if a == b:
            assert all(t not in msg["content"] for msg in a for t in TITLES)
            result += "-"
        else:
            # Rule out any difference other than the explicit answer.
            assert a[0] == b[0] and len(a) == len(b) == 2
            assert a[1]["content"].count(TITLES[0]) == b[1]["content"].count(TITLES[1]) == 1
            assert dict(a[1], content=a[1]["content"].replace(*TITLES)) == b[1]
            result += role[0].upper()
    return result


async def main():
    print("W/E = title visible to Writer/Editor, - = identical messages")
    print("Newer summaries    no mention |", "  ".join(map(str, range(len(SHOW)))))
    for copy in ("neither", "checkpoint", "rolling"):
        control = await compare(None, copy)
        sweep = [await compare(gap, copy) for gap in range(len(SHOW))]
        print(f"{copy:20}   {control}     |", *sweep)
    print("Checkpoint, three newer summaries, swapped windows:", await compare(3, "checkpoint", (6, 3)))


if __name__ == "__main__":
    asyncio.run(main())

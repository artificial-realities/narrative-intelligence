"""Experimental changes to what the roles see, local to this experiment."""

from engine.baseline import Baseline, Settings, create
from engine.baseline.context import OWED_SHOWN
from engine.baseline.player import PlayerMemory

VARIANTS = ("baseline", "delivery", "boundary", "both", "linked", "latest", "window")


def with_inputs(status, story, active):
    ids = {n for i in active for n in i.inputs}
    context = [f"Shown before input #{r.id} (after step {r.step}): {r.during}"
               for r in story.memory.inputs() if r.id in ids and r.during]
    return "\n".join([status, *context])


class Linked(Baseline):
    """Keep the actual preceding output with an input through its resolution."""

    display = ""

    async def step(self, inputs):
        self.display = await super().step(inputs)
        return self.display

    def state(self):
        return dict(super().state(), display=self.display)

    def _status(self, text):
        pending = [i for i in self.world.inputs if not i.owed]
        return with_inputs(super()._status(text), self, self.world.owed()[-OWED_SHOWN:] + pending)


class WithDelivery(Baseline):
    def _lines(self, moment):
        out = []
        for d in moment.dialogue:
            speaker = self.world.resolve(d.speaker)
            how = " ".join(d.delivery.split())
            name = speaker.name if speaker else d.speaker
            if how:
                name += f" ({how})"
            out.append(f'{name}: {" ".join(d.line.split())}')
        return out


class WithOwed(WithDelivery):
    def _status(self, text):
        return with_inputs(super()._status(text), self, self.world.owed()[-OWED_SHOWN:])


def visible(beat):
    return " ".join(part for m in beat.moments for part in [m.action, *(f"[{d}]" for d in m.dialogue)])


def trial(seed, settings, ctx, variant):
    if variant == "baseline":
        return create(seed, settings, ctx)

    class Memory(PlayerMemory):
        def hear(self, text, *, step, during, entities):
            if variant == "linked":
                during = story.display
            elif variant in ("latest", "window") and step:
                k = story.settings.recent_beats
                recent = story.world.beats[-k:] if k > 0 else []
                exchanges = [b for b in recent if any(m.dialogue for m in b.moments)]
                if variant == "latest":
                    exchanges = exchanges[-1:]
                parts = [f"Earlier at step {b.step}: {visible(b)}" for b in exchanges if b.step != step]
                during = " ".join([*parts, f"Step {step}: {visible(story.world.beats[-1])}"])
            elif step and step == story.world.last_summary:
                # The preceding beat won't appear among beats since the summary.
                during = visible(story.world.beats[-1])
            return super().hear(text, step=step, during=during, entities=entities)

    cls = {"delivery": WithDelivery, "both": WithDelivery, "boundary": Baseline, "linked": Linked,
           "latest": WithOwed, "window": WithOwed}[variant]
    story = cls(seed, Settings(**settings), ctx)
    if variant != "delivery":
        story.memory = Memory()
    return story

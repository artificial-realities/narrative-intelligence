"""Experimental changes to what the roles see, local to this experiment."""

from engine.baseline import Baseline, Settings, create
from engine.baseline.context import OWED_SHOWN
from engine.baseline.player import PlayerMemory

VARIANTS = ("baseline", "delivery", "boundary", "both", "linked")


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
        active = {n for i in self.world.owed()[-OWED_SHOWN:] + pending for n in i.inputs}
        context = [f"Shown before input #{r.id} (after step {r.step}): {r.during}"
                   for r in self.memory.inputs() if r.id in active and r.during]
        return "\n".join([super()._status(text), *context])


def trial(seed, settings, ctx, variant):
    assert variant in VARIANTS
    if variant == "baseline":
        return create(seed, settings, ctx)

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

    class AtBoundary(PlayerMemory):
        def hear(self, text, *, step, during, entities):
            if variant == "linked":
                during = story.display
            elif step and step == story.world.last_summary:
                # The preceding beat won't appear among beats since the summary.
                during = " ".join(
                    part for m in story.world.beats[-1].moments
                    for part in [m.action, *(f"[{line}]" for line in m.dialogue)]
                )
            return super().hear(text, step=step, during=during, entities=entities)

    cls = {"delivery": WithDelivery, "both": WithDelivery, "boundary": Baseline, "linked": Linked}[variant]
    story = cls(seed, Settings(**settings), ctx)
    if variant in ("boundary", "both", "linked"):
        story.memory = AtBoundary()
    return story

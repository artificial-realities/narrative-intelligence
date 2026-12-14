"""Two experimental changes to what the roles see, local to this experiment."""

from engine.baseline import Baseline, Settings, create
from engine.baseline.player import PlayerMemory

VARIANTS = ("baseline", "delivery", "boundary", "both")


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
            if step and step == story.world.last_summary:
                # The preceding beat won't appear among beats since the summary.
                during = " ".join(
                    part for m in story.world.beats[-1].moments
                    for part in [m.action, *(f"[{line}]" for line in m.dialogue)]
                )
            return super().hear(text, step=step, during=during, entities=entities)

    cls = WithDelivery if variant in ("delivery", "both") else Baseline
    story = cls(seed, Settings(**settings), ctx)
    if variant in ("boundary", "both"):
        story.memory = AtBoundary()
    return story

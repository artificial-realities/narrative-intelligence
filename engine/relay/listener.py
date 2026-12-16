"""Put the next question a person has taken on into their ordinary agenda."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel

from engine.baseline.prompts import ask, policy
from engine.baseline.world import WorldModel
from engine.interface import Context
from engine.living.schemas import Agenda, AgendaStep
from engine.living.world import Offscreen

PROMPT = Path(__file__).with_name("listener.md")


class Edit(BaseModel):
    who: str
    evidence: str
    replace: int
    after: int
    where: str
    check: str
    unless: str


class Review(BaseModel):
    edits: list[Edit]


def witnesses(world: WorldModel) -> dict[str, list[str]]:
    """Candidate sources per actor, including someone seen leaving.

    The recorded dialogue has display names. An action names no speaker,
    so it is eligible for anyone in that moment. This checks provenance,
    not whether the passage really implies agreement.
    """
    sources: dict[str, list[str]] = {}
    for moment in world.beats[-1].moments:
        for ref in moment.in_scene:
            ent = world.resolve(ref)
            if ent is None or ent.gone or ent.kind != "character" or ent.id == world.protagonist:
                continue
            lines = sources.setdefault(ent.id, [])
            lines.append(moment.action)
            prefix = f"{ent.name}: "
            lines.extend(line[len(prefix):] for line in moment.dialogue if line.startswith(prefix))
    return sources


def slots(off: Offscreen) -> dict[int, tuple[Agenda, AgendaStep]]:
    """Numbers refer to the plan as shown, before *any* of the edits."""
    return dict(enumerate(((a, s) for a in off.agendas for s in a.steps), start=1))


def scene(world: WorldModel, off: Offscreen, people: dict[str, list[str]]) -> str:
    beat = world.beats[-1]
    out = [f"Now {off.label()}. Protagonist: {world.protagonist}.",
           f"Scene just shown (step {beat.step}, ending at {beat.here}):"]
    for m in beat.moments:
        out.extend([m.action, *m.dialogue])
    out += ["", "People who can change plans, and their state at the end:"]
    for who in people:
        e = world.entities[who]
        out.append(f"- {who} ({e.name}): {e.state}")
    out += ["", "Places:"]
    for loc in world.by_kind("location"):
        if not loc.gone:
            out.append(f"- {loc.id} ({loc.name}): {world.canon.about.get(loc.id, '')}")
    out += ["", "Those people's plans (other people and forces omitted):"]
    for n, (agenda, s) in slots(off).items():
        if agenda.who in people:
            out.append(f"- {n}. {agenda.who} at {off.label(s.at)} ({s.at - off.now} min), {s.where}: {s.what}"
                       + (f" Unless: {s.unless}" if s.unless else ""))
    return "\n".join(out)


def _line(s: str) -> str:
    return " ".join(s.split())


def apply(world: WorldModel, off: Offscreen, review: Review) -> tuple[list[dict], list[str]]:
    """Edit only the named person's future. The World will rewrite this
    plan as usual on its next call, even if a different step comes first."""
    people = witnesses(world)
    numbered = slots(off)
    retired: set[int] = set()
    added: set[tuple[str, str]] = set()
    applied, refused = [], []
    for edit in review.edits:
        who, quote = edit.who, _line(edit.evidence)
        place = world.entities.get(edit.where)
        check = _line(edit.check)
        reason = ""
        if not quote or not any(quote in line for line in people.get(who, [])):
            reason = "no matching evidence for this person"
        elif edit.replace and (edit.replace in retired or edit.replace not in numbered
                               or numbered[edit.replace][0].who != who):
            reason = "step absent, already retired or not theirs"
        elif edit.replace and numbered[edit.replace][1].at <= off.now:
            reason = "step already due"
        elif edit.after < 0 or (edit.after == 0 and not edit.replace):
            reason = "no future check or step to cancel"
        elif not edit.after and (edit.where.strip() or check or edit.unless.strip()):
            reason = "ambiguous cancellation"
        elif edit.after and (who, check) in added:
            reason = "duplicate check"
        elif edit.after and (not check or place is None or place.gone or place.kind != "location"):
            reason = "missing question or unknown place"
        if reason:
            refused.append(f"{who}: {reason}")
            continue

        old, new = None, None
        if edit.replace:
            agenda, old = numbered[edit.replace]
            retired.add(edit.replace)
            agenda.steps = [s for s in agenda.steps if s is not old]
        if edit.after:
            agenda = next((a for a in off.agendas if a.who == who), None)
            if agenda is None:
                agenda = Agenda(who=who, wants=world.entities[who].personality, steps=[])
                off.agendas.append(agenda)
            new = AgendaStep(at=off.now + edit.after, where=edit.where,
                             what=f"From the scene ending {off.label()}, decide: {check}",
                             unless=_line(edit.unless))
            added.add((who, check))
            agenda.steps.append(new)
            agenda.steps.sort(key=lambda s: s.at)
        applied.append({"who": who, "evidence": quote, "retired": old.model_dump() if old else None,
                        "added": new.model_dump() if new else None})
    off.agendas = [a for a in off.agendas if a.steps]
    return applied, refused


async def listen(world: WorldModel, off: Offscreen, ctx: Context) -> None:
    people = witnesses(world)
    if not people:
        return
    system = PROMPT.read_text(encoding="utf-8").strip().format(policy=policy())
    review, why = await ask(ctx.llm, "listener", system, scene(world, off, people), Review)
    before = off.next_due()
    applied, refused = apply(world, off, review) if review else ([], [why])
    ctx.trace.event("relay", scene=world.step, now=off.now, before=before, after=off.next_due(),
                    applied=applied, refused=refused)

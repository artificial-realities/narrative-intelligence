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


def sources(world: WorldModel) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    """Lines for the prompt and eligible lines per actor, including someone seen leaving.

    The recorded dialogue has display names. An action names no speaker,
    so it is eligible for anyone in that moment. This checks provenance,
    not whether the passage really implies agreement.
    """
    lines: dict[str, str] = {}
    eligible: dict[str, dict[str, str]] = {}
    for moment in world.beats[-1].moments:
        action = f"L{len(lines) + 1}"
        lines[action] = moment.action
        speech = {f"L{n}": line for n, line in enumerate(moment.dialogue, len(lines) + 1)}
        lines.update(speech)
        for ref in moment.in_scene:
            ent = world.resolve(ref)
            if ent is None or ent.gone or ent.kind != "character" or ent.id == world.protagonist:
                continue
            allowed = eligible.setdefault(ent.id, {})
            allowed[action] = moment.action
            prefix = f"{ent.name}: "
            allowed.update((key, line[len(prefix):]) for key, line in speech.items() if line.startswith(prefix))
    return lines, eligible


def slots(off: Offscreen) -> dict[int, tuple[Agenda, AgendaStep]]:
    """Numbers refer to the plan as shown, before *any* of the edits."""
    return dict(enumerate(((a, s) for a in off.agendas for s in a.steps), start=1))


def scene(world: WorldModel, off: Offscreen, lines: dict[str, str],
          people: dict[str, dict[str, str]], *, cite_lines: bool) -> str:
    beat = world.beats[-1]
    out = [f"Now {off.label()}. Protagonist: {world.protagonist}.",
           f"Scene just shown (step {beat.step}, ending at {beat.here}):"]
    out.extend(f"{label} | {line}" if cite_lines else line for label, line in lines.items())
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


def apply(world: WorldModel, off: Offscreen, review: Review, *, cite_lines: bool = False) -> tuple[list[dict], list[str]]:
    """Edit only the named person's future. The World will rewrite this
    plan as usual on its next call, even if a different step comes first."""
    _, people = sources(world)
    numbered = slots(off)
    retired: set[int] = set()
    added: set[tuple[str, str]] = set()
    applied, refused = [], []
    for edit in review.edits:
        who, source = edit.who, _line(edit.evidence)
        eligible = people.get(who, {})
        quote = eligible.get(source, "") if cite_lines else source
        place = world.entities.get(edit.where)
        check = _line(edit.check)
        reason = ""
        if not quote or (not cite_lines and not any(quote in line for line in eligible.values())):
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


async def listen(world: WorldModel, off: Offscreen, ctx: Context, *, cite_lines: bool = False) -> None:
    lines, people = sources(world)
    if not people:
        return
    evidence = PROMPT.with_name("line.md" if cite_lines else "quote.md").read_text(encoding="utf-8").strip()
    system = PROMPT.read_text(encoding="utf-8").strip().format(policy=policy(), evidence=evidence)
    user = scene(world, off, lines, people, cite_lines=cite_lines)
    review, why = await ask(ctx.llm, "listener", system, user, Review)
    before = off.next_due()
    applied, refused = apply(world, off, review, cite_lines=cite_lines) if review else ([], [why])
    ctx.trace.event("relay", scene=world.step, now=off.now, before=before, after=off.next_due(),
                    applied=applied, refused=refused)

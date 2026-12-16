"""The World: the living version's clock, agendas and off-screen events.

The engine holds the time (`Offscreen.now`, minutes since the story
began) and a list of agendas: what each person who matters, and each force
the premise set going, will do next and when, if nothing intervenes. The
**World** role plans them when the reality begins and, whenever steps come
due, decides what actually happened and rewrites the agendas. What happened
is kept as fact (`chronicle`), with who knows of it.

The World changes only what is off screen: never the protagonist, never
anyone or anything in the scene. Someone it sends to where the protagonist
is arrives there but is not yet in the scene; the Writer shows them coming.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from engine.baseline.context import format_canon, format_recent, format_world_now
from engine.baseline.schemas import EntityOp
from engine.baseline.validator import _introduced_name, resolve_location
from engine.baseline.world import Entity, WorldModel, slugify
from engine.living.prompts import ask, policy, prompt
from engine.living.schemas import Agenda, WorldAdvance, WorldPlan

DAY = 24 * 60
# Earlier events the Writer and the World see, besides the new ones.
CHRONICLE_FOR_WRITER = 6
CHRONICLE_FOR_WORLD = 12
ATTEMPTS = 2
Ownership = Literal["unchecked", "veto", "restore"]


class Happened(BaseModel):
    """One event in the chronicle, decided at engine step `step`."""

    step: int
    at: int
    who: str
    where: str
    what: str
    known_by: list[str] = Field(default_factory=list)
    changes: list[str] = Field(default_factory=list)


class Offscreen(BaseModel):
    """The clock and what the World keeps: `now` in minutes since the story
    began, the time of day it began (`opens_at`), the agendas and the
    chronicle of what happened."""

    now: int = 0
    opens_at: int = 0
    agendas: list[Agenda] = Field(default_factory=list)
    chronicle: list[Happened] = Field(default_factory=list)

    def label(self, minute: int | None = None) -> str:
        t = self.opens_at + (self.now if minute is None else minute)
        return f"Day {t // DAY + 1}, {t % DAY // 60:02d}:{t % 60:02d}"

    def due(self) -> list[tuple[Agenda, int]]:
        """The steps due by now: each agenda with the index of its step."""
        return [(a, i) for a in self.agendas for i, s in enumerate(a.steps) if s.at <= self.now]

    def next_due(self) -> int | None:
        times = [s.at for a in self.agendas for s in a.steps]
        return min(times) if times else None


def span(minutes: int) -> str:
    if minutes < 60:
        return f"{minutes} min"
    h, m = divmod(minutes, 60)
    if h < 48:
        return f"{h} h" + (f" {m} min" if m else "")
    return f"{h // 24} days {h % 24} h"


# ── The World's calls ───────────────────────────────────────────────

def system_prompt(world: WorldModel) -> str:
    return prompt("world.system", policy=policy(), world=format_canon(world))


async def _ask(llm, system: str, user: str, schema, trace, what: str):
    failures = []
    for _ in range(ATTEMPTS):
        result, why = await ask(llm, "world", system, user, schema)
        if result is not None:
            return result
        failures.append(why)
    trace.event("world_failed", what=what, why=failures)
    return None


async def plan(world: WorldModel, off: Offscreen, llm, trace, *, system: str | None = None,
               ownership: Ownership = "unchecked") -> None:
    """The time of day the story opens and the first agendas. `system`
    replaces the World's system prompt (a version that builds on this one)."""
    user = prompt("world.plan", premise=world.canon.premise.strip() or "(none)", opening=world.canon.opening,
                  world_now=format_world_now(world))
    result = await _ask(llm, system or system_prompt(world), user, WorldPlan, trace, "plan")
    if result is None:
        return
    off.opens_at = result.opens_at % DAY
    off.agendas, late = _future(result.agendas, after=0, strict=False)
    if ownership != "unchecked":
        off.agendas = _owners(world, [], off.agendas, ownership, trace)
    trace.event("world_plan", opens_at=off.label(0), agendas=[a.model_dump() for a in off.agendas], dropped=late)


async def advance(world: WorldModel, off: Offscreen, llm, trace, *, recent_beats: int,
                  system: str | None = None, ownership: Ownership = "unchecked") -> list[Happened]:
    """Decide the steps due by now; returns what happened. `system` as in
    `plan`."""
    due = off.due()
    if not due:
        return []
    scene = in_scene(world)
    story = " ".join(t for t in (world.story_so_far, world.since_checkpoint) if t.strip()) or "(only the recent beats)"
    user = prompt(
        "world.advance",
        now=off.label(), minute=off.now,
        due="\n".join(_step_line(off, a, a.steps[i], world, scene) for a, i in due),
        scene=", ".join(f"`{e}`" for e in sorted(scene)) or "(no one but the protagonist)",
        agendas=format_agendas(off),
        world_now=format_world_now(world),
        chronicle=format_chronicle(off, off.chronicle[-CHRONICLE_FOR_WORLD:]),
        story=story,
        recent=format_recent(world, recent_beats),
        moves=world.notebook.world_moves or "(none yet)",
    )
    result = await _ask(llm, system or system_prompt(world), user, WorldAdvance, trace, "advance")
    if result is None:
        # The due steps lapse rather than ask again every step.
        for a, i in due:
            a.steps[i].at = -1
        off.agendas = [Agenda(who=a.who, wants=a.wants, steps=[s for s in a.steps if s.at >= 0])
                       for a in off.agendas]
        off.agendas = [a for a in off.agendas if a.steps]
        return []

    fresh: list[Happened] = []
    dropped: list[str] = []
    for ev in sorted(result.events, key=lambda e: e.at):
        if ownership != "unchecked" and _player(world, ev.who):
            trace.event("world_veto", actor=ev.who, event=ev.what)
            continue
        changes, refused = apply_offscreen(world, ev.ops, step=world.step, scene=scene)
        dropped += refused
        h = Happened(step=world.step, at=max(0, min(ev.at, off.now)), who=" ".join(ev.who.split()),
                     where=_place(world, ev.where), what=" ".join(ev.what.split()),
                     known_by=[k for k in ev.known_by if k.strip()], changes=changes)
        off.chronicle.append(h)
        fresh.append(h)
    future, late = _future(result.agendas, after=off.now, strict=True)
    off.agendas = future if ownership == "unchecked" else _owners(world, off.agendas, future, ownership, trace)
    trace.event("world", now=off.label(), due=[_step_line(off, a, a.steps[i]) for a, i in due],
                events=[h.model_dump() for h in fresh], refused=dropped + late,
                agendas=[a.model_dump() for a in off.agendas])
    return fresh


def _player(world: WorldModel, who: str) -> bool:
    actor = world.resolve(who)
    return actor is not None and actor.id == world.protagonist


def _owners(world: WorldModel, previous: list[Agenda], future: list[Agenda], ownership: Ownership,
            trace) -> list[Agenda]:
    """A rewritten agenda can switch owners even when nothing else changes.
    Restore only an exact copy from one live character, at most once.
    A new plan or an event has no such evidence of authorship.
    """
    claimed = {actor.id for a in future if (actor := world.resolve(a.who)) is not None}
    kept = []
    for agenda in future:
        if not _player(world, agenda.who):
            kept.append(agenda)
            continue
        matches = [old for old in previous if old.wants == agenda.wants and old.steps == agenda.steps]
        if ownership == "restore" and len(matches) == 1:
            actor = world.resolve(matches[0].who)
            if actor and actor.kind == "character" and not actor.gone and actor.id not in claimed:
                kept.append(agenda.model_copy(update={"who": actor.id}))
                claimed.add(actor.id)
                trace.event("world_restore", actor=agenda.who, owner=actor.id, wants=agenda.wants)
                continue
        trace.event("world_veto", actor=agenda.who, wants=agenda.wants)
    return kept


def _future(agendas: list[Agenda], *, after: int, strict: bool) -> tuple[list[Agenda], list[str]]:
    """The agendas with only steps still to come (later than `after`, or at
    it when not `strict`), and what was dropped."""
    kept, late = [], []
    for a in agendas:
        steps = sorted((s for s in a.steps if s.at > after or (not strict and s.at >= after)), key=lambda s: s.at)
        late += [f"{a.who}: step at minute {s.at} is not in the future: {s.what}" for s in a.steps if s not in steps]
        if steps:
            kept.append(Agenda(who=a.who, wants=a.wants, steps=steps))
    return kept, late


def _place(world: WorldModel, ref: str) -> str:
    loc = resolve_location(world, ref)
    return loc.id if loc is not None else " ".join(ref.split())


# ── Off-screen changes ──────────────────────────────────────────────

def in_scene(world: WorldModel) -> set[str]:
    """Who and what the player last saw with the protagonist: the last
    moment's scene. The world model's presence flags can lag behind it (a
    character the Writer shows leaving often keeps its flag)."""
    if not world.beats or not world.beats[-1].moments:
        return {e.id for e in world.present_entities()} - {world.protagonist}
    return set(world.beats[-1].moments[-1].in_scene) - {world.protagonist}


def apply_offscreen(world: WorldModel, ops: list[EntityOp], *, step: int,
                    scene: set[str] | None = None) -> tuple[list[str], list[str]]:
    """Apply the World's ops to what is off screen: what changed, and what
    was refused (the protagonist, anyone or anything in the scene, places,
    unknown entities). `scene` is who counts as in the scene (`in_scene`);
    anyone else the World moves leaves it, whatever their flag says."""
    if scene is None:
        scene = in_scene(world)
    applied: list[str] = []
    refused: list[str] = []
    for op in ops:
        ent = world.resolve(op.entity)
        loc = resolve_location(world, op.location) if op.location else None
        if op.op == "introduce" and (ent is None or ent.gone):
            if op.kind == "location":
                refused.append(f"introduce {op.entity}: new places come from the Writer")
                continue
            if op.kind == "character" and not op.look.strip():
                refused.append(f"introduce {op.entity}: a new character needs a look")
                continue
            eid = world._unique_id(slugify(op.entity))
            new = Entity(id=eid, name=_introduced_name(op), kind=op.kind, look=" ".join(op.look.split()),
                         state=" ".join(op.state.split()), location=loc.id if loc else "", present=False,
                         first_seen=step)
            if new.kind == "character":
                new.personality, new.voice = " ".join(op.personality.split()), " ".join(op.voice.split())
            world.entities[eid] = new
            applied.append(f"introduce {new.kind} {eid}" + (f" at {new.location}" if new.location else ""))
            continue
        if ent is None:
            refused.append(f"{op.op} {op.entity}: unknown entity")
            continue
        if ent.id == world.protagonist or ent.kind == "location" or ent.id in scene:
            refused.append(f"{op.op} {ent.id}: in the scene or the protagonist; the Writer's to change")
            continue
        if op.op == "remove":
            if not ent.gone:
                ent.gone = True
                ent.state = " ".join(op.state.split()) or "gone"
                applied.append(f"remove {ent.id}")
            continue
        if ent.gone:
            refused.append(f"update {ent.id}: left the story")
            continue
        changes = []
        state = " ".join(op.state.split())
        if state and state != ent.state:
            ent.state = state
            changes.append(f"state={state}")
        if loc is not None and loc.id != ent.location:
            ent.location = loc.id
            changes.append(f"location={loc.id}")
        if ent.present and (loc is None or loc.id != world.here):
            ent.present = False
            changes.append("left the scene")
        if changes:
            applied.append(f"update {ent.id}: " + ", ".join(changes))
    return applied, refused


# ── What the roles read ─────────────────────────────────────────────

def _step_line(off: Offscreen, a: Agenda, s, world: WorldModel | None = None, scene: set[str] = frozenset()) -> str:
    unless = f" (unless {s.unless.rstrip('.')})" if s.unless.strip() else ""
    who = world.resolve(a.who) if world is not None else None
    with_hero = " [with the protagonist now: the Writer's to show]" if who is not None and who.id in scene else ""
    return f"- `{a.who}`{with_hero}: {off.label(s.at)} at `{s.where}`: {s.what}{unless}"


def format_agendas(off: Offscreen) -> str:
    if not off.agendas:
        return "(no agendas)"
    out = []
    for a in off.agendas:
        out.append(f"- `{a.who}` wants: {a.wants}")
        for s in a.steps:
            unless = f" (unless {s.unless.rstrip('.')})" if s.unless.strip() else ""
            out.append(f"  - {off.label(s.at)} (minute {s.at}) at `{s.where}`: {s.what}{unless}")
    return "\n".join(out)


def _event(off: Offscreen, h: Happened) -> str:
    known = f" Known to: {', '.join(h.known_by)}." if h.known_by else ""
    return f"- {off.label(h.at)} at `{h.where}` ({h.who}): {h.what}{known}"


def format_chronicle(off: Offscreen, events: list[Happened]) -> str:
    return "\n".join(_event(off, h) for h in events) or "(nothing yet)"


def here_now(world: WorldModel, h: Happened) -> bool:
    """Whether an event happens where the protagonist is, or brings someone
    there."""
    here = world.here
    return h.where == here or any(c.endswith((f"location={here}", f" at {here}")) or f"location={here}," in c
                                  for c in h.changes)


def format_offscreen(world: WorldModel, off: Offscreen, fresh: list[Happened]) -> str:
    """Off screen, as the Writer reads it."""
    out = []
    if fresh:
        out.append("**Since the last beat:**")
        for h in fresh:
            line = _event(off, h)
            if here_now(world, h):
                line += " ← HERE: this happens where the protagonist is; show it in this beat."
            out.append(line)
    else:
        out.append("**Since the last beat:** nothing off screen.")
    earlier = [h for h in off.chronicle if h not in fresh][-CHRONICLE_FOR_WRITER:]
    if earlier:
        out += ["", "**Earlier off screen** (newest last):"] + [_event(off, h) for h in earlier]
    out += ["", "**Under way** (what happens next if nothing intervenes):"]
    if off.agendas:
        for a in off.agendas:
            s = a.steps[0]
            unless = f" (unless {s.unless.rstrip('.')})" if s.unless.strip() else ""
            out.append(f"- `{a.who}`, who wants {a.wants.rstrip('.')}: next at {off.label(s.at)} "
                       f"(in {span(max(0, s.at - off.now))}) at `{s.where}`: {s.what}{unless}")
    else:
        out.append("- nothing")
    nxt = off.next_due()
    if nxt is not None:
        out += ["", f"Next thing due: {off.label(nxt)}, in {span(max(0, nxt - off.now))}."]
    return "\n".join(out)

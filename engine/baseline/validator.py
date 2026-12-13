"""Check and apply what the roles propose against the world model.

The model proposes; this module decides what is admissible, applies the
admissible part, and reports the rest, so the caller can re-ask once and
record the remainder. Hard violations (an unknown entity, a new character
without a look, a line from someone who is not a character) are worth a
re-ask; warnings are fixed up silently and recorded.

An entity that left the story (`gone`) stays in the world: a name it had,
introduced again, is someone new, and an update that puts it back in the
scene brings it back.

`check` looks at a whole beat before any of it is applied; `apply_moment`
applies one moment. `check_genesis` checks the reality's first state;
`apply_editor` lands an Editor update.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from engine.baseline.history import Checkpoint, History, Summary
from engine.baseline.schemas import Beat, EditorUpdate, EntityOp, Genesis
from engine.baseline.world import Entity, OpenInput, WorldModel, slugify


@dataclass
class Report:
    """What a check or an apply found. `outcomes` are what became of the
    player's inputs (their ids, the outcome, why)."""

    violations: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    applied: list[str] = field(default_factory=list)
    outcomes: list[tuple[list[int], str, str]] = field(default_factory=list)


_LOCATION_PREFIXES = ("at ", "in ", "on ", "inside ", "the ")
# The notebook's seeds, as the Editor is told: the ones that matter most.
SEEDS_KEPT = 8


def resolve_location(world: WorldModel, ref: str) -> Entity | None:
    text = " ".join(ref.split()).strip()
    candidates = [text]
    low = text.lower()
    for prefix in _LOCATION_PREFIXES:
        if low.startswith(prefix):
            candidates.append(text[len(prefix):])
    for cand in candidates:
        ent = world.resolve(cand)
        if ent is not None and ent.kind == "location":
            return ent
    padded = f"_{slugify(text)}_"
    found = [ent for ent in world.by_kind("location") if f"_{ent.id}_" in padded]
    return max(found, key=lambda e: len(e.id)) if found else None


# ── Genesis ──────────────────────────────────────────────────────────

def check_genesis(g: Genesis) -> list[str]:
    """What keeps a Genesis from becoming a world: no place, a handle used
    twice, a place or an opening entry that names nothing."""
    problems: list[str] = []
    places = [slugify(p.handle) for p in g.places]
    if not places:
        problems.append("there must be at least one place")
    handles = places + [slugify(g.protagonist.handle)] + [slugify(c.handle) for c in g.characters] \
        + [slugify(t.handle) for t in g.things]
    twice = sorted({h for h in handles if handles.count(h) > 1})
    if twice:
        problems.append(f"every handle must be unique; used more than once: {', '.join(twice)}")
    if slugify(g.opening_place) not in places:
        problems.append(f"opening_place {g.opening_place!r} is not one of the places' handles")
    for kind, items in (("character", g.characters), ("thing", g.things)):
        for item in items:
            if slugify(item.place) not in places:
                problems.append(f"{kind} {item.handle!r} is at {item.place!r}, which is not a place's handle")
    others = {slugify(c.handle) for c in g.characters} | {slugify(t.handle) for t in g.things}
    for h in g.in_opening:
        if slugify(h) not in others:
            problems.append(f"in_opening names {h!r}, which is not a character's or thing's handle")
    if not g.protagonist.name.strip():
        problems.append("the protagonist needs a name")
    return problems


# ── Beats ────────────────────────────────────────────────────────────

def _handles(op: EntityOp) -> set[str]:
    """What the rest of a beat may call something it introduces: its
    `entity`, and the `name` it is given."""
    return {slugify(ref) for ref in (op.entity, op.name) if ref.strip()}


def _introduced_name(op: EntityOp) -> str:
    name = " ".join(op.name.split())
    if name:
        return name
    name = op.entity.strip()
    return name.replace("_", " ") if "_" in name and " " not in name else name


def _check_op(op: EntityOp, world: WorldModel, introduced: set[str], r: Report, where: str) -> None:
    existing = world.resolve(op.entity)
    if op.op == "introduce":
        if existing is not None and not existing.gone:
            r.warnings.append(f"{where}: '{op.entity}' already exists as {existing.id}; treated as update")
        elif op.kind == "character":
            if not op.look.strip():
                r.violations.append(f"{where}: new character '{op.entity}' needs a `look`, how it looks, "
                                    "so it stays the same character from moment to moment")
                return
            if existing is not None:
                r.warnings.append(f"{where}: '{op.entity}' is someone new: the {existing.name} of step "
                                  f"{existing.last_seen} ({existing.id}) left the story")
            if not op.voice.strip():
                r.warnings.append(f"{where}: new character '{op.entity}' has no `voice`")
            introduced.update(_handles(op))
        else:
            introduced.update(_handles(op))
    elif existing is None and slugify(op.entity) not in introduced:
        r.violations.append(f"{where}: {op.op} of unknown entity '{op.entity}'; use an id from "
                            "'World now' or introduce it first")
    elif existing is not None and existing.gone and op.op == "update" and op.present is not True:
        r.warnings.append(f"{where}: {existing.id} left the story; an update brings it back only with "
                          "`present: true`")
    if op.location:
        loc = resolve_location(world, op.location)
        if loc is None and slugify(op.location) not in introduced:
            r.warnings.append(f"{where}: location '{op.location}' is not a known location id; ignored "
                              "(use `state` for where something is within a place)")


def check(beat: Beat, world: WorldModel, *, max_moments: int) -> Report:
    """Check the whole beat; nothing is mutated."""
    r = Report()
    if not beat.moments:
        r.violations.append("at least one moment is required")
    elif len(beat.moments) > max_moments:
        r.warnings.append(f"{len(beat.moments)} moments given; only the first {max_moments} are used")

    introduced: set[str] = set()
    for mi, moment in enumerate(beat.moments[:max_moments], start=1):
        where = f"moment {mi}"
        for op in moment.ops:
            _check_op(op, world, introduced, r, where)
        for line in moment.dialogue:
            speaker = world.resolve(line.speaker)
            if (speaker is None or speaker.kind != "character") and slugify(line.speaker) not in introduced:
                r.violations.append(f"{where}: dialogue speaker '{line.speaker}' is not a known character id")
        back = {world.resolve(op.entity).id for op in moment.ops
                if op.op == "update" and op.present is True and world.resolve(op.entity) is not None}
        for ref in moment.in_scene:
            ent = world.resolve(ref)
            if ent is None and slugify(ref) not in introduced:
                r.warnings.append(f"{where}: in_scene entity '{ref}' is unknown and was dropped")
            elif ent is not None and ent.gone and ent.id not in back and slugify(ref) not in introduced:
                r.warnings.append(f"{where}: in_scene entity '{ref}' left the story and was dropped; "
                                  "an update with `present: true` brings it back")

    for o in beat.owed:
        if _owed_item(world.owed(), o.input) is None:
            r.warnings.append(f"owed input #{o.input} is not owed; ignored")
    return r


def _owed_item(owed: list[OpenInput], input_id: int) -> OpenInput | None:
    return next((i for i in owed if input_id in i.inputs), None)


def _alias(beat: Beat, index: int, introduce: EntityOp, gone_id: str, new_id: str) -> None:
    """A gone name introduced again: in the rest of the beat, the name and the
    gone one's id mean the new one, since the Writer wrote them before it
    could know the new id."""
    names = _handles(introduce) | {introduce.entity.strip().lower(), introduce.name.strip().lower(), gone_id}
    names.discard("")

    def means(ref: str) -> bool:
        return ref.strip().lower() in names or slugify(ref) in names

    for moment in beat.moments[index:]:
        moment.in_scene = [new_id if means(ref) else ref for ref in moment.in_scene]
        for line in moment.dialogue:
            if means(line.speaker):
                line.speaker = new_id
        for op in moment.ops:
            if op is not introduce and op.op != "introduce" and means(op.entity):
                op.entity = new_id


def _set_here(world: WorldModel, place: str) -> None:
    world.here = place
    for loc in world.by_kind("location"):
        loc.present = loc.id == place


def apply_moment(beat: Beat, index: int, world: WorldModel, *, step: int) -> Report:
    """Apply moment `index` of `beat` to `world`, in place: its ops, presence
    from its `in_scene`, and its dialogue filter; the first moment also lands
    how the beat takes the player's input and the owed inputs it resolves.

    The story is where the protagonist is: an op that moves the protagonist
    moves the story, whoever is in the scene with them in that moment comes
    along, and everyone else stays behind. The moment is normalised in
    place: `in_scene` becomes entity ids and invalid dialogue is dropped."""
    r = Report()
    moment = beat.moments[index]
    before = world.here

    for op in moment.ops:
        ent = world.resolve(op.entity)
        if op.op == "introduce" and (ent is None or ent.gone):
            if op.kind == "character" and not op.look.strip():
                continue
            namesake = ent
            eid = world._unique_id(slugify(op.entity))
            if namesake is not None:
                r.applied.append(f"{op.entity.strip()} is someone new ({eid}); {namesake.id} left the story "
                                 f"at step {namesake.last_seen}")
                _alias(beat, index, op, namesake.id, eid)
            look = " ".join(op.look.split())
            ent = Entity(id=eid, name=_introduced_name(op), kind=op.kind, look=look, first_seen=step,
                         last_seen=step, present=op.kind != "location", location=world.here)
            if ent.kind == "character":
                ent.personality = " ".join(op.personality.split())
                ent.voice = " ".join(op.voice.split())
            if ent.kind == "location":
                ent.location = ""
            world.entities[eid] = ent
            r.applied.append(f"introduce {ent.kind} {ent.id}" + (f" ({look})" if look else ""))
        if ent is None:
            continue

        if op.op == "remove":
            if not ent.gone:
                ent.gone, ent.present = True, False
                ent.state = " ".join(op.state.split()) or "gone"
                ent.last_seen = step
                r.applied.append(f"remove {ent.id}")
            continue

        changes: list[str] = []
        if ent.gone:
            if op.present is not True:
                continue
            ent.gone = False
            changes.append("back in the story")
        name = " ".join(op.name.split())
        if op.op == "update" and name and name != ent.name:
            if ent.name not in ent.names:
                ent.names.append(ent.name)
            ent.name = name
            changes.append(f"name={name}")
        look = " ".join(op.look.split())
        if op.op == "update" and look and look != ent.look:
            ent.look = look
            changes.append(f"look={look}")
        voice = " ".join(op.voice.split())
        if op.op == "update" and voice and ent.kind == "character" and voice != ent.voice:
            ent.voice = voice
            changes.append(f"voice={voice}")
        state = " ".join(op.state.split())
        if state and state != ent.state:
            ent.state = state
            changes.append(f"state={state}")
        if op.location and ent.kind != "location":
            loc = resolve_location(world, op.location)
            if loc is not None and loc.id != ent.location:
                ent.location = loc.id
                changes.append(f"location={loc.id}")
            if loc is not None and ent.id == world.protagonist and loc.id != world.here:
                _set_here(world, loc.id)
        if op.present is not None and op.present != ent.present:
            ent.present = op.present
            changes.append(f"present={op.present}")
        if ent.present:
            ent.last_seen = step
        if changes:
            r.applied.append(f"update {ent.id}: " + ", ".join(changes))

    # Everyone and everything in the scene is here.
    kept: list[str] = []
    for ref in moment.in_scene:
        ent = world.resolve(ref)
        if ent is None or ent.gone or ent.kind == "location":
            continue
        ent.present = True
        ent.location = world.here
        ent.last_seen = step
        if ent.id not in kept:
            kept.append(ent.id)
    moment.in_scene = kept
    hero = world.entities.get(world.protagonist)
    if hero is not None and not hero.gone:
        hero.present, hero.location, hero.last_seen = True, world.here, step

    # Whoever is no longer where the story is has left the scene.
    left: list[str] = []
    for ent in world.entities.values():
        if ent.kind == "location" or ent.gone or not ent.present or ent.id in kept:
            continue
        if ent.location != world.here:
            ent.present = False
            left.append(ent.id)
    if before != world.here:
        r.applied.append(f"the story moves to {world.here}" + (f"; left behind: {', '.join(left)}" if left else ""))
    elif left:
        r.applied.append("left the scene: " + ", ".join(left))

    moment.dialogue = [d for d in moment.dialogue
                       if (sp := world.resolve(d.speaker)) is not None and sp.kind == "character"]

    if index == 0:
        reason = beat.input_reason.strip()
        owed = world.owed()
        pending = [i for i in world.inputs if not i.owed]
        if pending:
            if beat.input == "none":
                r.warnings.append("player input had no outcome; recorded as deferred")
                beat.input = "deferred"
            for item in pending:
                r.outcomes.append((item.inputs, beat.input, reason))
                if beat.input == "deferred":
                    item.owed, item.reason = True, reason
                else:
                    world.inputs.remove(item)
            r.applied.append(f"player input {beat.input}" + (f": {reason}" if reason else ""))
        # Nothing resolves an owed input but the Writer saying so.
        for o in beat.owed:
            item = _owed_item(owed, o.input)
            if item is None or item not in world.inputs:
                r.warnings.append(f"owed input #{o.input} is not owed; ignored")
                continue
            why = " ".join(o.reason.split())
            world.inputs.remove(item)
            r.outcomes.append((item.inputs, o.outcome, why))
            r.applied.append(f"owed input #{item.id} (step {item.step}) {o.outcome}: {item.text!r}"
                             + (f" ({why})" if why else ""))
    return r


# ── The Editor ───────────────────────────────────────────────────────

def involved(world: WorldModel, first: int, last: int) -> set[str]:
    """The entities steps `first`-`last` involve: who and what was in the
    scene, the places the story was in, what entered, and who or what their
    action and lines name."""
    ids: set[str] = set()
    for b in world.beats:
        if first <= b.step <= last:
            if b.here:
                ids.add(b.here)
            for m in b.moments:
                ids |= set(m.in_scene)
                ids |= world.mentions(" ".join([m.action, *m.dialogue]))
            ids |= world.mentions(b.ends_on)
    ids |= {e.id for e in world.entities.values() if first <= e.first_seen <= last}
    return ids


def apply_editor(world: WorldModel, history: History, update: EditorUpdate, *, at_step: int) -> list[str]:
    """Land an Editor update: its summary and checkpoint into the history,
    each with the entities it involves; the story so far and since the last
    checkpoint; the rewritten notebook. Each portrait also lands on its
    character, so who a character is survives the notebook dropping it. An
    empty personality keeps the one the character has; a new one replaces
    it only with a `because`, so a change at heart is a recorded
    development, never a rewording.

    A checkpoint names a step after the last checkpoint, up to the one the
    Editor read up to (`at_step`). With it, the story so far is replaced when
    the Editor rewrote it, and since the last checkpoint starts again."""
    notes: list[str] = []
    text = " ".join(update.summary.split())
    if text and at_step > world.last_summary:
        first = world.last_summary + 1
        history.records.append(Summary(first=first, last=at_step, text=text,
                                       entities=sorted(involved(world, first, at_step))))
        world.last_summary = at_step
        notes.append(f"summarised steps {first}-{at_step}")

    cp = update.checkpoint
    name = " ".join(cp.name.split()) if cp is not None else ""
    turned = False
    if cp is not None and name:
        last = history.last_checkpoint()
        after = last.at if last is not None else 0
        if not after < cp.at <= at_step:
            notes.append(f"checkpoint {name!r} not kept: step {cp.at} is not after the last checkpoint "
                         f"(step {after}) and up to step {at_step}")
        else:
            first = after + 1
            ids = involved(world, first, cp.at) | world.mentions(cp.summary)
            for s in history.summaries():
                if s.last >= first and s.first <= cp.at:
                    ids |= set(s.entities)
            history.records.append(Checkpoint(name=name, first=first, at=cp.at,
                                              summary=" ".join(cp.summary.split()), noticed_at=at_step,
                                              entities=sorted(ids)))
            turned = True
            notes.append(f"checkpoint: {name} (steps {first}-{cp.at})")
            so_far = " ".join(update.story_so_far.split())
            if so_far:
                world.story_so_far, world.story_so_far_at = so_far, cp.at
                notes.append("the story so far rewritten")
            else:
                notes.append("the story so far kept: the checkpoint came without it")
    since = " ".join(update.since_checkpoint.split())
    if since or turned:
        world.since_checkpoint = since
        notes.append("since the last checkpoint " + ("rewritten" if since else "begins again"))

    world.notebook = update.notebook.model_copy(deep=True)
    notes.append("notebook updated")
    if len(world.notebook.seeds) > SEEDS_KEPT:
        notes.append(f"{len(world.notebook.seeds)} seeds; the first {SEEDS_KEPT} kept")
        del world.notebook.seeds[SEEDS_KEPT:]
    for portrait in world.notebook.characters:
        ent = world.resolve(portrait.entity)
        if ent is None or ent.kind != "character":
            continue
        portrait.entity = ent.id
        personality = " ".join(portrait.personality.split())
        because = " ".join(portrait.because.split())
        if personality and personality != ent.personality:
            if ent.personality and not because:
                notes.append(f"personality of {ent.id} kept: a new one came without `because`")
            else:
                ent.personality = personality
                ent.personality_since, ent.personality_because = at_step, because
                notes.append(f"personality of {ent.id} rewritten: {personality}"
                             + (f" (because: {because})" if because else ""))
        portrait.personality = ent.personality
        ent.lately = " ".join(portrait.lately.split())
        ent.lately_at = at_step

    world.editor_runs += 1
    world.last_editor = at_step
    return notes

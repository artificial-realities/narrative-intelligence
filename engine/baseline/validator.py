"""Validate and apply a Writer beat against the world model.

Plan → Diff → Validate → Apply. The LLM proposes, this module decides
what is structurally admissible, applies the admissible part, and
reports the rest so the caller can re-ask once and log the remainder.
Hard violations (unknown entities, a new character without a look, a
line from someone who is not a character) are the ones worth a retry;
warnings are fixed up silently.

An entity that left the story (`gone`) stays in the world: a name it had
introduced again is someone new, and an update that puts it back in the
scene brings it back.

`check` looks at the whole beat before any of it plays. `apply_clip`
applies one clip when it is emitted, so a beat the player cuts short
leaves the world exactly as far along as the picture.

The quest's scoreboard (`scoreboard.py`) is applied here too, from what
each clip claims: the time it skips, the objectives done and deeds in it,
an ending. Code checks only the mechanics: an objective or a deed the
quest does not know or has already counted, a win while a required objective
is not done, a claim after the quest ended, the deadline passing. A win
with a required objective missing is a hard violation (one re-ask), and is
never applied.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from src.models.quest import Quest, span
from src.story.compiler import shot_before
from src.story.schemas import BeatPlan, ClipSpec, EntityOp, EditorUpdate, InFrame
from src.story.history import Checkpoint, History, Summary
from src.story.scoreboard import MAX_SKIP_MINUTES, Deed, Done, Scoreboard, deed_words
from src.story.world import Entity, HintState, OpenInput, WorldModel, short_look, slugify


@dataclass
class Report:
    """What a check or an apply found. `outcomes` are what became of the
    player's inputs in the clip (the ids of the inputs, the outcome, why),
    for the player's memory once the clip airs; `deeds` the deeds the clip
    scored, and `ended` "won" or "lost" when the quest ended in it."""

    violations: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    applied: list[str] = field(default_factory=list)
    outcomes: list[tuple[list[int], str, str]] = field(default_factory=list)
    deeds: list[Deed] = field(default_factory=list)
    ended: str = ""


_LOCATION_PREFIXES = ("at ", "in ", "on ", "inside ", "the ")
# The notebook's seeds, as Editor is told: the ones that matter most.
SEEDS_KEPT = 8


def resolve_location(world: WorldModel, ref: str):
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


def _handles(op: EntityOp) -> set[str]:
    """What the rest of a beat may call something it introduces: its
    `entity`, and the `name` it is given, when Writer gives one."""
    return {slugify(ref) for ref in (op.entity, op.name) if ref.strip()}


def _introduced_name(op: EntityOp) -> str:
    """The name a new entity goes by: the `name` Writer gave it, or else its
    `entity` (written as a handle, `old_lighthouse`, it reads as words)."""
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
                r.violations.append(
                    f"{where}: new character '{op.entity}' needs a `look`, how it looks, "
                    "so it stays the same character in every later clip",
                )
                return
            if existing is not None:
                r.warnings.append(f"{where}: '{op.entity}' is someone new: the {existing.name} of clip "
                                  f"{existing.last_seen} ({existing.id}) left the story")
            if not op.voice.strip():
                r.warnings.append(f"{where}: new character '{op.entity}' has no `voice`; it will not sound "
                                  "the same from clip to clip")
            introduced.update(_handles(op))
        else:
            introduced.update(_handles(op))
    elif existing is None and slugify(op.entity) not in introduced:
        r.violations.append(
            f"{where}: {op.op} of unknown entity '{op.entity}'; use an id from "
            "'World now' or introduce it first",
        )
    elif existing is not None and existing.gone and op.op == "update" and op.present is not True:
        r.warnings.append(f"{where}: {existing.id} left the story; an update brings it back only with "
                          "`present: true`")
    if op.location:
        loc = resolve_location(world, op.location)
        if loc is None and slugify(op.location) not in introduced:
            r.warnings.append(
                f"{where}: location '{op.location}' is not a known location id; ignored "
                "(use `state` for where something sits within the location)",
            )


def check(beat: BeatPlan, world: WorldModel, *, max_clips: int = 4, quest: Quest | None = None,
          clip_seconds: float = 6.0) -> Report:
    """Pure check of the whole beat: nothing is mutated."""
    r = Report()
    if not beat.clips:
        r.violations.append("at least one clip is required")
    elif len(beat.clips) > max_clips:
        r.warnings.append(f"{len(beat.clips)} clips given; only the first {max_clips} are used")

    introduced: set[str] = set()
    for ci, clip in enumerate(beat.clips[:max_clips], start=1):
        where = f"clip {ci}"
        for op in clip.entity_ops:
            _check_op(op, world, introduced, r, where)
        for line in clip.dialogue:
            speaker = world.resolve(line.speaker)
            if (speaker is None or speaker.kind != "character") and slugify(line.speaker) not in introduced:
                r.violations.append(f"{where}: dialogue speaker '{line.speaker}' is not a known character id")
        back = {world.resolve(op.entity).id for op in clip.entity_ops
                if op.op == "update" and op.present is True and world.resolve(op.entity) is not None}
        for ref in clip.on_screen:
            ent = world.resolve(ref)
            if ent is None and slugify(ref) not in introduced:
                r.warnings.append(f"{where}: on_screen entity '{ref}' is unknown and was dropped")
            elif ent is not None and ent.gone and ent.id not in back and slugify(ref) not in introduced:
                r.warnings.append(f"{where}: on_screen entity '{ref}' left the story and was dropped; "
                                  "an update with `present: true` brings it back")

    for o in beat.owed:
        if _owed_item(world.owed(), o.input) is None:
            r.warnings.append(f"owed input #{o.input} is not owed; ignored")

    if quest is not None:
        _check_quest(beat.clips[:max_clips], world, quest, r, clip_seconds=clip_seconds)
    return r


def _claims(clip: ClipSpec) -> bool:
    return bool(clip.objectives_done or clip.deeds or clip.ending != "none")


def _check_quest(clips: list[ClipSpec], world: WorldModel, quest: Quest, r: Report, *, clip_seconds: float) -> None:
    """The beat's claims against the scoreboard, clip by clip, as they would
    land: a claim on an objective or deed the quest does not know, a win
    while a required objective is not done, and what an ending or the deadline
    leaves unplayed."""
    board = world.scoreboard
    done = {d.objective for d in board.done}
    deeds = {deed_words(d.deed) for d in board.deeds}
    ended = board.ended
    seconds = board.seconds
    limit = quest.clock.limit()
    for ci, clip in enumerate(clips, start=1):
        where = f"clip {ci}"
        if ended:
            if _claims(clip):
                r.warnings.append(f"{where}: the quest has ended; its claims are ignored")
            continue
        seconds += max(0, min(clip.minutes_pass, MAX_SKIP_MINUTES)) * 60
        if limit is not None and seconds >= limit:
            r.warnings.append(f"{where}: the deadline passes at its start ({clip.minutes_pass} minutes skipped): "
                              "the quest is lost there, and nothing after it counts")
            ended = True
            continue
        for c in clip.objectives_done:
            if quest.objective(c.objective) is None:
                r.violations.append(f"{where}: objective '{c.objective}' is not one of the quest's; use an id "
                                    "from the quest's objectives")
            elif c.objective in done:
                r.warnings.append(f"{where}: objective '{c.objective}' is already done; ignored")
            else:
                done.add(c.objective)
        for d in clip.deeds:
            said = deed_words(d.deed)
            if not said:
                r.warnings.append(f"{where}: a deed with no words; ignored")
            elif said in deeds:
                r.warnings.append(f"{where}: the deed '{d.deed}' has already been counted; ignored")
            else:
                deeds.add(said)
        if clip.ending == "won":
            unmet = [o.id for o in quest.required() if o.id not in done]
            if unmet:
                r.violations.append(
                    f"{where}: a win is claimed while the required objective{'s' if len(unmet) > 1 else ''} "
                    f"{', '.join(repr(u) for u in unmet)} {'are' if len(unmet) > 1 else 'is'} not done. "
                    "The world's rules make the goal unreachable without it: rule the attempt again by them, "
                    "and neither show nor claim the win",
                )
        if clip.ending == "lost" and quest.loss(clip.ending_loss) is None:
            r.violations.append(
                f"{where}: a loss is claimed as {clip.ending_loss or 'nothing'!r}, which is not one of the "
                "quest's ways to lose. Name the way it shows by its id; running out of time is not one: code "
                "ends the quest by itself when the clock reaches the deadline, so neither show nor claim it early",
            )
            continue
        if clip.ending != "none":
            ended = True
            if ci < len(clips):
                r.warnings.append(f"{where}: the quest ends here; the clips after it are not played")
            continue
        seconds += round(clip_seconds)
        if limit is not None and seconds >= limit:
            ended = True


def _same_shot(a: str, b: str) -> bool:
    def norm(text: str) -> str:
        words = re.sub(r"[^a-z0-9 ]", " ", text.lower()).split()
        return " ".join(w for w in words if w not in ("a", "an", "the"))
    return norm(a) == norm(b)


def _owed_item(owed: list[OpenInput], input_id: int) -> OpenInput | None:
    return next((i for i in owed if input_id in i.inputs), None)


def _cut_lands(world: WorldModel, refs: list[str], cut: str, clip_no: int):
    """Where a cut lands when no op moved the picture: nowhere new while
    anything in the shot is already here (it is a new view of this place);
    otherwise the known location the cut names, or else the one location
    everything in the shot was last at. Things introduced in this clip
    carry no evidence of where they are."""
    here = world.camera_location
    places: set[str] = set()
    for ref in refs:
        ent = world.resolve(ref)
        if ent is None or ent.gone or ent.first_seen == clip_no:
            continue
        place = ent.id if ent.kind == "location" else ent.location
        if place == here:
            return None
        if place:
            places.add(place)
    named = resolve_location(world, cut)
    if named is not None:
        return named if named.id != here else None
    if len(places) == 1:
        return world.entities.get(places.pop())
    return None


def _alias(beat: BeatPlan, index: int, introduce: EntityOp, gone_id: str, new_id: str) -> None:
    """A gone name introduced again: in the rest of the beat, the name and
    the gone one's id mean the new one, since Writer wrote them before it
    could know the new id."""
    names = _handles(introduce) | {introduce.entity.strip().lower(), introduce.name.strip().lower(), gone_id}
    names.discard("")

    def means(ref: str) -> bool:
        return ref.strip().lower() in names or slugify(ref) in names

    for clip in beat.clips[index:]:
        clip.on_screen = [new_id if means(ref) else ref for ref in clip.on_screen]
        for f in clip.in_frame:
            if means(f.entity):
                f.entity = new_id
        for line in clip.dialogue:
            if means(line.speaker):
                line.speaker = new_id
        for op in clip.entity_ops:
            if op is not introduce and op.op != "introduce" and means(op.entity):
                op.entity = new_id


def apply_clip(beat: BeatPlan, index: int, world: WorldModel, *, clip_no: int, quest: Quest | None = None,
               clip_seconds: float = 0.0) -> Report:
    """Apply clip `index` of `beat` to `world`, in place: its entity ops,
    presence from its `on_screen`, its dialogue filter, and with a `quest`
    its claims on the scoreboard and the story clock (`clip_seconds` is
    the clip's own length). The first clip also lands how the beat takes
    the player's input and resolves the owed inputs Writer names.

    Normalises the clip: `on_screen` references become entity ids,
    invalid dialogue is dropped, and a cut on the story's first clip (or
    to the shot it already opens on) is dropped; the world's shot follows
    the beat's framing and the clip's cut, and the picture's location
    follows an op or, failing one, where the cut evidently lands.
    """
    r = Report()
    clip = beat.clips[index]
    before = world.current_location()
    shown = {e.id for ref in clip.on_screen if (e := world.resolve(ref)) is not None}

    for op in clip.entity_ops:
        ent = world.resolve(op.entity)
        if op.op == "introduce" and (ent is None or ent.gone):
            if op.kind == "character" and not op.look.strip():
                continue
            namesake = ent
            eid = world._unique_id(slugify(op.entity))
            if namesake is not None:
                r.applied.append(f"{op.entity.strip()} is someone new ({eid}); {namesake.id} left the story "
                                 f"at clip {namesake.last_seen}")
                _alias(beat, index, op, namesake.id, eid)
            name = _introduced_name(op)
            look = " ".join(op.look.split())
            # A new place keeps its look too: the video model draws it from that.
            ent = Entity(
                id=eid, name=name, kind=op.kind,
                look=look, look_short=short_look(look),
                first_seen=clip_no,
            )
            if ent.kind == "character":
                ent.personality = " ".join(op.personality.split())
                ent.voice = " ".join(op.voice.split())
            if ent.kind == "prop":
                here = world.current_location()
                ent.location = here.id if here else ""
            ent.present = True
            world.entities[eid] = ent
            r.applied.append(f"introduce {ent.kind} {ent.id}" + (f" ({look})" if look else ""))
        if ent is None:
            continue

        if op.op == "remove":
            if not ent.gone:
                ent.gone = True
                ent.present = False
                ent.state = " ".join(op.state.split()) or "gone"
                ent.last_seen = clip_no
                r.applied.append(f"remove {ent.id}")
            continue

        changes: list[str] = []
        if ent.gone:
            if op.present is not True:
                continue
            # Back in the story: the update that puts it in the scene.
            ent.gone = False
            changes.append("back in the story")
        was_present = ent.present
        name = " ".join(op.name.split())
        if op.op == "update" and name and name != ent.name:
            if ent.name not in ent.names:
                ent.names.append(ent.name)
            ent.name = name
            changes.append(f"name={name}")
        look = " ".join(op.look.split())
        if op.op == "update" and look and look != ent.look:
            # The new look is restated whole on every clip, not cut short:
            # a costume change has to win over the picture, and a short look
            # cut from the new one lets the old appearance back. With the
            # whole new look on every clip a helmet stayed on in 20 of 22.
            ent.look = ent.look_short = look
            ent.look_since = clip_no
            changes.append(f"look={look}")
        # A character may get its voice when it first speaks, or a new one
        # when its voice changes for good.
        voice = " ".join(op.voice.split())
        if op.op == "update" and voice and ent.kind == "character" and voice != ent.voice:
            ent.voice = voice
            changes.append(f"voice={voice}")
        state = " ".join(op.state.split())
        if state and state != ent.state:
            ent.state = state
            changes.append(f"state={state}")
        if op.location:
            loc = resolve_location(world, op.location)
            if loc is not None:
                if loc.id != ent.location:
                    ent.location = loc.id
                    changes.append(f"location={loc.id}")
                # The camera goes where something in the picture goes. One
                # leaving the picture, or out of it already, goes there alone
                # and the camera stays; coming back to one left elsewhere is
                # going to its place, even though its location is unchanged.
                in_picture = op.present if op.present is not None else (ent.present or ent.id in shown)
                if in_picture and loc.id != world.camera_location:
                    world.camera_location = loc.id
                    for place in world.by_kind("location"):
                        place.present = place.id == loc.id
        if op.present is not None and op.present != ent.present:
            ent.present = op.present
            changes.append(f"present={op.present}")
        if was_present or ent.present:
            ent.last_seen = clip_no
        if changes:
            r.applied.append(f"update {ent.id}: " + ", ".join(changes))

    cut = " ".join(clip.cut_to.split()).rstrip(".")
    if cut and not world.clips:
        r.warnings.append(f"cut to '{cut}' dropped: the story's first clip never cuts")
        cut = ""
    elif cut and _same_shot(cut, shot_before(beat, index)):
        r.warnings.append(f"cut to '{cut}' dropped: it is the shot the clip already opens on")
        cut = ""
    clip.cut_to = cut
    if cut:
        world.shot = cut
        r.applied.append(f"cut to {cut}")
    elif index == 0 and beat.framing.strip():
        world.shot = " ".join(beat.framing.split()).rstrip(".")

    # A cut can go back to someone or something left at another location
    # without an op saying so. When no op moved the picture, the cut lands
    # where its shot evidently is (see `_cut_lands`), and everything the
    # clip shows is there, as with an op.
    if cut and before is not None and world.camera_location == before.id:
        dest = _cut_lands(world, clip.on_screen, cut, clip_no)
        if dest is not None:
            world.camera_location = dest.id
            for place in world.by_kind("location"):
                place.present = place.id == dest.id
            r.applied.append(f"the cut lands in {dest.id}")

    # Whoever is in the final image is on screen too, listed or not.
    framed: list[InFrame] = []
    for f in clip.in_frame:
        ent = world.resolve(f.entity)
        if ent is not None and not ent.gone and ent.kind != "location" and all(x.entity != ent.id for x in framed):
            framed.append(f.model_copy(update={"entity": ent.id}))
    clip.in_frame = framed
    kept: list[str] = []
    for ref in [*clip.on_screen, *(f.entity for f in framed)]:
        ent = world.resolve(ref)
        if ent is None or ent.gone:
            continue
        if ent.kind != "location":
            ent.present = True
        ent.last_seen = clip_no
        if ent.id not in kept:
            kept.append(ent.id)
    clip.on_screen = kept

    here = world.current_location()
    if here is not None:
        for eid in kept:
            if world.entities[eid].kind != "location":
                world.entities[eid].location = here.id
        if before is not None and before.id != here.id:
            left: list[str] = []
            for ent in world.entities.values():
                if ent.kind == "location" or ent.gone or not ent.present:
                    continue
                if ent.id in kept:
                    continue
                if ent.first_seen == clip_no:
                    ent.location = here.id
                elif ent.location != here.id:
                    ent.present = False
                    ent.location = ent.location or before.id
                    left.append(ent.id)
            r.applied.append(f"moved to {here.id}" + (f"; left behind at {before.id}: {', '.join(left)}" if left else ""))

    clip.dialogue = [
        d for d in clip.dialogue
        if (sp := world.resolve(d.speaker)) is not None and sp.kind == "character"
    ]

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
        # Owed inputs Writer resolves by id, delivered or let go. Nothing
        # resolves an owed input but Writer saying so.
        for o in beat.owed:
            item = _owed_item(owed, o.input)
            if item is None or item not in world.inputs:
                r.warnings.append(f"owed input #{o.input} is not owed; ignored")
                continue
            why = " ".join(o.reason.split())
            world.inputs.remove(item)
            r.outcomes.append((item.inputs, o.outcome, why))
            r.applied.append(f"owed input #{item.id} (clip {item.clip}) {o.outcome}: {item.text!r}"
                             + (f" ({why})" if why else ""))

    if quest is not None:
        _apply_quest(clip, world, quest, r, clip_no=clip_no, clip_seconds=clip_seconds)
    return r


def _apply_quest(clip: ClipSpec, world: WorldModel, quest: Quest, r: Report, *, clip_no: int,
                 clip_seconds: float) -> None:
    """Land the clip's claims on the scoreboard, in the order they happen:
    the time skipped at its start (the deadline may pass there, and then
    nothing in the clip counts), the objectives done and the deeds, the
    ending, then the clip's own seconds (the deadline may pass at its end,
    after what the clip showed)."""
    board = world.scoreboard
    limit = quest.clock.limit()
    if board.ended:
        if _claims(clip):
            r.warnings.append("the quest has ended; the clip's claims are ignored")
        board.seconds += round(clip_seconds)
        return
    skip = clip.minutes_pass
    if skip < 0 or skip > MAX_SKIP_MINUTES:
        r.warnings.append(f"minutes_pass {skip} is outside 0-{MAX_SKIP_MINUTES}; kept within it")
        skip = max(0, min(skip, MAX_SKIP_MINUTES))
    if skip:
        board.seconds += skip * 60
        r.applied.append(f"time passes: {span(skip * 60)} (now {quest.clock.label(board.seconds)})")
    if limit is not None and board.seconds >= limit:
        _time_runs_out(board, quest, r, clip_no=clip_no)
        if _claims(clip):
            r.warnings.append("the deadline passed at the clip's start; its claims are ignored")
        board.seconds += round(clip_seconds)
        return
    for c in clip.objectives_done:
        if quest.objective(c.objective) is None:
            r.warnings.append(f"objective '{c.objective}' is not one of the quest's; ignored")
        elif board.is_done(c.objective):
            r.warnings.append(f"objective '{c.objective}' is already done; ignored")
        else:
            evidence = " ".join(c.evidence.split())
            board.done.append(Done(objective=c.objective, clip=clip_no, evidence=evidence))
            r.applied.append(f"objective {c.objective} done" + (f": {evidence}" if evidence else ""))
    for d in clip.deeds:
        text = " ".join(d.deed.split()).rstrip(".")
        before = board.counted(text) if text else None
        if not deed_words(text):
            r.warnings.append("a deed with no words; ignored")
        elif before is not None:
            r.warnings.append(f"the deed '{text}' was already counted at clip {before.clip}; ignored")
        else:
            tiers = quest.scoring.good if d.kind == "good" else quest.scoring.bad
            deed = Deed(clip=clip_no, deed=text, kind=d.kind, size=d.size, points=tiers.points(d.size),
                        evidence=" ".join(d.evidence.split()))
            board.deeds.append(deed)
            r.deeds.append(deed)
            r.applied.append(f"deed {deed.label()} ({d.size} {d.kind})")
    why = " ".join(clip.ending_why.split())
    if clip.ending == "won":
        unmet = board.unmet(quest)
        if unmet:
            r.warnings.append(f"win refused: the required objective(s) {', '.join(unmet)} not done")
        else:
            board.end("won", clip=clip_no, why=why)
            r.ended = "won"
            r.applied.append("the quest is won" + (f": {why}" if why else ""))
    elif clip.ending == "lost" and quest.loss(clip.ending_loss) is None:
        r.warnings.append(f"loss refused: {clip.ending_loss or 'no way to lose'!r} is not one of the quest's")
    elif clip.ending == "lost":
        board.end("lost", clip=clip_no, why=why)
        r.ended = "lost"
        r.applied.append("the quest is lost" + (f": {why}" if why else ""))
    board.seconds += round(clip_seconds)
    if not board.ended and limit is not None and board.seconds >= limit:
        _time_runs_out(board, quest, r, clip_no=clip_no)


def _time_runs_out(board: Scoreboard, quest: Quest, r: Report, *, clip_no: int) -> None:
    """The deadline ends the quest by itself: lost, as the quest says."""
    board.end("lost", clip=clip_no, why=f"The deadline passed. {quest.clock.when_time_runs_out}")
    # The quest ended when time ran out, even when a skip went past it, so
    # the end card's story time is the deadline's.
    limit = quest.clock.limit()
    if limit is not None:
        board.outcome_at = min(board.outcome_at, limit)
    r.ended = "lost"
    r.applied.append(f"the deadline passed ({quest.clock.label(board.outcome_at)}): the quest is lost")


def involved(world: WorldModel, first: int, last: int) -> set[str]:
    """The entities clips `first`-`last` involve: who and what was on
    screen, the places the picture was in, what entered, and who or what
    their action and lines name."""
    ids: set[str] = set()
    for c in world.clips:
        if first <= c.clip <= last:
            ids |= set(c.on_screen)
            if c.location:
                ids.add(c.location)
            ids |= world.mentions(" ".join([c.action, c.end_state, *c.dialogue]))
    ids |= {e.id for e in world.entities.values() if first <= e.first_seen <= last}
    return ids


def apply_editor(world: WorldModel, history: History, update: EditorUpdate, *, at_clip: int,
                 quest: Quest | None = None) -> list[str]:
    """Land an Editor update: its summary and checkpoint into the story's
    history, each with the entities it involves; the story so far and
    since the last checkpoint; the rewritten notebook; where the quest's
    hints stand with the player (a hint the quest lacks is dropped; one
    Editor does not mention keeps its standing). Each portrait also
    lands on its character, so who a character is survives the notebook
    dropping it. An empty personality keeps the one the character has; a
    new one replaces it only with a `because` (what in the story changed
    it), so a core change is a recorded development, never a rewording. A
    first personality needs none.

    A checkpoint names a clip after the last checkpoint, up to the one
    Editor read up to (`at_clip`). With it, the story so far is replaced
    when Editor rewrote it (else the old one stands, up to the checkpoint it
    was written at, and the roles read the checkpoints after it), and
    since the last checkpoint starts again from what Editor wrote."""
    notes: list[str] = []
    history.truncate(world.history_count)

    text = " ".join(update.summary.split())
    if text and at_clip > world.last_summary:
        first = world.last_summary + 1
        history.records.append(Summary(first_clip=first, last_clip=at_clip, text=text,
                                       entities=sorted(involved(world, first, at_clip))))
        world.last_summary = at_clip
        notes.append(f"summarised clips {first}-{at_clip}")

    cp = update.checkpoint
    name = " ".join(cp.name.split()) if cp is not None else ""
    turned = False
    if cp is not None and name:
        last = history.last_checkpoint()
        after = last.at if last is not None else 0
        if not after < cp.at <= at_clip:
            notes.append(f"checkpoint {name!r} not kept: clip {cp.at} is not after the last checkpoint "
                         f"(clip {after}) and up to clip {at_clip}")
        else:
            first = after + 1
            ids = involved(world, first, cp.at) | world.mentions(cp.summary)
            for s in history.summaries():
                if s.last_clip >= first and s.first_clip <= cp.at:
                    ids |= set(s.entities)
            history.records.append(Checkpoint(name=name, first_clip=first, at=cp.at,
                                              summary=" ".join(cp.summary.split()), noticed_at=at_clip,
                                              entities=sorted(ids)))
            turned = True
            notes.append(f"checkpoint: {name} (clips {first}-{cp.at})")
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
    world.history_count = len(history.records)

    # A copy, so the raw update recorded in editor.jsonl stays as Editor wrote it.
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
                ent.personality_since, ent.personality_because = at_clip, because
                notes.append(f"personality of {ent.id} rewritten: {personality}"
                             + (f" (because: {because})" if because else ""))
        portrait.personality = ent.personality
        ent.lately = " ".join(portrait.lately.split())
        ent.lately_at = at_clip

    if quest is not None:
        for h in update.hints:
            if quest.hint(h.hint) is None:
                notes.append(f"hint {h.hint!r} is not one of the quest's; dropped")
                continue
            note = " ".join(h.note.split())
            known = next((x for x in world.hints if x.hint == h.hint), None)
            if known is None:
                world.hints.append(HintState(hint=h.hint, status=h.status, clip=at_clip, note=note))
            elif (known.status, known.note) != (h.status, note):
                known.status, known.clip, known.note = h.status, at_clip, note
            else:
                continue
            notes.append(f"hint {h.hint}: {h.status}" + (f" ({note})" if note else ""))

    world.editor_runs += 1
    world.last_editor = at_clip
    return notes

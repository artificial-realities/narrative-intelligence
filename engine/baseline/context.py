"""Context assembly: renders the world model into prompt sections.

Everything the roles read comes through here, so the prompt budget is
decided in one place: what is in the scene in full, with each character's
current state; who is elsewhere by a line each (except absent characters
the story is pointing at, recalled in full); recent beats word for word;
and the past at decreasing detail: the most recent summaries, since the
last checkpoint, the story so far, and the part of the past each thing
coming back into the story was in (`coming_back`). Every list is capped,
so a prompt does not grow with the story.

The system prompts (each role's craft, the content policy, the canon and
the output contract) do not change after Genesis, so the API's prompt
cache can hit; everything that moves goes into the user prompt.
"""

from __future__ import annotations

from engine.baseline.history import Checkpoint, History, Summary
from engine.baseline.player import Input, Outcome, PlayerMemory
from engine.baseline.world import BeatRecord, Entity, WorldModel


# ── The system prompt's world section (stable after Genesis) ────────

def format_canon(world: WorldModel) -> str:
    """The reality as Genesis began it: what the player was told, the tone,
    the protagonist, the places and things that matter, and the truths."""
    c = world.canon
    hero = world.entities.get(world.protagonist)
    out = [f"**What the player was told** (before they took over): {c.briefing}"]
    if c.tone:
        out.append(f"**Tone:** {c.tone}")
    if hero is not None:
        out.append(f"**The protagonist:** `{hero.id}` {hero.name}, whom the player guides.")
    places = [e for e in world.by_kind("location") if e.id in c.about]
    if places:
        out += ["", "**Places:**"] + [f"- `{e.id}` {e.name}: {c.about[e.id]}" for e in places]
    things = [e for e in world.entities.values() if e.kind != "location" and e.id in c.about]
    if things:
        out += ["", "**Things that matter:**"] + [f"- `{e.id}` {e.name}: {c.about[e.id]}" for e in things]
    if c.truths:
        out += ["", "**The world's truths** (secret: never said by the narration; they come out only through "
                    "the world, when someone who knows says it or something seen shows it):"]
        out += [f"- {t}" for t in c.truths]
    if c.premise:
        out += ["", f"**The premise it began from:** {c.premise}"]
    return "\n".join(out)


# ── User-prompt sections (change every call) ───────────────────────

def format_notebook(world: WorldModel) -> str:
    """The Editor's notebook as the Writer reads it."""
    nb = world.notebook
    if not nb.characters and not nb.alive and not nb.seeds and not nb.world_moves:
        return "(The Editor has not written the notebook yet.)"
    out: list[str] = []
    if nb.characters:
        out.append("**Characters**")
        for ch in nb.characters:
            ent = world.resolve(ch.entity)
            if ent is not None and ent.kind == "character":
                bits = _who(ent, dated=False)
            else:
                bits = [b for b in (ch.personality and f"personality: {ch.personality}",
                                    ch.lately and f"lately: {ch.lately}") if b]
            out.append(" · ".join([f"- `{ch.entity}`", *bits]))
    if nb.alive:
        out.append(f"\n**What is alive**\n{nb.alive}")
    if nb.seeds:
        out.append("\n**Seeds**")
        out += [f"- {s.seed} → {s.potential}" for s in nb.seeds]
    if nb.world_moves:
        out.append(f"\n**The world's next moves** (on their own, whether or not the protagonist is there)\n"
                   f"{nb.world_moves}")
    if nb.intentions:
        out.append(f"\n**Loose intentions**\n{nb.intentions}")
    return "\n".join(out)


PRESENT_IN_FULL = 12
RECALLED_IN_FULL = 6
# Absent characters and things not in the scene, one line each, the most
# recently seen first; the rest are counted.
AWAY_LISTED = 12
GONE_LISTED = 12


def _more(items: list, shown: int, what: str) -> str:
    return f" (+{len(items) - shown} more, {what})" if len(items) > shown else ""


def _who(ent: Entity, *, dated: bool) -> list[str]:
    """Who a character is: its personality (with the development that last
    changed it, if one did) and how it has been lately."""
    bits: list[str] = []
    if ent.personality:
        changed = (f" (changed at step {ent.personality_since}: {ent.personality_because})"
                   if ent.personality_because else "")
        bits.append(f"personality{changed}: {ent.personality}")
    if ent.lately:
        bits.append(f"lately (as of step {ent.lately_at}): {ent.lately}" if dated else f"lately: {ent.lately}")
    return bits


def _name(ent: Entity) -> str:
    return ent.name + (f" (once {', '.join(ent.names)})" if ent.names else "")


def _character(ent: Entity, portrayed: set[str], lead: list[str]) -> str:
    """One character in full. Who it is comes from the notebook for the
    characters the Editor portrays; any other carries it here, so a newcomer,
    or one coming back, is still who it was."""
    bits = [f"- {ent.id} (character): {_name(ent)}", *lead]
    if ent.look:
        bits.append(f"looks: {ent.look}")
    if ent.id not in portrayed:
        bits += _who(ent, dated=True)
    if ent.voice:
        bits.append(f"voice: {ent.voice}")
    return " · ".join(bits)


def _first_sentence(text: str) -> str:
    text = " ".join(text.split())
    for stop in (". ", "! ", "? "):
        cut = text.find(stop)
        if cut > 0:
            text = text[: cut + 1]
    return text


def named_now(world: WorldModel, player_input: str = "", recent: int = 4,
              memory: PlayerMemory | None = None) -> set[str]:
    """The entities named in what the roles read this call: the player's input,
    their recent and owed inputs, the Editor's understanding of them, the
    notebook, the state of what is in the scene, the recent beats. Code only
    matches names: which mentions matter is the roles' judgment, and the
    Editor keeps something in reach by naming it."""
    nb = world.notebook
    texts = [player_input, nb.alive, nb.intentions, nb.world_moves]
    if memory is not None:
        texts += [s.text for s in memory.inputs()[-RECENT_INPUTS:]]
        understanding = memory.understanding()
        if understanding is not None:
            texts += [r.reading for r in understanding.readings] + [understanding.lately]
    texts += [i.text for i in world.owed()]
    texts += [f"{s.seed} {s.potential}" for s in nb.seeds]
    texts += [c.lately for c in nb.characters]
    texts += [f"{e.state} {e.lately}" for e in world.present_entities()]
    for b in world.beats[-recent:] if recent > 0 else []:
        texts += [b.ends_on] + [m.action for m in b.moments] + [d for m in b.moments for d in m.dialogue]
    return world.mentions(" ".join(t for t in texts if t))


def recalled(world: WorldModel, named: set[str]) -> list[Entity]:
    """Absent characters the story is pointing at: left where the story is
    now, or named, or their place named. Those are shown in full, so a
    return is written knowing who comes back; the rest stay one line each."""
    here = world.here
    found = [e for e in world.by_kind("character")
             if not e.present and not e.gone
             and ((here and e.location == here) or e.id in named or e.location in named)]
    found.sort(key=lambda e: (e.location != here, -e.last_seen))
    return found[:RECALLED_IN_FULL]


def format_world_now(world: WorldModel, recall: list[Entity] = ()) -> str:
    """The world as it is now. `recall` (from `recalled`) are the absent
    characters shown in full."""
    out: list[str] = []
    here = world.location()
    if here is None:
        out.append("Location: (none)")
    else:
        out.append(f"Location: `{here.id}` {here.name}" + (f" · looks: {here.look}" if here.look else "")
                   + (f" · now: {here.state}" if here.state else ""))
    portrayed = {e.id for c in world.notebook.characters if (e := world.resolve(c.entity)) is not None}
    present = world.present_entities()
    if present:
        present.sort(key=lambda e: (e.kind != "character", -e.last_seen))
        full, rest = present[:PRESENT_IN_FULL], present[PRESENT_IN_FULL:]
        out.append("In the scene:")
        for ent in full:
            if ent.kind == "character":
                now = ent.state or "(not recorded yet: describe it in your first op)"
                out.append(_character(ent, portrayed, [f"now: {now}"]))
                continue
            now = f" · now: {ent.state}" if ent.state else ""
            out.append(f"- {ent.id} ({ent.kind}): {_name(ent)}{now}" + (f" · looks: {ent.look}" if ent.look else ""))
        if rest:
            out.append("Also in the scene (seen less recently): " + ", ".join(f"`{e.id}`" for e in rest))
    else:
        out.append("In the scene: (nothing but the place)")

    def where(e) -> str:
        if here is not None and e.location == here.id:
            return "left here" if e.last_seen else "here"
        return f"at `{e.location}`" if e.location else ""

    def seen(e) -> str:
        return f"last seen step {e.last_seen}" if e.last_seen else "not met yet"

    away = [e for e in world.by_kind("character") if not e.present and not e.gone]
    full_ids = {e.id for e in recall}
    full = [e for e in away if e.id in full_ids]
    if full:
        out.append("Characters not in the scene that the story is pointing at (named in what you read, "
                   "or left where the story is):")
        for e in full:
            lead = [seen(e), where(e)] + ([f"then: {e.state}"] if e.state else [])
            out.append(_character(e, portrayed, [b for b in lead if b]))
    rest = sorted((e for e in away if e.id not in full_ids), key=lambda e: -e.last_seen)
    if rest:
        # Who each one is, at a glance, so the story can bring back someone it
        # has rather than invent someone like them.
        def about(e) -> str:
            bits = [seen(e), where(e), e.state and f"then: {e.state}",
                    e.personality and _first_sentence(e.personality),
                    e.lately and f"lately (step {e.lately_at}): {_first_sentence(e.lately)}"]
            return " · ".join(b for b in bits if b)
        out.append(("Other characters" if full else "Characters") + " not in the scene (the most recently seen first):")
        out.extend(f"- `{e.id}` {_name(e)}: {about(e)}" for e in rest[:AWAY_LISTED])
        if len(rest) > AWAY_LISTED:
            out.append(f"- and {len(rest) - AWAY_LISTED} more, seen longer ago: "
                       + ", ".join(f"`{e.id}`" for e in rest[AWAY_LISTED:AWAY_LISTED * 3])
                       + (" …" if len(rest) > AWAY_LISTED * 3 else ""))
    dormant = sorted(world.dormant_things(), key=lambda e: -e.last_seen)
    if dormant:
        out.append("Things not in the scene (fair game for callbacks): "
                   + ", ".join(f"`{e.id}` ({seen(e)}" + (f", at `{e.location}`" if e.location else "") + ")"
                               for e in dormant[:AWAY_LISTED])
                   + _more(dormant, AWAY_LISTED, "seen longer ago"))
    places = [e for e in world.by_kind("location") if here is None or e.id != here.id]
    if places:
        out.append("Other places: " + ", ".join(f"`{e.id}` {e.name}" for e in places))
    gone = world.gone()
    if gone:
        out.append("Gone from the story (an update with `present: true` brings one back; introducing a name of "
                   "theirs makes someone new): "
                   + "; ".join(f"`{e.id}` {e.name} ({e.kind}, step {e.last_seen}: {e.state})" for e in gone[:GONE_LISTED])
                   + _more(gone, GONE_LISTED, "earlier"))
    return "\n".join(out)


# ── The player ──────────────────────────────────────────────────────

# The player's latest inputs, shown to both roles with how long ago they
# came and what the story did with them.
RECENT_INPUTS = 4
MARKS_FOR_WRITER = 5
MARKS_FOR_EDITOR = 10
EARLIER_INPUTS_FOR_EDITOR = 10
RECENT_MARKS = 2
OWED_SHOWN = 12


def _at(step: int) -> str:
    return f"after step {step}" if step else "before the first step"


def _evidence(inputs: dict[int, Input], grounds: list[int], *, ids: bool) -> str:
    cited = [inputs[g] for g in grounds if g in inputs]
    at = sorted(s.step for s in cited)
    bits = [f"{len(cited)} input{'s' if len(cited) != 1 else ''}"]
    if ids:
        bits[0] += ": " + ", ".join(f"#{s.id}" for s in cited)
    if at:
        bits.append(f"step {at[0]}" if at[0] == at[-1] else f"steps {at[0]}-{at[-1]}")
    return "; ".join(bits)


def _understanding(memory: PlayerMemory, *, ids: bool) -> list[str]:
    u = memory.understanding()
    if u is None:
        return []
    inputs = {s.id: s for s in memory.inputs()}
    out = [f"- {r.reading} ({_evidence(inputs, r.grounds, ids=ids)})" for r in u.readings]
    if u.lately:
        out.append(f"Lately: {u.lately}")
    if u.unknown:
        out.append(f"Unknown: {u.unknown}")
    return out


def _marks(memory: PlayerMemory, play: set[str], cap: int, *, ids: bool,
           cited: set[int] = frozenset()) -> tuple[list[str], int]:
    """The standing marks that touch the moment or cite one of the inputs
    `cited`, and the most recent ones, oldest first; and how many others are
    kept but not shown."""
    marks = memory.marks()
    chosen = {m.id for m in marks if set(m.entities) & play or set(m.inputs) & cited}
    chosen |= {m.id for m in marks[-RECENT_MARKS:]}
    shown = [m for m in marks if m.id in chosen][-cap:]
    out = [(f"- [mark {m.id}] " if ids else "- ") + f"{m.mark} (step {m.step}"
           + (f"; from {', '.join(f'#{i}' for i in m.inputs)}" if ids else "") + ")" for m in shown]
    return out, len(marks) - len(shown)


def _input(memory: PlayerMemory, said: Input, *, full: bool) -> str:
    head = f"- #{said.id} ({_at(said.step)}"
    if full and said.during:
        head += f", while: {said.during.rstrip('.')}"
    head += f'): "{said.text}"'
    outcomes = [f"{o.outcome} at step {o.step}" + (f" ({o.reason})" if full and o.reason else "")
                for o in memory.outcomes() if said.id in o.inputs]
    return head + " → " + ("; ".join(outcomes) if outcomes else "not answered yet")


def _ago(world: WorldModel, step: int) -> str:
    age = max(0, world.step - step)
    return f"{age} step{'s' if age != 1 else ''} ago"


def _recent(world: WorldModel, memory: PlayerMemory) -> list[str]:
    """The player's latest inputs the story has answered, newest last, each
    with how long ago it came and how the story took it; the open ones (this
    beat's, the owed) are shown on their own."""
    open_ids = {n for i in world.inputs for n in i.inputs}
    out = []
    for s in [s for s in memory.inputs() if s.id not in open_ids][-RECENT_INPUTS:]:
        took = [o for o in memory.outcomes() if s.id in o.inputs]
        how = (took[-1].outcome + (f": {took[-1].reason}" if took[-1].reason else "")) if took else "not answered yet"
        out.append(f'- {_ago(world, s.step)}: "{s.text}" → {how}')
    return out


def format_player(world: WorldModel, memory: PlayerMemory, current_input: str, *,
                  recall: list[Entity] = ()) -> str:
    """The player as the Writer reads it: this beat's input, what they said
    lately, what is owed, the Editor's understanding, the marks that touch
    the moment."""
    text = (current_input or "").strip()
    out = [f'Player input for this beat: "{text}"' if text else "No player input for this beat."]
    recent = _recent(world, memory)
    if recent:
        out.append("What they said lately (newest last), how long ago, and how the story took it:")
        out.extend(recent)
    owed = world.owed()
    if owed:
        out.append("Earlier inputs still owed (deferred), each until a beat delivers it or lets it go:")
        older = owed[:-OWED_SHOWN]
        if older:
            out.append(f"- {len(older)} older: " + ", ".join(f"#{i.id} (step {i.step})" for i in older))
        for i in owed[-OWED_SHOWN:]:
            out.append(f'- #{i.id} ({_ago(world, i.step)}): "{i.text}" (deferred: {i.reason or "no reason given"})')
    understanding = _understanding(memory, ids=False)
    if understanding:
        out.append("The Editor's understanding of them (each reading with the inputs it rests on):")
        out.extend(understanding)
    marks, _ = _marks(memory, in_play(world, world.mentions(text), recall), MARKS_FOR_WRITER, ids=False)
    if marks:
        out.append("Their marks on this story that touch the moment (what came from them):")
        out.extend(marks)
    return "\n".join(out)


def format_player_editor(world: WorldModel, memory: PlayerMemory, *, upto: int, recall: list[Entity] = ()) -> str:
    """The player as the Editor reads it: its understanding as last written,
    the inputs new since then (or newly answered) in full, earlier inputs the
    moment or its readings touch, and the marks that touch the moment."""
    u = memory.understanding()
    inputs = [r for r in memory.records[:upto] if isinstance(r, Input)]
    fresh = memory.records[u.seen if u else 0:upto]
    new_ids = {r.id for r in fresh if isinstance(r, Input)}
    new_ids |= {i for r in fresh if isinstance(r, Outcome) for i in r.inputs}
    new = [s for s in inputs if s.id in new_ids]

    understanding = _understanding(memory, ids=True)
    out = ["Your understanding of them as last written:" if understanding
           else "(Your understanding of them is empty so far.)"]
    out.extend(understanding)
    if new:
        out.append("Their inputs new since then, with what they had just seen and what the story did:")
        out.extend(_input(memory, s, full=True) for s in new)
    else:
        out.append("They have said nothing new since." if inputs else "They have said nothing yet.")
    play = in_play(world, world.mentions(" ".join(s.text for s in new)), recall) | {e for s in new for e in s.entities}
    cited = {g for r in u.readings for g in r.grounds} if u else set()
    older = [s for s in inputs if s.id not in new_ids]
    latest = {s.id for s in older[-RECENT_INPUTS:]}
    earlier = [s for s in older if s.id in cited or s.id in latest or set(s.entities) & play][-EARLIER_INPUTS_FOR_EDITOR:]
    if earlier:
        out.append("Earlier inputs: the latest, and those this moment or your readings touch:")
        out.extend(_input(memory, s, full=False) for s in earlier)
    marks, unshown = _marks(memory, play, MARKS_FOR_EDITOR, ids=True,
                            cited={s.id for s in new} | {s.id for s in earlier})
    if marks:
        out.append("Their marks (what came from them), each with its id:")
        out.extend(marks)
    if len(older) > len(earlier) or unshown:
        out.append(f"(Kept but not shown: {len(older) - len(earlier)} earlier inputs, {unshown} marks.)")
    return "\n".join(out)


# ── The story's past ────────────────────────────────────────────────

SUMMARIES_FOR_WRITER = 3
SUMMARIES_FOR_EDITOR = 6
# The part of the past shown for what comes back into the story, at most.
PAST_FOR_WRITER = (2, 3)          # checkpoints, summaries
PAST_FOR_EDITOR = (4, 4)
CHECKPOINTS_NAMED = 10


def in_play(world: WorldModel, named: set[str], recall: list[Entity] = ()) -> set[str]:
    """What the moment touches: what is in the scene, the place the story is
    in, the absent characters recalled, and everything `named`."""
    ids = {e.id for e in world.present_entities()} | {e.id for e in recall} | named
    if world.here:
        ids.add(world.here)
    return ids


def coming_back(world: WorldModel, history: History, play: set[str], *, shown: int) -> list[str]:
    """What is in play now whose past the roles do not see: it is part of the
    story's history, but of none of the `shown` most recent summaries.
    Something that never left is in those and never comes back; something
    that returns after a long time brings its past with it. Most recent
    first."""
    summaries = history.summaries()
    visible = {e for s in summaries[-shown:] for e in s.entities} if shown > 0 else set()
    last: dict[str, int] = {}
    for r in history.records:
        for e in r.entities:
            last[e] = max(last.get(e, 0), r.last if isinstance(r, Summary) else r.at)
    back = [e for e in play if e in last and e not in visible and e in world.entities]
    # A set's iteration order varies across processes. The order here
    # reaches prompt labels and decides ties at the retrieval caps.
    return sorted(back, key=lambda e: (-last[e], e))


def _past(history: History, back: list[str], *, shown: int,
          caps: tuple[int, int]) -> list[tuple[Summary | Checkpoint, list[str]]]:
    """For each entity coming back, the most recent checkpoint and summary it
    was part of (outside the `shown` ones), within `caps`; each record once,
    in story order."""
    summaries = history.summaries()
    older = summaries[:-shown] if shown > 0 else summaries
    checkpoints = history.checkpoints()
    chosen: dict[int, list[str]] = {}
    left = {"checkpoint": caps[0], "summary": caps[1]}
    for e in back:
        for kind, pool in (("checkpoint", checkpoints), ("summary", older)):
            r = next((r for r in reversed(pool) if e in r.entities), None)
            if r is None:
                continue
            if id(r) in chosen:
                chosen[id(r)].append(e)
            elif left[kind] > 0:
                left[kind] -= 1
                chosen[id(r)] = [e]
    by_id = {id(r): r for r in history.records}
    picked = sorted(chosen, key=lambda i: (by_id[i].first, isinstance(by_id[i], Summary)))
    return [(by_id[i], chosen[i]) for i in picked]


def _span(r: Summary | Checkpoint) -> str:
    return f'"{r.name}" (steps {r.first}-{r.at})' if isinstance(r, Checkpoint) else f"Steps {r.first}-{r.last}"


def format_memory(world: WorldModel, history: History, back: list[str], *, recent: int,
                  caps: tuple[int, int]) -> str:
    """The story's past as a role reads it, oldest first: the story so far,
    any checkpoint since that it does not yet hold, the story since the last
    checkpoint, the part of the past each thing in `back` was in, and the
    `recent` most recent summaries."""
    out: list[str] = []
    checkpoints = history.checkpoints()
    if world.story_so_far:
        at = world.story_so_far_at
        name = next((c.name for c in checkpoints if c.at == at), "")
        out.append(f'The story so far (up to "{name}", step {at}):\n{world.story_so_far}')
    for c in checkpoints:
        if c.at > world.story_so_far_at:
            out.append(f"{_span(c)}: {c.summary}")
    last = checkpoints[-1] if checkpoints else None
    if world.since_checkpoint:
        first = last.at + 1 if last else 1
        span = f" (steps {first}-{world.last_summary})" if world.last_summary >= first else ""
        since = f'Since "{last.name}"' if last else "From the beginning"
        out.append(f"{since}{span}:\n{world.since_checkpoint}")
    for r, ents in _past(history, back, shown=recent, caps=caps):
        who = ", ".join(f"`{e}`" for e in ents)
        out.append(f"{_span(r)}, when {who} {'was' if len(ents) == 1 else 'were'} last part of the story: "
                   + (r.summary if isinstance(r, Checkpoint) else r.text))
    for s in history.summaries()[-recent:] if recent > 0 else []:
        out.append(f"{_span(s)}: {s.text}")
    return "\n\n".join(out) if out else "(nothing summarised yet; the recent beats are the whole story)"


def _beat(b: BeatRecord, *, full: bool) -> str:
    head = f"[step {b.step} · \"{b.intent}\"]"
    lines = [head]
    if b.input:
        lines.append(f'  player: "{b.input}" → {b.taken}' + (f" ({b.taken_why})" if full and b.taken_why else ""))
    if b.ruling:
        lines.append(f"  ruling: {b.ruling}")
    for m in b.moments:
        lines.append(f"  - {m.action}")
        if m.dialogue:
            lines.append("    said: " + " / ".join(m.dialogue))
        if m.in_scene:
            lines.append("    in the scene: " + ", ".join(m.in_scene))
        if full and m.changes:
            lines.append("    world: " + "; ".join(m.changes))
    if b.ends_on:
        lines.append(f"  ends on: {b.ends_on}")
    return "\n".join(lines)


def format_recent(world: WorldModel, count: int) -> str:
    beats = world.beats[-count:] if count > 0 else []
    if not beats:
        return "(no beats yet; you are opening the story)"
    return "\n\n".join(_beat(b, full=False) for b in beats)


def format_beats_since(world: WorldModel, since: int) -> str:
    beats = world.beats_since(since)
    if not beats:
        return "(no beats since the last summary)"
    return "\n\n".join(_beat(b, full=True) for b in beats)


def format_checkpoints(world: WorldModel, history: History) -> str:
    """For the Editor: the checkpoints so far, how long ago the last was, how
    long the two rolling summaries are, and the steps a new one can name."""
    checkpoints = history.checkpoints()
    if checkpoints:
        named = "; ".join(f'"{c.name}" at step {c.at}' for c in checkpoints[-CHECKPOINTS_NAMED:])
        earlier = len(checkpoints) - CHECKPOINTS_NAMED
        last = checkpoints[-1]
        runs = sum(1 for s in history.summaries() if s.last > last.at)
        out = [f"So far ({len(checkpoints)}, one every {last.at // len(checkpoints)} steps on average): "
               + (f"{earlier} earlier, then " if earlier > 0 else "") + named + ".",
               f"The last one is {world.step - last.at} steps ago; you have summarised {runs} "
               f"run{'s' if runs != 1 else ''} since."]
    else:
        last = None
        out = [f"None so far: the story has run {world.step} steps without one."]
    so_far = len(world.story_so_far.split())
    out.append((f"The story so far is {so_far} words. " if so_far else "There is no story so far yet. ")
               + f"Since the last checkpoint is {len(world.since_checkpoint.split())} words.")
    first = (last.at if last else 0) + 1
    out.append(f"A new one can be named at steps {first}-{world.step}." if first <= world.step
               else "No step can be named yet.")
    return "\n".join(out)

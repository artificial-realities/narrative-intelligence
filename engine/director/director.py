"""The Director's call and how its moves are applied.

The Director reads everything (the truths, the agendas, what happened off
screen, the recent beats, the player's inputs) and returns a `Direction`.
Code applies the move within limits it can check:

- a **cut** moves the clock forward, at most `longest_cut` minutes and never
  backwards; the World then decides everything that came due on the way;
- a **press** adds one step to an agenda, no earlier than now and at most a
  day ahead, never for the protagonist or anyone in the scene, and not
  within `press_gap` steps of the last press. Code also makes the
  Director's proposed press when it holds and `press_after` steps have
  passed since the last turn (as the Director dates it) or press, with no
  pressed step still to come (a *rhythm* press): the model reads the story
  and chooses what to press, the engine decides when;
- the **frame** is passed to the Writer as a note.

Whatever is refused is traced with the reason.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from engine.baseline.context import format_canon, format_recent, format_world_now
from engine.baseline.world import WorldModel
from engine.director.prompts import ask, policy, prompt
from engine.director.schemas import Direction, Press, Thread
from engine.living import world as offscreen
from engine.living.schemas import Agenda, AgendaStep

ATTEMPTS = 2
INPUTS_SHOWN = 6
MOVES_SHOWN = 8
DAY = 24 * 60


class Move(BaseModel):
    """One applied (or refused) move and the reading it was made on, for the
    Director's own memory."""

    step: int
    move: str
    what: str
    reading: str = ""


class Notes(BaseModel):
    """What the Director keeps between calls: its threads and its moves."""

    threads: list[Thread] = Field(default_factory=list)
    moves: list[Move] = Field(default_factory=list)
    # The minutes at which pressed steps are due.
    pressed: list[int] = Field(default_factory=list)

    def last_press(self) -> int | None:
        steps = [m.step for m in self.moves if m.move in ("press", "rhythm press")]
        return max(steps) if steps else None



def system_prompt(world: WorldModel) -> str:
    return prompt("director.system", policy=policy(), world=format_canon(world))


def format_threads(threads: list[Thread]) -> str:
    if not threads:
        return "(none yet)"
    return "\n".join(f"- {t.question} Stakes: {t.stakes} Carried by: {', '.join(t.who) or '?'}. "
                     f"The player knows {t.player_knows}. Heat {t.heat}." for t in threads)


def format_moves(moves: list[Move]) -> str:
    return "\n".join(f"- step {m.step} ({m.reading}): {m.move}" + (f": {m.what}" if m.what else "")
                     for m in moves[-MOVES_SHOWN:]) or "(none yet)"


def format_player(world: WorldModel, text: str) -> str:
    earlier = [i for i in world.inputs if i.text.strip()]
    if text:
        earlier = earlier[:-1]
    lines = [f"This step the player typed: {text}" if text else "This step the player typed nothing."]
    if earlier:
        lines.append("Before that (newest last):")
        lines += [f"- step {i.step}: {i.text}" for i in earlier[-INPUTS_SHOWN:]]
    return "\n".join(lines)


async def direct(world: WorldModel, off: offscreen.Offscreen, notes: Notes, llm, trace, *, text: str,
                 status: str, recent_beats: int) -> Direction | None:
    story = " ".join(t for t in (world.story_so_far, world.since_checkpoint) if t.strip()) or "(only the recent beats)"
    user = prompt(
        "director.user",
        now=off.label(), minute=off.now, step=world.step,
        player=format_player(world, text),
        status=status,
        recent=format_recent(world, recent_beats),
        story=story,
        chronicle=offscreen.format_chronicle(off, off.chronicle[-offscreen.CHRONICLE_FOR_WORLD:]),
        agendas=offscreen.format_agendas(off),
        world_now=format_world_now(world),
        threads=format_threads(notes.threads),
        moves=format_moves(notes.moves),
    )
    failures = []
    for _ in range(ATTEMPTS):
        result, why = await ask(llm, "director", system_prompt(world), user, Direction)
        if result is not None:
            return result
        failures.append(why)
    trace.event("director_failed", why=failures)
    return None


def apply(d: Direction, world: WorldModel, off: offscreen.Offscreen, notes: Notes, *, longest_cut: int,
          press_gap: int, press_after: int = 0) -> tuple[str, list[str], str]:
    """Apply the move: returns what was done (`hold`, `cut`, `press`, or
    `rhythm press` when the engine made the proposed press because nothing
    turned for `press_after` steps), the refusals, and the note for the
    Writer. `press_after` 0 never presses on rhythm."""
    step = world.step
    notes.threads = d.threads[:5]
    refused: list[str] = []
    done, what, note = "hold", "", ""
    quiet = step - max(min(d.last_turn, step), notes.last_press() or 0)
    waiting = any(at > off.now for at in notes.pressed)
    rhythm = d.move == "hold" and press_after > 0 and quiet >= press_after and not waiting
    if d.move == "cut":
        target = min(d.cut_to, off.now + longest_cut)
        if target <= off.now:
            refused.append(f"cut to minute {d.cut_to}: not later than now ({off.now})")
        else:
            began, skipped = off.label(), offscreen.span(target - off.now)
            off.now = target
            done, what = "cut", f"{began} to {off.label()}"
            note = f" **The story cuts ahead** {skipped}, from {began} to {off.label()}."
    elif d.move == "press" or rhythm:
        kind = "press" if d.move == "press" else "rhythm press"
        if not d.press:
            refused.append(f"{kind} with no step")
        else:
            why = _press(d.press[0], world, off, notes, step=step, press_gap=press_gap)
            if why:
                refused.append(f"{kind}: {why}")
            else:
                p = d.press[0]
                done, what = kind, f"{p.who} at {off.label(p.at)}: {' '.join(p.what.split())}"
    frame = " ".join(d.frame.split())
    if frame:
        note += f" **The Director's note for this beat:** {frame}"
    move = done if not refused else ("rhythm press" if rhythm else d.move) + " (refused)"
    notes.moves.append(Move(step=step, move=move, what=what, reading=d.reading))
    notes.moves = notes.moves[-MOVES_SHOWN:]
    return done, refused, note


def _press(p: Press, world: WorldModel, off: offscreen.Offscreen, notes: Notes, *, step: int,
           press_gap: int) -> str:
    """Add the pressed step to its agenda; returns why not, or ""."""
    last = notes.last_press()
    if last is not None and step - last < press_gap:
        return f"the last press was at step {last}; wait {press_gap} steps between presses"
    if not (off.now <= p.at <= off.now + DAY):
        return f"press at minute {p.at}: not between now ({off.now}) and a day ahead"
    if not p.what.strip():
        return "press with nothing to do"
    who = " ".join(p.who.split())
    agenda = next((a for a in off.agendas if _same(world, a.who, who)), None)
    ent = world.resolve(who)
    if ent is not None and ent.id == world.protagonist:
        return f"press {who}: the protagonist is the player's"
    if ent is not None and ent.id in offscreen.in_scene(world):
        return f"press {who}: in the scene with the protagonist; the Writer's"
    if agenda is None and (ent is None or ent.kind != "character" or ent.gone):
        return f"press {who}: no agenda and no such character"
    new = AgendaStep(at=p.at, where=" ".join(p.where.split()), what=" ".join(p.what.split()),
                     unless=" ".join(p.unless.split()))
    if agenda is None:
        off.agendas.append(Agenda(who=ent.id, wants=" ".join(p.wants.split()) or "(unstated)", steps=[new]))
    else:
        agenda.steps = sorted(agenda.steps + [new], key=lambda s: s.at)
    notes.pressed = [at for at in notes.pressed if at > off.now] + [p.at]
    return ""


def _same(world: WorldModel, a: str, b: str) -> bool:
    if a.strip().lower() == b.strip().lower():
        return True
    ea, eb = world.resolve(a), world.resolve(b)
    return ea is not None and eb is not None and ea.id == eb.id

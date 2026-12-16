"""Secrets that want out: the ledger, how it is made, read and pressed.

- **Choose** (once, after the World's plan): the World names the truths
  that would matter to the protagonist and that the player was not told,
  and for each a *teller*, a holder who wants it out, with a reason, a
  cost, what holds them back and a first step towards telling. The first
  steps join the tellers' agendas.
- **Read**: the Reader sees only what the player saw (their inputs and the
  displayed beats) and says how much of each secret the player knows.
- **Press**: code adds a step to a teller's agenda, now, at the
  protagonist's place: they set out to tell. The World still decides what
  happens.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from engine.baseline.context import format_world_now
from engine.baseline.world import WorldModel
from engine.holders.prompts import ask, prompt
from engine.holders.schemas import KNOWN, Reading, Secret, Secrets
from engine.living import world as offscreen
from engine.living.schemas import Agenda, AgendaStep

ATTEMPTS = 2


class Held(BaseModel):
    """A secret in the ledger, with how much the player knows of it, the
    step that showed the most, and the steps at which its teller was sent."""

    secret: Secret
    knows: str = "nothing"
    shown_at: int = 0
    pressed: list[int] = Field(default_factory=list)


class Ledger(BaseModel):
    held: list[Held] = Field(default_factory=list)
    # The last step the Reader has read, and what the player saw since.
    checked: int = 0
    unread: list[str] = Field(default_factory=list)


def truth(world: WorldModel, n: int) -> str:
    truths = world.canon.truths
    return truths[n - 1] if 1 <= n <= len(truths) else ""


async def _ask(llm, role: str, system: str, user: str, schema, trace, what: str):
    failures = []
    for _ in range(ATTEMPTS):
        result, why = await ask(llm, role, system, user, schema)
        if result is not None:
            return result
        failures.append(why)
    trace.event(f"{role}_failed", what=what, why=failures)
    return None


async def choose(world: WorldModel, off: offscreen.Offscreen, ledger: Ledger, llm, trace, *, system: str,
                 most: int) -> None:
    """The World names the secrets and their tellers; first steps join the
    agendas. `system` is the World's system prompt."""
    hero = world.protagonist
    user = prompt("world.secrets", briefing=world.canon.briefing, hero=hero,
                  truths="\n".join(f"{i}. {t}" for i, t in enumerate(world.canon.truths, 1)),
                  agendas=offscreen.format_agendas(off), world_now=format_world_now(world), most=most)
    result = await _ask(llm, "world", system, user, Secrets, trace, "secrets")
    if result is None:
        return
    kept, refused = [], []
    for s in result.secrets:
        teller = world.resolve(s.teller)
        if not truth(world, s.truth):
            refused.append(f"truth {s.truth}: no such truth")
        elif teller is None or teller.kind != "character" or teller.id == hero:
            refused.append(f"truth {s.truth}: teller {s.teller} is not a character other than the protagonist")
        elif any(h.secret.truth == s.truth for h in kept):
            refused.append(f"truth {s.truth}: named twice")
        else:
            s.teller = teller.id
            kept.append(Held(secret=s))
    ledger.held = kept[:most]
    for h in ledger.held:
        first = h.secret.first.model_copy(update={"at": max(1, h.secret.first.at)})
        _join(off, h.secret.teller, h.secret.why, first)
    trace.event("secrets", secrets=[h.secret.model_dump() for h in ledger.held], refused=refused)


def _join(off: offscreen.Offscreen, who: str, wants: str, step: AgendaStep) -> None:
    agenda = next((a for a in off.agendas if a.who.strip().lower() == who), None)
    if agenda is None:
        off.agendas.append(Agenda(who=who, wants=wants, steps=[step]))
    else:
        agenda.steps = sorted(agenda.steps + [step], key=lambda s: s.at)


def format_secrets(world: WorldModel, ledger: Ledger) -> str:
    if not ledger.held:
        return "(none)"
    out = []
    for i, h in enumerate(ledger.held, 1):
        s = h.secret
        out.append(f"- S{i} (truth {s.truth}), held by {', '.join(f'`{x}`' for x in s.holders) or '?'}; teller "
                   f"`{s.teller}`. {s.about} Why they want it out: {s.why} Cost: {s.cost} Holding back: "
                   f"{s.holding_back} The player knows: {h.knows}.")
    return "\n".join(out)


def world_section(world: WorldModel, ledger: Ledger) -> str:
    return prompt("world.holders", checked=ledger.checked, secrets=format_secrets(world, ledger))


async def read(world: WorldModel, ledger: Ledger, llm, trace) -> list[int]:
    """The Reader reads what the player saw since the last reading; returns
    the numbers of the secrets the player now knows more of."""
    if not ledger.held or not ledger.unread:
        return []
    facts = "\n".join(f"{i}. {truth(world, h.secret.truth)} (as of step {ledger.checked}: {h.knows})"
                      for i, h in enumerate(ledger.held, 1))
    user = prompt("reader.user", checked=ledger.checked, facts=facts, beats="\n\n".join(ledger.unread))
    result = await _ask(llm, "reader", prompt("reader.system"), user, Reading, trace, "read")
    if result is None:
        return []
    rose = []
    for r in result.secrets:
        if not 1 <= r.secret <= len(ledger.held):
            continue
        h = ledger.held[r.secret - 1]
        if KNOWN.index(r.knows) > KNOWN.index(h.knows):
            h.knows, h.shown_at = r.knows, r.step
            rose.append(r.secret)
    ledger.checked = world.step - 1
    ledger.unread = []
    trace.event("reading", rose=rose, knows=[h.knows for h in ledger.held])
    return rose


def target(world: WorldModel, off: offscreen.Offscreen, ledger: Ledger, *, most_presses: int) -> Held | None:
    """The secret to press: one the player knows nothing or only a hint of,
    whose teller is still in the story; the least pressed first, then the
    least known, then in the World's order."""
    open_ = []
    for i, h in enumerate(ledger.held):
        teller = world.entities.get(h.secret.teller)
        if h.knows in ("part", "all") or teller is None or teller.gone or len(h.pressed) >= most_presses:
            continue
        open_.append((len(h.pressed), KNOWN.index(h.knows), i, h))
    return min(open_, key=lambda x: x[:3])[3] if open_ else None


def press(world: WorldModel, off: offscreen.Offscreen, h: Held) -> AgendaStep:
    """Send the teller to the protagonist now, to tell: a step on their
    agenda, due at once, which the World decides."""
    s = h.secret
    hero = world.entities.get(world.protagonist)
    name = hero.name if hero is not None else "the protagonist"
    teller = world.entities.get(s.teller)
    who = teller.name if teller is not None else s.teller
    with_hero = teller is not None and teller.id in offscreen.in_scene(world)
    what = (f"{who} {'turns to' if with_hero else 'sets out to find'} {name} meaning to tell them, or begin to "
            f"tell them, what they know: {s.about} Why now: {s.why} It will cost them: {s.cost}")
    step = AgendaStep(at=off.now, where=world.here, what=" ".join(what.split()),
                      unless=" ".join(f"{s.holding_back.rstrip('.')}, if nothing has changed that".split())
                      + " outweighs it")
    _join(off, s.teller, s.why, step)
    h.pressed.append(world.step)
    return step

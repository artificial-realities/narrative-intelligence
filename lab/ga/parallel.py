"""Step Generative Agents' personas at the same time within a step.

Their server moves the personas one after another, and each waits for its
model calls: 25 personas take about two hours of wall time per daytime game
hour. Within one step (10 game seconds) this runs:

1. **think**, all personas at once: perceive, retrieve, plan the day and
   the next action, choose what to react to. Each reads the map (which
   does not change during a step) and writes only itself. Most calls are
   here, including the importance ratings of everything perceived.
2. **react and execute**, one persona at a time in their order: decide to
   talk or wait, write the conversation, find the next tile. Starting a
   conversation rewrites the other persona's schedule, so this stays
   sequential, and each persona sees the others exactly as in their loop.
3. **reflect**, all at once: each persona's reflection reads and writes
   only its own memory, and nothing in phase 2 reads it.

Within a persona, calls that do not depend on one another are made at once
too (`map_calls` in their code, a second pool): rating what it has just
noticed, the thoughts of a reflection, what to call an action and its object.

**Looking ahead.** An action lasts minutes, and the next one is usually
known when it starts: the schedule says what, and the persona will be where
this action takes place. So when a persona starts an action, a copy of it,
placed there at the moment the action ends, already chooses the next one in
the background. Only the model's replies are kept. When the moment comes,
the persona chooses as always, and a call whose prompt is the one foreseen
gets the kept reply at once (`ga_hook._kept`). If something changed in
between, a conversation or a new schedule, the prompt differs and the call
is sent then. So this decides when calls are made, not what is asked; the
price is the replies nobody used (`ahead` in summary.json).

The departure from their loop: in theirs, a persona later in the order
thinks after earlier ones have reacted (a conversation one of them started
is already in its schedule); here everyone thinks first. And a
conversation written in phase 2 sees the other persona's memory without
that step's reflection. Both are shifts of at most one step.

Their random choices (which perceived event to focus on) would interleave
across threads; in phases 1 and 3 each persona draws from its own
generator seeded by run seed, step, persona and phase. So the stream
differs from a sequential run with the same seed, but does not depend on
thread timing. (Model replies are not deterministic either way.)
"""

from __future__ import annotations

import copy
import datetime as dt
import random
import sys
import threading
from concurrent.futures import ThreadPoolExecutor


class ThreadRandom:
    """Stands in for the `random` module in their modules: inside a phase
    worker, the persona's own generator; elsewhere the global one."""

    def __init__(self) -> None:
        self.local = threading.local()

    def __getattr__(self, name: str):
        return getattr(getattr(self.local, "rng", None) or random, name)


RNG = ThreadRandom()  # one for the process: a restarted run installs again


def action_end(scratch) -> dt.datetime | None:
    """When the current action ends, as their act_check_finished has it."""
    if not scratch.act_address:
        return None
    if scratch.chatting_with:
        return scratch.chatting_end_time
    start = scratch.act_start_time
    if start.second:
        start = start.replace(second=0) + dt.timedelta(minutes=1)
    return start + dt.timedelta(minutes=scratch.act_duration)


def ahead_of(persona, tile, when: dt.datetime):
    """A copy of `persona` standing on `tile` at `when`, whose model replies
    are kept (`ahead`). It shares only what choosing an action never writes."""
    other = copy.copy(persona)
    other.scratch = copy.copy(persona.scratch)
    other.scratch.f_daily_schedule = [list(x) for x in persona.scratch.f_daily_schedule]
    other.scratch.curr_time, other.scratch.curr_tile = when, tile
    other.s_mem = copy.deepcopy(persona.s_mem)
    other.ahead, other.foreseen = {}, None
    return other


def install(rs, workers: int, seed, backend, choose_action=None) -> tuple[ThreadPoolExecutor, ...]:
    """Replace `rs.move_personas` (reverie.py) with the phased version.
    `backend` is their code's folder, whose modules' `random` is replaced.
    `choose_action(persona, maze)` (their plan._determine_action) turns on
    looking ahead. Returns the pools, for the caller to shut down."""
    rng = RNG
    for mod in list(sys.modules.values()):  # their modules, under whatever name they were imported
        if (str(getattr(mod, "__file__", None) or "").startswith(str(backend))
                and getattr(mod, "random", None) is random):
            mod.random = rng
    pool = ThreadPoolExecutor(workers, thread_name_prefix="persona")
    # A second pool: a persona thread waiting on calls in its own pool could
    # leave none free for them.
    calls = ThreadPoolExecutor(workers * 4, thread_name_prefix="calls")
    background = ThreadPoolExecutor(workers, thread_name_prefix="ahead")
    looks: dict[str, tuple] = {}  # persona: (when its action ends, the copy, its future)
    for mod in list(sys.modules.values()):
        if str(getattr(mod, "__file__", None) or "").startswith(str(backend)) and hasattr(mod, "map_calls"):
            mod.map_calls = calls.map

    def each(phase: str, fn) -> list:
        names = list(rs.personas)

        def run(name):
            rng.local.rng = random.Random(f"{seed}/{rs.step}/{name}/{phase}")
            try:
                return fn(rs.personas[name])
            finally:
                rng.local.rng = None

        return list(pool.map(run, names))

    def think(p):
        look = looks.get(p.name)
        if look and look[0] <= rs.curr_time:
            del looks[p.name]
            look[2].exception()  # wait for it; if it failed, the calls are made now
            p.foreseen = look[1].ahead
        try:
            return p.think(rs.maze, rs.personas_tile[p.name], rs.curr_time)
        finally:
            p.foreseen = None

    def look_ahead(p, going_to) -> None:
        s = p.scratch
        if s.act_start_time != rs.curr_time:
            return  # not a new action
        looks.pop(p.name, None)
        end = action_end(s)
        if end is None or end <= rs.curr_time or end.date() != rs.curr_time.date():
            return
        other = ahead_of(p, tuple(s.planned_path[-1] if s.planned_path else going_to), end)
        step = rs.step + int((end - rs.curr_time).total_seconds() // rs.sec_per_step)

        def choose():
            rng.local.rng = random.Random(f"{seed}/{step}/{p.name}/think")
            try:
                choose_action(other, rs.maze)
            finally:
                rng.local.rng = None

        looks[p.name] = (end, other, background.submit(choose))

    def move_personas() -> dict:
        focused = dict(zip(rs.personas, each("think", think)))
        out = {}
        for name, persona in rs.personas.items():
            plan = persona.react(rs.maze, rs.personas, focused[name])
            next_tile, pronunciatio, description = persona.execute(rs.maze, rs.personas, plan)
            out[name] = {"movement": next_tile, "pronunciatio": pronunciatio, "description": description,
                         "chat": persona.scratch.chat}
        each("reflect", lambda p: p.reflect())
        if choose_action:
            for name, persona in rs.personas.items():
                look_ahead(persona, out[name]["movement"])
        return out

    rs.move_personas = move_personas
    return pool, background, calls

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

Within phase 1, a persona's embeddings and importance ratings of the events
it has just noticed are made at once too (`perceive.map_calls`, a second
pool): they are independent calls, and rating events was the largest share
of call time.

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


def install(rs, workers: int, seed, backend) -> tuple[ThreadPoolExecutor, ThreadPoolExecutor]:
    """Replace `rs.move_personas` (reverie.py) with the phased version.
    `backend` is their code's folder, whose modules' `random` is replaced.
    Returns the pools, for the caller to shut down."""
    rng = RNG
    for mod in list(sys.modules.values()):  # their modules, under whatever name they were imported
        if (str(getattr(mod, "__file__", None) or "").startswith(str(backend))
                and getattr(mod, "random", None) is random):
            mod.random = rng
    pool = ThreadPoolExecutor(workers, thread_name_prefix="persona")
    # A second pool: a persona thread waiting on calls in its own pool could
    # leave none free for them.
    calls = ThreadPoolExecutor(workers * 3, thread_name_prefix="calls")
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

    def move_personas() -> dict:
        focused = dict(zip(rs.personas, each(
            "think", lambda p: p.think(rs.maze, rs.personas_tile[p.name], rs.curr_time))))
        out = {}
        for name, persona in rs.personas.items():
            plan = persona.react(rs.maze, rs.personas, focused[name])
            next_tile, pronunciatio, description = persona.execute(rs.maze, rs.personas, plan)
            out[name] = {"movement": next_tile, "pronunciatio": pronunciatio, "description": description,
                         "chat": persona.scratch.chat}
        each("reflect", lambda p: p.reflect())
        return out

    rs.move_personas = move_personas
    return pool, calls

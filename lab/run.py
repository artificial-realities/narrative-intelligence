"""Run a reality headless: a live run, a rerun, a replay or a fork.

- **run**: the config's engine, seed and player, with new model calls.
- **rerun**: a recorded run's config again, with the current code and new
  calls: how much does the same setup vary?
- **replay**: a recorded run again with the current code, each model call
  answered from the recording and each input as it was typed: does the
  code still do the same with the same replies, and if not, where does it
  first differ? Costs nothing.
- **fork**: a replay up to a step, then live from it, with the config's
  player: the same past, a different future.

Each writes a new run folder (`record.py`); the run it came from is named
in `run.json`.
"""

from __future__ import annotations

import asyncio
import random
import time
import traceback
from pathlib import Path

import engine as engines
from engine.interface import Context, Halt
from lab import players
from lab.budget import Budget, Ledger
from lab.config import Paid, RunConfig
from lab.durable import read_jsonl
from lab.llm import Client, Recording, Transport
from lab.record import Recorder, code_state, environment, new_run_dir, now, runs_root


def ledger_path(name: str) -> Path:
    if not name.strip() or Path(name).name != name or name in (".", ".."):
        raise SystemExit("ledger must be a name within runs/ledgers")
    return runs_root() / "ledgers" / f"{name}.jsonl"


def run_budget(folder: Path, config: Paid, *, replay: bool = False) -> Budget:
    """Only a free replay is independent of the current objective."""
    ledgers = [Ledger(folder / "budget.jsonl", config.budget_usd, note=folder.name)]
    if not replay:
        if not config.ledger:
            raise SystemExit("paid calls require a shared ledger for the current objective")
        path = ledger_path(config.ledger)
        if not path.is_file():
            raise SystemExit(f"no ledger {config.ledger!r}: check the authorized objective and lab runs root")
        ledgers.append(Ledger(path))
    return Budget(ledgers)


async def run(config: RunConfig, *, kind: str = "run", parent: Path | None = None, live_from: int | None = None,
              human: bool = False, transport: Transport | None = None, quiet: bool = False) -> Path:
    if kind in ("replay", "fork") and parent is None:
        raise ValueError("replay and fork require a recording")
    if kind == "fork":
        if live_from is None or live_from < 1:
            raise ValueError("a fork requires a positive live step")
    elif live_from is not None:
        raise ValueError("only a fork can go live")
    module = engines.load(config.engine)
    needed = set(module.ROLES) | ({"player"} if config.player.kind == "persona" and not human else set())
    given = set(config.roles) | set(config.scripted)
    missing, extra = needed - given, given - needed - {"player"}
    if missing or extra:
        raise SystemExit(f"roles: engine {config.engine} needs {sorted(module.ROLES)}"
                         + (f"; missing {sorted(missing)}" if missing else "")
                         + (f"; not used: {sorted(extra)}" if extra else ""))

    folder = new_run_dir(config.name)
    recorder = Recorder(folder)
    budget = run_budget(folder, config, replay=kind == "replay")
    recorder.manifest({
        "id": folder.name, "kind": kind, "created": now(), "config": config.model_dump(mode="json"),
        "parent": {"run": parent.name, "live_from": live_from} if parent else None,
        "human": human, "code": code_state(folder), "environment": environment(),
    })

    replay = Recording.load(parent) if parent is not None and kind in ("replay", "fork") else None
    recorded_inputs: dict[int, list[str]] = {}
    if replay is not None:
        for e in read_jsonl(parent / "events.jsonl"):
            if e.get("kind") == "input":
                recorded_inputs[e["step"]] = list(e["data"].get("texts", []))
    client = Client(roles=config.roles, prices=config.prices, budget=budget, recorder=recorder,
                    transport=transport, replay=replay, live_from=live_from, scripted=config.scripted)
    player = players.make(config.player, client, human=human)
    eng = module.create(config.seed, config.engine_settings, Context(llm=client, trace=recorder,
                                                                     rng=random.Random(config.rng_seed)))

    recorder.transcript(f"# {config.name}\n\n{config.about.strip()}\n\n`{folder.name}` · engine `{config.engine}` · "
                        f"player `{'human' if human else config.player.kind}`\n\n**Seed:** {config.seed.strip()}\n")
    started, step, stop = time.monotonic(), 0, "done"
    try:
        for step in range(1, config.steps + 1):
            recorder.step = step
            if replay is not None and (live_from is None or step < live_from):
                inputs = recorded_inputs.get(step, [])
                if isinstance(player, players.Persona):
                    player.typed(step, inputs)
            else:
                inputs = await player.inputs(step)
            if inputs:
                recorder.event("input", texts=inputs)
            t0 = time.monotonic()
            text = await eng.step(inputs)
            recorder.event("output", text=text, seconds=round(time.monotonic() - t0, 3))
            recorder.state(step, eng.state())
            recorder.transcript(f"\n## Step {step}\n\n" + "".join(f"> **Player:** {i}\n\n" for i in inputs)
                                + text.strip() + "\n")
            player.observe(step, text)
            if not quiet and not isinstance(player, players.Human):
                print(f"step {step}: {sum(t['usd'] for t in client.totals.values()):.4f} USD", flush=True)
    except Halt as exc:
        stop = f"halted: {exc}"
        recorder.event("halt", why=str(exc), type=type(exc).__name__)
    except (KeyboardInterrupt, asyncio.CancelledError) as exc:
        stop = "interrupted"
        recorder.event("halt", why=stop)
        if isinstance(exc, asyncio.CancelledError):
            raise
    except Exception as exc:
        stop = f"error: {type(exc).__name__}: {exc}"
        recorder.event("error", type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
    finally:
        done = step if stop == "done" else max(step - 1, 0)
        recorder.summary({
            "id": folder.name, "kind": kind, "stop": stop, "steps": done, "of": config.steps,
            "seconds": round(time.monotonic() - started, 1),
            "usd": sum(t["usd"] for t in client.totals.values()), "roles": client.totals,
            "divergence": client.divergence if replay is not None else None,
            "budget": budget.status(),
        })
    if not quiet:
        print(f"{folder}\n{stop} after {done} step(s); "
              f"{sum(t['usd'] for t in client.totals.values()):.4f} USD")
    return folder

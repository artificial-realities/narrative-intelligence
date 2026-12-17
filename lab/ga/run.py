"""Run Generative Agents without its browser.

    python -m lab.ga.run CONFIG [--steps N]

Their server (reverie.py) waits each step for the browser to write
`environment/<step>.json`, the tile each persona stands on, and writes
`movement/<step>.json`, the tile each should move to next. The browser
walked each sprite to that tile within the step (their saved run confirms
environment[n+1] == movement[n] for every persona), so this stand-in
writes environment[n+1] from movement[n] and calls their server for one
step at a time. Nothing else of theirs changes.

`parallel: N` in the config lets up to N personas think at the same time
within a step (lab/ga/parallel.py): much faster for a large town, a small
departure from their order.

A run folder in runs/ holds: config.yaml, storage/<sim> (their own files:
meta, environment/, movement/, personas' memory at each checkpoint),
steps.jsonl (per step: game time, and per persona the tile, the place at
that tile, where they are headed, the action, the emoji and any new chat),
calls.jsonl and embeddings.jsonl (every model call, lab/ga/ga_hook.py), events.jsonl
(rejected replies, fail-safes), stdout.log (their prints) and summary.json.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import json
import os
import random
import shutil
import sys
import time
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
GA = REPO / "engine" / "generative_agents"
BACKEND = GA / "reverie" / "backend_server"
BASES = GA / "environment" / "frontend_server" / "storage"


def load_env() -> None:
    from dotenv import load_dotenv

    from lab.record import main_checkout

    load_dotenv(REPO / ".env")
    main = main_checkout()
    if main is not None and main != REPO:
        load_dotenv(main / ".env")


def place(maze, tile) -> str:
    d = maze.access_tile(tile)
    return ":".join(x for x in (d["sector"], d["arena"], d["game_object"]) if x)


STOP = False


def on_term(signum, frame) -> None:
    """Their bare excepts would swallow an exception, so a stop is a flag
    read between steps: the run saves and writes its summary."""
    global STOP
    STOP = True


def load_history(rs, history: str) -> None:
    """Their `call -- load history <file>` command (reverie.py, open_server),
    line for line: each agent's history whispered to it as thoughts."""
    from global_methods import read_file_to_list
    from persona.cognitive_modules.converse import load_history_via_whisper
    from utils import maze_assets_loc

    curr_file = maze_assets_loc + "/" + history
    rows = read_file_to_list(curr_file, header=True, strip_trail=True)[1]
    clean_whispers = []
    for row in rows:
        agent_name = row[0].strip()
        whispers = row[1].split(";")
        whispers = [whisper.strip() for whisper in whispers]
        for whisper in whispers:
            clean_whispers += [[agent_name, whisper]]
    load_history_via_whisper(rs.personas, clean_whispers)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("config")
    p.add_argument("--steps", type=int, help="override the config's steps")
    args = p.parse_args()

    sys.path[:0] = [str(BACKEND), str(HERE), str(REPO)]
    load_env()
    from lab.budget import Ledger
    from lab.record import runs_root
    from lab.run import ledger_path

    cfg = yaml.safe_load(Path(args.config).read_text())
    steps = args.steps or cfg["steps"]
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    run_id = f"{stamp}-{cfg['name']}"
    run = runs_root() / run_id
    run.mkdir(parents=True)
    (run / "config.yaml").write_text(Path(args.config).read_text())
    storage, temp = run / "storage", run / "temp"
    storage.mkdir()
    temp.mkdir()
    fork = cfg["fork"]
    if "fork_run" in cfg:  # continue a saved run: its storage holds the forked sim
        shutil.copytree(runs_root() / cfg["fork_run"] / "storage" / fork, storage / fork)
    else:
        shutil.copytree(BASES / fork, storage / fork)
    sim_code = cfg.get("sim_code", run_id)

    os.environ["GA_STORAGE"], os.environ["GA_TEMP_STORAGE"] = str(storage), str(temp)
    os.chdir(BACKEND)  # their prompt templates are read relative to here
    random.seed(cfg.get("rng_seed", 0))
    import numpy

    numpy.random.seed(cfg.get("rng_seed", 0))

    import ga_hook

    ledgers = [Ledger(run / "budget.jsonl", cfg["budget_usd"], note=run_id), Ledger(ledger_path(cfg["ledger"]))]
    ga_hook.configure(run, cfg, ledgers)

    try:
        import subprocess
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True,
                                text=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "engine/generative_agents"], cwd=REPO,
                               capture_output=True, text=True).stdout.strip()
    except OSError:
        commit, dirty = "", ""
    import signal

    signal.signal(signal.SIGTERM, on_term)
    status, started = "running", time.monotonic()
    summary = {"run": run_id, "config": args.config, "commit": commit, "dirty": bool(dirty), "fork": fork,
               "steps_asked": steps, "parallel": cfg.get("parallel", 0)}
    pool = None
    out = sys.__stderr__
    log = open(run / "stdout.log", "w", encoding="utf-8")
    steps_log = open(run / "steps.jsonl", "w", encoding="utf-8")
    print(f"run {run_id}", file=out, flush=True)
    last_chat: dict[str, str] = {}
    try:
        with contextlib.redirect_stdout(log):
            from reverie import ReverieServer

            rs = ReverieServer(fork, sim_code)
            if cfg.get("parallel"):
                import parallel

                pool = parallel.install(rs, int(cfg["parallel"]), cfg.get("rng_seed", 0), BACKEND)
            sim = storage / sim_code
            (sim / "movement").mkdir(exist_ok=True)  # the browser made this
            rs.server_sleep = 0

            summary["start_step"], summary["start_time"] = rs.step, rs.curr_time.isoformat()
            every = cfg.get("checkpoint_every", 360)
            for i in range(steps):
                if STOP:
                    status = "stopped"
                    break
                if cfg.get("history") and i == cfg.get("history_after_steps", 0):
                    load_history(rs, cfg["history"])
                s = rs.step
                ga_hook.set_step(s, rs.curr_time.strftime("%Y-%m-%d %H:%M:%S"))
                n_before = ga_hook.STATE["n"]
                rs.start_server(1)
                move = json.loads((sim / "movement" / f"{s}.json").read_text())
                env = {name: {"maze": rs.maze.maze_name, "x": m["movement"][0], "y": m["movement"][1]}
                       for name, m in move["persona"].items()}
                (sim / "environment" / f"{s + 1}.json").write_text(json.dumps(env, indent=2))
                rec = {"step": s, "time": move["meta"]["curr_time"], "calls": ga_hook.STATE["n"] - n_before,
                       "personas": {}}
                for name, m in move["persona"].items():
                    persona = rs.personas[name]
                    chat = json.dumps(m["chat"], ensure_ascii=False) if m["chat"] else ""
                    rec["personas"][name] = {
                        "tile": m["movement"], "at": place(rs.maze, tuple(m["movement"])),
                        "heading": persona.scratch.act_address, "action": m["description"],
                        "emoji": m["pronunciatio"], "chatting_with": persona.scratch.chatting_with,
                        **({"chat": m["chat"]} if chat and chat != last_chat.get(name) else {})}
                    last_chat[name] = chat
                steps_log.write(json.dumps(rec, ensure_ascii=False) + "\n")
                steps_log.flush()
                if (i + 1) % every == 0:
                    rs.save()
                if (i + 1) % 60 == 0:
                    t = ga_hook.totals()
                    print(f"  step {s + 1}  {rs.curr_time:%H:%M}  calls {t['calls']}  ${t['usd']:.3f}  "
                          f"{time.monotonic() - started:.0f}s", file=out, flush=True)
            rs.save()
            if status == "running":
                status = "finished"
    except KeyboardInterrupt:
        status = "interrupted"
    except Exception as exc:
        import traceback

        status = f"crashed: {type(exc).__name__}: {exc}"
        (run / "traceback.txt").write_text(traceback.format_exc())
    finally:
        if pool is not None:
            pool.shutdown(wait=False, cancel_futures=True)
        log.close()
        steps_log.close()
        summary.update(status=status, wall_seconds=round(time.monotonic() - started, 1), **ga_hook.totals())
        try:
            summary.update(end_step=rs.step, end_time=rs.curr_time.isoformat())
        except NameError:
            pass
        events: dict[str, int] = {}
        with open(run / "events.jsonl", encoding="utf-8") as f:
            for line in f:
                kind = json.loads(line)["event"]
                events[kind] = events.get(kind, 0) + 1
        summary["events"] = events
        summary["ledgers"] = [{"ledger": str(lg.path), **lg.status()} for lg in ledgers]
        (run / "summary.json").write_text(json.dumps(summary, indent=2))
        print(json.dumps({k: summary[k] for k in ("run", "status", "calls", "usd", "events", "wall_seconds")}),
              file=out, flush=True)


if __name__ == "__main__":
    main()

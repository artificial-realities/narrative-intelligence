"""Run Generative Agents without its browser.

    python -m lab.ga.run CONFIG [--steps N]
    python -m lab.ga.run --resume RUN [--steps N]   # on to the step RUN's config asked for, from its last save

Their server (reverie.py) waits each step for the browser to write
`environment/<step>.json`, the tile each persona stands on, and writes
`movement/<step>.json`, the tile each should move to next. The browser
walked each sprite to that tile within the step (their saved run confirms
environment[n+1] == movement[n] for every persona), so this stand-in
writes environment[n+1] from movement[n] and calls their server for one
step at a time. Nothing else of theirs changes.

Their code saves every `checkpoint_every` steps (360 = one game hour). If
it raises, the run goes back to its last save and goes on, in the same run
folder: steps.jsonl drops the steps that are simulated again, calls.jsonl
keeps every call made, events.jsonl says `restart`, and the traceback goes
to traceback.txt. After MAX_TRIES crashes without a new save between them it
gives up. Ctrl+C finishes the step, saves and stops. A budget stop or a killed process ends the run at once; `--resume`
continues it in a new run folder.

`parallel: N` in the config lets up to N personas think at the same time
within a step and choose their next action ahead of time (lab/ga/parallel.py):
much faster, a small departure from their order. `people:` keeps only the
people listed, and drops whispers of the history file that name anyone else.
`habits: true` also puts what that file says of people's days ("you frequent
the pub at night") where the planner reads it.
`inner: FILE` gives each person a private sheet of what they want, hide and
think of the others, and keeps appointments, promises and decisions as facts
(cognitive_modules/inner.py).
`notices:` (with `inner`) is a list of things the town knows will be settled at a
set time and place: {text, until, place, who, did}, also when continuing a saved run.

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
import re
import shutil
import signal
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
MAX_TRIES = 3


def on_term(signum, frame) -> None:
    """Their bare excepts would swallow an exception, so a stop is a flag
    read between steps: the run saves and writes its summary."""
    global STOP
    STOP = True
    signal.signal(signum, signal.default_int_handler)  # a second one stops at once, without saving
    print("  stopping: finishing this step, then saving", file=sys.__stderr__, flush=True)


def keep_people(sim: Path, people: list[str]) -> None:
    """Make the simulation in `sim` a town of only these people."""
    meta = json.loads((sim / "reverie" / "meta.json").read_text())
    unknown = set(people) - set(meta["persona_names"])
    if unknown:
        raise SystemExit(f"not in {sim.name}: {', '.join(sorted(unknown))}")
    for name in set(meta["persona_names"]) - set(people):
        shutil.rmtree(sim / "personas" / name)
    meta["persona_names"] = [n for n in meta["persona_names"] if n in people]
    (sim / "reverie" / "meta.json").write_text(json.dumps(meta, indent=2))
    for path in (sim / "environment").glob("*.json"):
        tiles = json.loads(path.read_text())
        path.write_text(json.dumps({n: tiles[n] for n in meta["persona_names"]}, indent=2))


def whispers_for(rows: list[list[str]], people: list[str]) -> list[list[str]]:
    """The [name, whisper] pairs of a history file (its rows) for these
    people, without those that name someone who is not among them. A shared
    surname counts only with the first name, and their file misspells some
    names, so either name of an absent person is enough."""
    surnames = {p.split()[-1] for p in people}
    absent = {w for row in rows if row[0].strip() not in people for w in row[0].split()} - surnames
    names_absent = re.compile(rf"\b({'|'.join(map(re.escape, sorted(absent)))})\b") if absent else None
    return [[row[0].strip(), w.strip()] for row in rows if row[0].strip() in people
            for w in row[1].split(";") if not (names_absent and names_absent.search(w))]


HABIT = re.compile(r"^(?:for planning, |in terms of your (?:daily )?plans?, )?(?:and )?you "
                   r"(sometimes |often )?(frequent|spend|try|like)\b(.*)$", re.I)


def habits_for(whispers: list[list[str]]) -> dict[str, str]:
    """What the history file says people do with their days ("For planning, you
    frequent Hobbs Cafe for studying"), in the third person. Other things they
    like stay out: only a line about planning or a place they frequent counts."""
    out: dict[str, list[str]] = {}
    for name, w in whispers:
        found = HABIT.match(w)
        if found and ("plan" in w.lower().split(",")[0] or found[2].lower() == "frequent"):
            often, verb, rest = found[1] or "", found[2].lower(), found[3].split(" and you ")[0].replace(" your ", " their ")
            out.setdefault(name, []).append(f"{name} {often.lower()}{'tries' if verb == 'try' else verb + 's'}{rest}.")
    return {name: " ".join(said) for name, said in out.items()}


def add_habits(sim: Path, habits: dict[str, str]) -> None:
    """Add to each person's lifestyle, the part of the identity that every
    day's plan reads and no night rewrites. In their code these lines were
    only memories, and the planner of a day does not read memories."""
    for name, said in habits.items():
        path = sim / "personas" / name / "bootstrap_memory" / "scratch.json"
        scratch = json.loads(path.read_text())
        scratch["lifestyle"] = f"{scratch['lifestyle'].rstrip()} {said}"
        path.write_text(json.dumps(scratch, indent=2))


def add_inner(sim: Path, sheets: dict) -> None:
    """Give each person their private sheet (what they want, hide, and how they
    stand with whom), which cognitive_modules/inner.py reads. `sheets` is
    {people: {name: {wants, hides, stands}}, where: {name: ...}}; lines about
    people who are not in this town are left out."""
    names = json.loads((sim / "reverie" / "meta.json").read_text())["persona_names"]
    for name in names:
        sheet = sheets["people"][name]
        path = sim / "personas" / name / "bootstrap_memory" / "scratch.json"
        scratch = json.loads(path.read_text())
        scratch["inner"] = {"wants": sheet["wants"], "hides": sheet.get("hides") or "",
                            "stands": {k: v for k, v in (sheet.get("stands") or {}).items() if k in names},
                            "where": {k: v for k, v in sheets["where"].items() if k in names and k != name},
                            "dates": [], "words": []}
        path.write_text(json.dumps(scratch, indent=2))


def add_notices(sim: Path, notices: list[dict]) -> None:
    """Let every person with a private sheet know what will be settled, and when."""
    for person in sorted((sim / "personas").iterdir()):
        path = person / "bootstrap_memory" / "scratch.json"
        scratch = json.loads(path.read_text())
        scratch["inner"]["notices"] = [{**n, "until": str(n["until"]), "result": None, "known": False} for n in notices]
        path.write_text(json.dumps(scratch, indent=2))


def history_rows(history: str) -> list[list[str]]:
    import csv

    path = GA / "environment" / "frontend_server" / "static_dirs" / "assets" / history
    with path.open(encoding="utf-8") as f:
        return [[r["Name"], r["Whisper"]] for r in csv.DictReader(f)]


def load_history(rs, history: str) -> None:
    """Their `call -- load history <file>` command (reverie.py, open_server):
    each agent's history whispered to it as thoughts. In a town of fewer
    people, whispers about the absent are left out."""
    from persona.cognitive_modules.converse import load_history_via_whisper

    load_history_via_whisper(rs.personas, whispers_for(history_rows(history), list(rs.personas)))


def last_saved(storage: Path) -> Path:
    """The simulation in `storage` whose last save is furthest."""
    sims = [d for d in storage.iterdir() if (d / "reverie" / "meta.json").is_file()]
    return max(sims, key=lambda d: (saved_step(d), d.stat().st_mtime))


def saved_step(sim: Path) -> int:
    return json.loads((sim / "reverie" / "meta.json").read_text())["step"]


def resumed_config(old: Path) -> dict:
    """The config that takes the run in `old` from its last save to the step
    its config asked for."""
    cfg = yaml.safe_load((old / "config.yaml").read_text())
    start = saved_step(old / "storage" / cfg["fork"])
    sim = last_saved(old / "storage")
    left = start + cfg["steps"] - saved_step(sim)
    if left <= 0:
        raise SystemExit(f"{old.name} already reached the step its config asked for; give a new config")
    if saved_step(sim) - start >= cfg.get("history_after_steps", 0):
        cfg.pop("history", None)  # loaded before the save
    cfg.pop("sim_code", None)
    cfg.pop("notices", None)  # in the saved sheets
    return {**cfg, "fork_run": old.name, "fork": sim.name, "steps": left}


def drop_steps_from(path: Path, step: int) -> int:
    """Remove the records of `step` and later from steps.jsonl."""
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    kept = [x for x in lines if json.loads(x)["step"] < step]
    path.write_text("".join(kept), encoding="utf-8")
    return len(lines) - len(kept)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("config", nargs="?")
    p.add_argument("--steps", type=int, help="override the config's steps")
    p.add_argument("--resume", metavar="RUN", help="continue this run from its last save")
    args = p.parse_args()
    if bool(args.config) == bool(args.resume):
        p.error("give a CONFIG or --resume RUN")

    sys.path[:0] = [str(BACKEND), str(HERE), str(REPO)]
    load_env()
    from lab.budget import Ledger
    from lab.record import runs_root
    from lab.run import ledger_path

    cfg = resumed_config(runs_root() / args.resume) if args.resume else yaml.safe_load(Path(args.config).read_text())
    steps = args.steps or cfg["steps"]
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    run_id = f"{stamp}-{cfg['name']}"
    run = runs_root() / run_id
    run.mkdir(parents=True)
    if args.resume:
        (run / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    else:
        (run / "config.yaml").write_text(Path(args.config).read_text())
    storage, temp = run / "storage", run / "temp"
    storage.mkdir()
    temp.mkdir()
    fork = cfg["fork"]
    if "fork_run" in cfg:  # continue a saved run: its storage holds the forked sim
        shutil.copytree(runs_root() / cfg["fork_run"] / "storage" / fork, storage / fork)
    else:
        shutil.copytree(BASES / fork, storage / fork)
        if cfg.get("people"):
            keep_people(storage / fork, cfg["people"])
        if cfg.get("habits"):
            names = json.loads((storage / fork / "reverie" / "meta.json").read_text())["persona_names"]
            add_habits(storage / fork, habits_for(whispers_for(history_rows(cfg["history"]), names)))
        if cfg.get("inner"):
            add_inner(storage / fork, yaml.safe_load((REPO / cfg["inner"]).read_text()))
    if cfg.get("notices"):
        add_notices(storage / fork, cfg["notices"])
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
    signal.signal(signal.SIGTERM, on_term)
    signal.signal(signal.SIGINT, on_term)
    status, started = "running", time.monotonic()
    summary = {"run": run_id, "config": args.config or f"--resume {args.resume}", "commit": commit, "dirty": bool(dirty), "fork": fork,
               "steps_asked": steps, "parallel": cfg.get("parallel", 0)}
    pools = ()
    out = sys.__stderr__
    log = open(run / "stdout.log", "w", encoding="utf-8")
    steps_log = open(run / "steps.jsonl", "a", encoding="utf-8")  # append: a restart cuts it shorter
    print(f"run {run_id}", file=out, flush=True)
    last_chat: dict[str, str] = {}

    def simulate(goal: int) -> None:
        """Step `rs` to `goal`, saving on the way."""
        nonlocal status
        every = cfg.get("checkpoint_every", 360)
        while rs.step < goal:
            if STOP:
                status = "stopped"
                break
            s = rs.step
            if cfg.get("history") and s - first == cfg.get("history_after_steps", 0):
                load_history(rs, cfg["history"])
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
            done = s + 1 - first
            if done % every == 0:
                rs.save()
            if done % 60 == 0:
                t = ga_hook.totals()
                print(f"  step {s + 1}  {rs.curr_time:%H:%M}  calls {t['calls']}  ${t['usd']:.3f}  "
                      f"{time.monotonic() - started:.0f}s", file=out, flush=True)
        rs.save()

    try:
        with contextlib.redirect_stdout(log):
            from reverie import ReverieServer

            first = goal = None
            base, tries, saved_at = fork, 0, None
            while True:
                rs = ReverieServer(base, sim_code)
                if cfg.get("parallel"):
                    import parallel

                    from persona.cognitive_modules.plan import _determine_action

                    pools = parallel.install(rs, int(cfg["parallel"]), cfg.get("rng_seed", 0), BACKEND,
                                             _determine_action if cfg.get("look_ahead", True) else None)
                sim = storage / sim_code
                (sim / "movement").mkdir(exist_ok=True)  # the browser made this
                rs.server_sleep = 0
                if first is None:
                    first, goal = rs.step, rs.step + steps
                    summary["start_step"], summary["start_time"] = rs.step, rs.curr_time.isoformat()
                    (run / "summary.json").write_text(json.dumps({**summary, "status": status}, indent=2))
                try:
                    simulate(goal)
                    break
                except Exception as exc:
                    import traceback

                    with open(run / "traceback.txt", "a", encoding="utf-8") as f:
                        f.write(f"step {rs.step}, {rs.curr_time}\n{traceback.format_exc()}\n")
                    for pool in pools:
                        pool.shutdown(wait=True, cancel_futures=True)
                    at = saved_step(sim)
                    tries = tries + 1 if at == saved_at else 1
                    saved_at = at
                    if tries >= MAX_TRIES:
                        raise
                    summary["restarts"] = summary.get("restarts", 0) + 1
                    steps_log.flush()
                    lost = drop_steps_from(run / "steps.jsonl", at)
                    ga_hook.event("restart", from_step=at, crashed_at=rs.step, steps_lost=lost,
                                  error=f"{type(exc).__name__}: {exc}"[:300])
                    print(f"  crashed at step {rs.step} ({type(exc).__name__}: {exc}); back to the save at step {at}",
                          file=out, flush=True)
                    last_chat.clear()
                    base, sim_code = sim_code, f"{run_id}-r{summary['restarts']}"
            if status == "running":
                status = "finished"
    except KeyboardInterrupt:
        status = "interrupted"
    except Exception as exc:
        status = f"crashed: {type(exc).__name__}: {exc}"
    finally:
        for pool in pools:
            pool.shutdown(wait=status in ("finished", "stopped"), cancel_futures=True)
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

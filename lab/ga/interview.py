"""Interview the agents of a saved Generative Agents simulation, as the paper did.

    python -m lab.ga.interview CONFIG RUN [--question Q ...] [--party] [--mayor] [--know-each-other]
                                          [--reembed] [--only NAME,NAME]

The paper measured information spread and relationships by asking each
agent at the end of the run "Did you know there is a Valentine's Day
party?", "Do you know who is running for mayor?" and "Do you know of
<name>?" (Park et al. 2023, 7.1.1). Their code's interview mode
(`call -- analysis`, converse.open_convo_session) reads questions from the
keyboard and never prints the answer; this runs the same four steps for
each question, each on a fresh copy of the agent, and saves nothing back:
the safety score, retrieval of 50 memories for the question, a summary of
ideas, the next line.

CONFIG gives the models, prices and ledger (a run config). RUN is a run
id, a run folder or one of their saved simulation folders. `--reembed`
re-embeds every memory with the configured embedding model first, for
their saved runs, whose vectors come from text-embedding-ada-002 and do
not compare with a question embedded by another model.

Writes a run folder: answers.jsonl, calls.jsonl, events.jsonl, summary.json.
"""

from __future__ import annotations

import argparse
import contextlib
import copy
import datetime as dt
import json
import os
import random
import sys
import time
from pathlib import Path

import yaml

from lab.ga.run import BACKEND, REPO, load_env

PARTY = "Did you know there is a Valentine's Day party?"
MAYOR = "Do you know who is running for mayor?"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("config")
    p.add_argument("run")
    p.add_argument("--question", action="append", default=[])
    p.add_argument("--party", action="store_true", help=f"ask {PARTY!r}")
    p.add_argument("--mayor", action="store_true", help=f"ask {MAYOR!r}")
    p.add_argument("--know-each-other", action="store_true", help="ask every agent 'Do you know of <name>?'")
    p.add_argument("--reembed", action="store_true")
    p.add_argument("--only", help="comma list of agents to interview")
    a = p.parse_args()

    sys.path[:0] = [str(BACKEND), str(Path(__file__).resolve().parent), str(REPO)]
    load_env()
    from lab.budget import Ledger
    from lab.ga.analyze import sim_of
    from lab.ga.view import resolve
    from lab.record import runs_root
    from lab.run import ledger_path

    cfg = yaml.safe_load(Path(a.config).read_text())
    source = resolve(a.run)
    sim = sim_of(source)
    meta = json.loads((sim / "reverie" / "meta.json").read_text())
    names = meta["persona_names"]
    if a.only:
        names = [n for n in names if n.split()[0] in a.only.split(",") or n in a.only.split(",")]
    questions = list(a.question) + ([PARTY] if a.party else []) + ([MAYOR] if a.mayor else [])

    run_id = f"{dt.datetime.now():%Y%m%d-%H%M%S}-{cfg['name']}"
    run = runs_root() / run_id
    run.mkdir(parents=True)
    (run / "config.yaml").write_text(Path(a.config).read_text())
    os.chdir(BACKEND)
    random.seed(cfg.get("rng_seed", 0))
    import ga_hook

    ledgers = [Ledger(run / "budget.jsonl", cfg["budget_usd"], note=run_id), Ledger(ledger_path(cfg["ledger"]))]
    ga_hook.configure(run, cfg, ledgers)
    game_time = dt.datetime.strptime(meta["curr_time"], "%B %d, %Y, %H:%M:%S")
    ga_hook.set_step(meta["step"], game_time.strftime("%Y-%m-%d %H:%M:%S"))
    out = sys.__stderr__
    answers = open(run / "answers.jsonl", "w", encoding="utf-8")
    log = open(run / "stdout.log", "w", encoding="utf-8")
    started = time.monotonic()
    status = "running"
    try:
        with contextlib.redirect_stdout(log):
            from persona.cognitive_modules.converse import generate_next_line, generate_summarize_ideas
            from persona.cognitive_modules.retrieve import new_retrieve
            from persona.persona import Persona
            from persona.prompt_template.run_gpt_prompt import run_gpt_generate_safety_score

            for name in names:
                base = Persona(name, str(sim / "personas" / name))
                base.scratch.curr_time = game_time
                if a.reembed:
                    keys = list(base.a_mem.embeddings)
                    vecs = ga_hook.embed_many(keys)
                    base.a_mem.embeddings.update(zip(keys, vecs))
                qs = questions + ([f"Do you know of {o}?" for o in meta["persona_names"] if o != name]
                                  if a.know_each_other else [])
                for q in qs:
                    persona = copy.deepcopy(base)
                    n0 = ga_hook.STATE["n"]
                    if int(run_gpt_generate_safety_score(persona, q)[0]) >= 8:
                        reply, idea = "(their code declines: safety score >= 8)", ""
                    else:
                        retrieved = new_retrieve(persona, [q], 50)[q]
                        idea = generate_summarize_ideas(persona, retrieved, q)
                        reply = generate_next_line(persona, "Interviewer", [["Interviewer", q]], idea)
                    rec = {"agent": name, "question": q, "answer": reply, "summarized_idea": idea,
                           "calls": [n0 + 1, ga_hook.STATE["n"]]}
                    answers.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    answers.flush()
                    print(f"{name}: {q}\n  {reply}", file=out, flush=True)
        status = "finished"
    except Exception as exc:
        import traceback

        status = f"crashed: {type(exc).__name__}: {exc}"
        (run / "traceback.txt").write_text(traceback.format_exc())
    finally:
        answers.close()
        log.close()
        summary = {"run": run_id, "source": str(sim), "status": status, "questions": questions,
                   "know_each_other": a.know_each_other, "reembed": a.reembed,
                   "wall_seconds": round(time.monotonic() - started, 1), **ga_hook.totals(),
                   "ledgers": [{"ledger": str(lg.path), **lg.status()} for lg in ledgers]}
        (run / "summary.json").write_text(json.dumps(summary, indent=2))
        print(json.dumps({k: summary[k] for k in ("run", "status", "calls", "usd")}), file=out, flush=True)


if __name__ == "__main__":
    main()

"""The lab's command line: `python -m lab <command>`; `-h` on any command.

    doctor [--online]                 setup; --online checks the key and lists models (free)
    run CONFIG [--human] [--steps N]  a live run (paid)
    rerun RUN --ledger NAME           a recorded run's config again, live (paid)
    replay RUN [--live-from N --ledger NAME]   free replay or paid fork
    list                              recorded runs, newest last
    show RUN [--player-view | --call N | --state STEP | --events]
    check RUN                         deterministic checks (free)
    judge CONFIG RUN_A RUN_B          a model compares two runs, both orders (paid)
    audit CONFIG RUN [--steps N]      continuity: a ledger, contradictions flagged and checked (paid)
    probe CONFIG AUDIT PLANTS         the audit's recall on contradictions planted in its run (paid)
    survival AUDIT...                 steps to the first contradiction, pooled (free)
    registry                          ongoing research across worktrees
    budget NAME [--cap USD | --raise-to USD]  a shared ledger: make it, see what is left, or raise its cap
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from lab import checks, config as cfg
from lab.durable import read_jsonl
from lab.record import REPO, find_run, main_checkout, message_text, player_view, runs_root


def _run_config(run: Path) -> cfg.RunConfig:
    return cfg.RunConfig(**json.loads((run / "run.json").read_text())["config"])


def doctor(online: bool) -> None:
    print(f"python {sys.version.split()[0]}; runs in {runs_root()}")
    key = os.getenv("OPENAI_API_KEY", "").strip()
    print("OPENAI_API_KEY: " + ("set" if key else "not set (put it in .env; see .env.example)"))
    if online and key:
        import openai

        try:
            models = sorted(m.id for m in openai.OpenAI(max_retries=0, timeout=30).models.list())
        except openai.APIError as exc:
            raise SystemExit(f"the key did not work: {type(exc).__name__}") from None
        print(f"the key works; {len(models)} models available:\n  " + "\n  ".join(models))


def show(run: Path, call: int | None, state: int | None, events: bool, story: bool = False) -> None:
    if story:
        print(player_view(run), end="")
    elif call is not None:
        rec = next((c for c in read_jsonl(run / "calls.jsonl") if c.get("n") == call), None)
        if rec is None:
            raise SystemExit(f"no call {call}")
        for m in rec.pop("messages"):
            print(f"──── {m['role']} ────\n{message_text(run, m)}\n")
        reply = rec.pop("reply", {}) or {}
        print(f"──── reply ────\n{reply.pop('text', '')}\n")
        print(json.dumps({**rec, "reply": reply}, indent=2, ensure_ascii=False))
    elif state is not None:
        rec = next((s for s in read_jsonl(run / "states.jsonl") if s.get("step") == state), None)
        if rec is None:
            raise SystemExit(f"no state for step {state}")
        print(json.dumps(rec["state"], indent=2, ensure_ascii=False))
    elif events:
        for e in read_jsonl(run / "events.jsonl"):
            print(f"[{e['step']}] {e['kind']}: {json.dumps(e['data'], ensure_ascii=False)[:400]}")
    else:
        print((run / "transcript.md").read_text(encoding="utf-8"))
        if (run / "summary.json").exists():
            print(f"\n{(run / 'summary.json').read_text()}")


def list_runs() -> None:
    root = runs_root()
    for d in sorted(p for p in root.glob("*") if (p / "run.json").exists()) if root.exists() else []:
        manifest = json.loads((d / "run.json").read_text())
        summary = json.loads((d / "summary.json").read_text()) if (d / "summary.json").exists() else {}
        commit = ((manifest.get("code") or {}).get("commit") or "")[:8]
        dirty = "+" if (manifest.get("code") or {}).get("dirty") else ""
        usd = summary.get("usd")
        print(f"{d.name}  {manifest.get('kind', 'run'):6} {commit}{dirty:1} "
              f"{summary.get('steps', '?'):>3} steps  {f'${usd:.3f}' if usd is not None else '   ?':>7}  "
              f"{(summary.get('stop') or 'no summary')[:60]}")


def budget(name: str, cap: float | None, raise_to: float | None = None) -> None:
    from lab.budget import Ledger
    from lab.run import ledger_path

    path = ledger_path(name)
    if not path.exists() and cap is None:
        raise SystemExit(f"no ledger {name!r}; make one with --cap USD")
    if path.exists() and cap is not None:
        raise SystemExit(f"ledger {name!r} exists, with its own cap; if the owner approved more, use --raise-to USD")
    if raise_to is not None:
        try:
            Ledger(path).raise_cap(raise_to)
        except ValueError as exc:
            raise SystemExit(str(exc)) from None
    print(json.dumps({"ledger": str(path), **Ledger(path, cap, note=name).status()}, indent=2))


def main() -> None:
    # This checkout's .env first; a worktree without one uses the main
    # checkout's (load_dotenv never overrides what is already set).
    load_dotenv(REPO / ".env")
    main_repo = main_checkout()
    if main_repo is not None and main_repo != REPO:
        load_dotenv(main_repo / ".env")
    p = argparse.ArgumentParser(prog="python -m lab", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("doctor", help="check the setup")
    s.add_argument("--online", action="store_true", help="check the key works and list the models it can use")
    s = sub.add_parser("run", help="a live run")
    s.add_argument("config")
    s.add_argument("--human", action="store_true", help="play it yourself at the terminal")
    s.add_argument("--steps", type=int, help="override the config's steps")
    s = sub.add_parser("rerun", help="a recorded run's config again, with new calls")
    s.add_argument("run")
    s.add_argument("--ledger", required=True, help="shared ledger for the current objective")
    s = sub.add_parser("replay", help="replay a run with the current code; with --live-from, a fork")
    s.add_argument("run")
    s.add_argument("--ledger", help="shared ledger for a paid fork")
    s.add_argument("--live-from", type=int, help="call live from this step on (a fork)")
    s.add_argument("--steps", type=int, help="how many steps in all (a fork can go past the recording)")
    s.add_argument("--human", action="store_true", help="play the fork yourself")
    sub.add_parser("list", help="recorded runs")
    s = sub.add_parser("show", help="a run's transcript, or one call, state or its events")
    s.add_argument("run")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--player-view", action="store_true", help="only the player's inputs and what each step showed")
    g.add_argument("--call", type=int, help="a call by its number: the whole prompt and reply")
    g.add_argument("--state", type=int, help="the engine's state after a step")
    g.add_argument("--events", action="store_true")
    s = sub.add_parser("check", help="deterministic checks of a run")
    s.add_argument("run")
    s = sub.add_parser("judge", help="a model compares two runs")
    s.add_argument("config")
    s.add_argument("run_a")
    s.add_argument("run_b")
    s = sub.add_parser("audit", help="a continuity audit of a run")
    s.add_argument("config")
    s.add_argument("run")
    s.add_argument("--steps", type=int, help="audit only the first N steps")
    s = sub.add_parser("probe", help="an audit's recall on planted contradictions")
    s.add_argument("config")
    s.add_argument("audit", help="an unplanted audit of the run the plants go into")
    s.add_argument("plants", help="a plant file (see lab/audit.example.yaml)")
    s = sub.add_parser("survival", help="steps to the first confirmed contradiction, over audits")
    s.add_argument("audits", nargs="+")
    s.add_argument("--kind", choices=["fact", "state", "time", "commitment", "knowledge"])
    s.add_argument("--severity", choices=["subtle", "noticeable", "glaring"], default="subtle",
                   help="count only contradictions at least this severe")
    s = sub.add_parser("budget", help="a shared ledger")
    s.add_argument("name")
    s.add_argument("--cap", type=float, help="make it with this cap, in USD")
    s.add_argument("--raise-to", type=float, help="raise its cap to this, in USD: only when the owner approved it")
    s = sub.add_parser("registry", help="list ongoing research across worktrees")
    action = s.add_mutually_exclusive_group()
    action.add_argument("--start", nargs=2, metavar=("QUESTION", "WHY"), type=str.strip)
    action.add_argument("--renew", metavar="ID", help="refresh an entry before it goes stale after 24h")
    action.add_argument("--finish", metavar="ID", help="withdraw an entry when work stops")
    a = p.parse_args()

    if a.command == "registry":
        from lab.registry import registry

        if a.start and not all(a.start):
            p.error("both question and rationale are required")
        print(json.dumps(registry(start=a.start, renew=a.renew, finish=a.finish), indent=2))
    elif a.command == "doctor":
        doctor(a.online)
    elif a.command == "run":
        from lab.run import run

        c = cfg.load(a.config, cfg.RunConfig)
        if a.steps:
            c.steps = a.steps
        asyncio.run(run(c, human=a.human))
    elif a.command == "rerun":
        from lab.run import run

        src = find_run(a.run)
        c = _run_config(src)
        c.ledger = a.ledger
        asyncio.run(run(c, kind="rerun", parent=src))
    elif a.command == "replay":
        from lab.run import run

        if a.live_from is not None and (a.live_from < 1 or not a.ledger):
            p.error("a paid fork needs a positive --live-from and --ledger NAME")
        if a.live_from is None and a.ledger is not None:
            p.error("free replay takes no ledger")
        src = find_run(a.run)
        c = _run_config(src)
        c.ledger = a.ledger or ""
        if a.steps:
            c.steps = a.steps
        asyncio.run(run(c, kind="fork" if a.live_from else "replay", parent=src, live_from=a.live_from,
                        human=a.human))
    elif a.command == "list":
        list_runs()
    elif a.command == "show":
        show(find_run(a.run), a.call, a.state, a.events, a.player_view)
    elif a.command == "check":
        run_dir = find_run(a.run)
        print(json.dumps(checks.check(run_dir), indent=2, ensure_ascii=False))
    elif a.command == "judge":
        from lab.judge import judge

        asyncio.run(judge(cfg.load(a.config, cfg.JudgeConfig), find_run(a.run_a), find_run(a.run_b)))
    elif a.command == "audit":
        from lab.audit import audit

        asyncio.run(audit(cfg.load(a.config, cfg.AuditConfig), find_run(a.run), steps=a.steps))
    elif a.command == "probe":
        from lab.audit import load_plants, probe

        asyncio.run(probe(cfg.load(a.config, cfg.AuditConfig), find_run(a.audit), load_plants(a.plants),
                          plant_file=a.plants))
    elif a.command == "survival":
        from lab.audit import survival_report

        print(survival_report([find_run(x) for x in a.audits], kind=a.kind, severity=a.severity))
    elif a.command == "budget":
        budget(a.name, a.cap, a.raise_to)


if __name__ == "__main__":
    main()

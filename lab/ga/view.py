"""Look at a Generative Agents run, step by step, in plain text.

    python -m lab.ga.view RUN STEP              the town at STEP, then the model calls made in it
    python -m lab.ga.view RUN STEP --full       the same with whole prompts and replies
    python -m lab.ga.view RUN --timeline [--every 60] [--persona NAME]
                                                who is where doing what, every N steps
    python -m lab.ga.view RUN --chats           every conversation, with time and place

RUN is a run id in runs/, a run folder, or one of their saved simulation
folders (movement/*.json; no calls). The map draws the town at one
character per 2x2 tiles: walls '#', each area a lowercase letter (the
legend names them), people as digits.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
BACKEND = REPO / "engine" / "generative_agents" / "reverie" / "backend_server"


def resolve(run: str) -> Path:
    p = Path(run)
    if p.is_dir():
        return p
    from lab.record import runs_root

    q = runs_root() / run
    if q.is_dir():
        return q
    raise SystemExit(f"no run {run!r}")


class Run:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.steps_file = path / "steps.jsonl"
        if self.steps_file.is_file():
            self.sim = None
        else:
            sims = [d for d in [path, *(path / "storage").glob("*")] if (d / "movement").is_dir()]
            if not sims:
                raise SystemExit(f"{path} has neither steps.jsonl nor movement/")
            self.sim = sims[-1]
        self._steps: dict[int, dict] | None = None

    def steps(self) -> dict[int, dict]:
        if self._steps is None:
            self._steps = {}
            if self.sim is None:
                for line in self.steps_file.open(encoding="utf-8"):
                    r = json.loads(line)
                    self._steps[r["step"]] = r
            else:
                for f in sorted((self.sim / "movement").glob("*.json"), key=lambda f: int(f.stem)):
                    m = json.loads(f.read_text())
                    self._steps[int(f.stem)] = {
                        "step": int(f.stem), "time": m["meta"]["curr_time"],
                        "personas": {n: {"tile": v["movement"], "action": v["description"],
                                         "emoji": v["pronunciatio"], "chat": v["chat"]}
                                     for n, v in m["persona"].items()}}
        return self._steps

    def calls(self, step: int) -> list[dict]:
        f = self.path / "calls.jsonl"
        if not f.is_file():
            return []
        out = []
        for line in f.open(encoding="utf-8"):
            if f'"step": {step},' in line:
                c = json.loads(line)
                if c["step"] == step:
                    out.append(c)
        return out


def maze():
    os.environ.setdefault("GA_STORAGE", "/nonexistent")
    sys.path.insert(0, str(BACKEND))
    cwd = os.getcwd()
    os.chdir(BACKEND)
    try:
        import contextlib
        import io

        with contextlib.redirect_stdout(io.StringIO()):
            from maze import Maze

            return Maze("the_ville")
    finally:
        os.chdir(cwd)


def draw(m, people: dict[str, list[int]]) -> list[str]:
    sectors = sorted({t["sector"] for row in m.tiles for t in row if t["sector"]})
    letter = {s: "abcdefghijklmnopqrstuvwxyz"[i] for i, s in enumerate(sectors)}
    digit = {name: "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i] for i, name in enumerate(people)}
    at = {}
    for name, (x, y) in people.items():
        at.setdefault((x // 2, y // 2), []).append(digit[name])
    lines = []
    for y in range(0, m.maze_height, 2):
        row = []
        for x in range(0, m.maze_width, 2):
            if (x // 2, y // 2) in at:
                row.append(at[(x // 2, y // 2)][0] if len(at[(x // 2, y // 2)]) == 1 else "*")
                continue
            cell = [m.tiles[yy][xx] for yy in (y, y + 1) for xx in (x, x + 1)
                    if yy < m.maze_height and xx < m.maze_width]
            sec = next((t["sector"] for t in cell if t["sector"]), "")
            if sec:
                row.append(letter[sec])
            elif any(t["collision"] for t in cell):
                row.append("#")
            else:
                row.append(" ")
        lines.append("".join(row).rstrip())
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    legend = ["  ".join(f"{letter[s]} {s}" for s in sectors[i:i + 4]) for i in range(0, len(sectors), 4)]
    return lines + [""] + legend + [""] + [f"{digit[n]} {n}" for n in people]


def place(m, tile) -> str:
    d = m.access_tile(tuple(tile))
    return ":".join(x for x in (d["sector"], d["arena"], d["game_object"]) if x)


def show_step(run: Run, step: int, full: bool) -> None:
    steps = run.steps()
    if step not in steps:
        raise SystemExit(f"no step {step} (steps {min(steps)}..{max(steps)})")
    r = steps[step]
    m = maze()
    print(f"step {step}   {r['time']}\n")
    print("\n".join(draw(m, {n: p["tile"] for n, p in r["personas"].items()})))
    print()
    for name, p in r["personas"].items():
        print(f"{name} at {tuple(p['tile'])} {p.get('at') or place(m, p['tile'])}")
        print(f"    {p.get('emoji', '')} {p['action']}")
        chat = p.get("chat")
        if chat:
            for who, line in chat:
                print(f"    > {who}: {line}")
    calls = run.calls(step)
    if calls:
        print(f"\n{len(calls)} model calls in this step")
    for c in calls:
        if c["kind"] == "embed":
            text = c["request"]["input"][0]
            print(f"\n[{c['n']}] embed  {c['persona']}  {c['caller']}: {text[:200]!r}")
            continue
        prompt = c["request"]["messages"][-1]["content"]
        reply = c["reply"].get("text", "")
        print(f"\n[{c['n']}] {c['kind']}  {c['persona']}  {c['caller']}  "
              f"({c['usage'].get('input', 0)} in, {c['usage'].get('output', 0)} out)")
        if full:
            print("--- prompt\n" + prompt + "\n--- reply\n" + reply)
        else:
            tail = prompt[-300:].replace("\n", "\n    ")
            print(f"    ...{tail}\n  => {reply[:400]!r}")
        if c.get("error"):
            print(f"  !! {c['error']}")


def timeline(run: Run, every: int, persona: str | None) -> None:
    """A line whenever someone's action changes, and for everyone every N steps."""
    steps = run.steps()
    m = maze()
    last: dict[str, str] = {}
    for s in sorted(steps):
        r = steps[s]
        for name, p in r["personas"].items():
            if persona and persona.lower() not in name.lower():
                continue
            if p["action"] == last.get(name) and s % every:
                continue
            last[name] = p["action"]
            here = (p.get("at") or place(m, p["tile"])).split(":")[0]
            print(f"{r['time'][-8:]}  {s:>5}  {name.split()[0]:<9} {here:<32} {p['action'].split(' @ ')[0]}")


def chats(run: Run) -> None:
    steps = run.steps()
    m = maze()
    seen = set()
    for s in sorted(steps):
        r = steps[s]
        for name, p in r["personas"].items():
            chat = p.get("chat")
            if not chat:
                continue
            key = json.dumps(chat, ensure_ascii=False)
            if key in seen:
                continue
            seen.add(key)
            print(f"\n{r['time']}  step {s}  {p.get('at') or place(m, p['tile'])}")
            for who, line in chat:
                print(f"  {who}: {line}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("run")
    p.add_argument("step", nargs="?", type=int)
    p.add_argument("--full", action="store_true")
    p.add_argument("--timeline", action="store_true")
    p.add_argument("--every", type=int, default=360)
    p.add_argument("--persona")
    p.add_argument("--chats", action="store_true")
    a = p.parse_args()
    sys.path.insert(0, str(REPO))
    run = Run(resolve(a.run))
    if a.chats:
        chats(run)
    elif a.timeline:
        timeline(run, a.every, a.persona)
    elif a.step is not None:
        show_step(run, a.step, a.full)
    else:
        p.error("give a STEP, --timeline or --chats")


if __name__ == "__main__":
    main()

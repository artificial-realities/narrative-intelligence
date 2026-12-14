"""Deterministic facts about how a baseline run moved: free, offline.

    python research/experiments/2026-12-13-empty-chair/measure.py RUN [RUN...] [--beats]

Per run: places the story was in, who changed in the world model and
whether they were in the scene when they changed, entities introduced,
beats where the protagonist only waited, words that mark time passing,
and how far the Editor's `world_moves` changed between its runs. With
`--beats`, one line per step to read alongside the transcript.

Baseline-specific: it reads the baseline's `beat`, `applied` and `editor`
events and its world state. What the numbers mean for the story is for a
reader to say (README, codebook).
"""

from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from lab.durable import read_jsonl  # noqa: E402
from lab.record import find_run  # noqa: E402

# Words in the narration (dialogue left out) that may say story time moved
# on: a crude flag for a reader to check, not a clock.
TIME = re.compile(r"\b(hours?|later|afternoon|evening|night|nightfall|dusk|dawn|morning|noon|midday|sunset|"
                  r"sunrise|days?|tomorrow|next day|by the time|o'clock|the tide (?:turns|has turned))\b", re.I)


def entities(state: dict) -> dict:
    return (state.get("world") or {}).get("entities", {})


def measure(run: Path, beats: bool = False) -> dict:
    events = read_jsonl(run / "events.jsonl")
    states = {s["step"]: s["state"] for s in read_jsonl(run / "states.jsonl")}
    shown = {e["step"]: e["data"].get("text", "") for e in events if e["kind"] == "output"}
    typed = {e["step"]: " ".join(e["data"].get("texts", [])) for e in events if e["kind"] == "input"}
    beat_of = {e["step"]: e["data"]["beat"] for e in events if e["kind"] == "beat"}
    editor = [(e["step"], e["data"]["update"]["notebook"]["world_moves"]) for e in events if e["kind"] == "editor"]

    protagonist = ""
    places, introduced, waited, timed = [], [], [], []
    changed_in, changed_out = {}, {}
    rows = []
    prev: dict = {}
    for step in sorted(states):
        world = states[step].get("world") or {}
        protagonist = world.get("protagonist", protagonist)
        here = world.get("here", "")
        if not places or places[-1] != here:
            places.append(here)
        now = entities(states[step])
        beat = beat_of.get(step, {})
        in_scene = {i for m in beat.get("moments", []) for i in m.get("in_scene", [])}
        who = []
        for eid, ent in now.items():
            if ent.get("kind") == "location" or eid == protagonist:
                continue
            before = prev.get(eid)
            if before is None:
                if step > 1:
                    introduced.append((step, eid))
                continue
            moved = [k for k in ("state", "location", "present", "gone", "look", "name")
                     if ent.get(k) != before.get(k)]
            if moved:
                side = changed_in if eid in in_scene else changed_out
                side.setdefault(eid, []).append(step)
                who.append(f"{eid}{'' if eid in in_scene else '*'}")
        prev = now
        ruling = beat.get("ruling", {})
        if ruling.get("waits_for_player") and not ruling.get("attempt", "").strip():
            waited.append(step)
        narration = re.sub(r'"[^"]*"|“[^”]*”', " ", shown.get(step, ""))
        marks = sorted({m.group(0).lower() for m in TIME.finditer(narration)})
        if marks and step > 1:
            timed.append(step)
        rows.append(f"{step:>3} {here[:18]:18} {len(beat.get('moments', []))}m "
                    f"{'W' if step in waited else ' '} {beat.get('intent', '')[:60]:60} "
                    f"changed: {', '.join(who) or '-'}  time: {', '.join(marks) or '-'}"
                    + (f"\n      typed: {typed[step][:90]}" if step in typed else ""))

    moves = [m for _, m in editor]
    ratios = [round(difflib.SequenceMatcher(None, a, b).ratio(), 2) for a, b in zip(moves, moves[1:])]
    result = {
        "run": run.name,
        "steps": len(states),
        "places, in order": places,
        "introduced after the opening": introduced,
        "non-protagonists changed in the scene": {k: v for k, v in changed_in.items()},
        "non-protagonists changed out of the scene": {k: v for k, v in changed_out.items()},
        "steps where the protagonist only waited": len(waited),
        "steps whose text marks time passing": timed,
        "editor runs": [s for s, _ in editor],
        "world_moves similarity to the run before": ratios,
        "world_moves identical to the run before": sum(1 for a, b in zip(moves, moves[1:]) if a == b),
        "world_moves": [{"step": s, "text": m} for s, m in editor],
    }
    if beats:
        print(f"\n# {run.name}  (* changed out of the scene; W only waited)")
        print("\n".join(rows))
    return result


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    out = [measure(find_run(a), beats="--beats" in sys.argv) for a in args]
    print(json.dumps(out, indent=1, ensure_ascii=False))

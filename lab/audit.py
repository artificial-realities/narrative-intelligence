"""A continuity audit: a reader goes through a recorded run step by step,
keeps a ledger of what the story has established, and flags what
contradicts it; a second reader checks each flag against the story itself.

Why this shape. Asked whether a whole story holds together, models find
planted plot holes near chance (FlawedFictions); the benchmarks that do
measure long-run contradictions (Stick to the Script, WSE-bench) check each
step against an explicit ledger. Here the ledger is the auditor's own,
built only from what the player was shown, so the audit works for any
engine version and counts contradictions a player could notice, not
disagreements with an engine's hidden state.

Per step:

1. The auditor (role `auditor`) reads the ledger, its last clock, the last
   `context_steps` steps and the new one. It returns when the step happens
   (`clock`), conflicts (each quoting the step and citing what it
   contradicts), entries the step changes or settles, and new entries.
2. The verifier (role `verifier`) reads the story up to that step and rules
   on each conflict: `contradiction`, `explained` (the story accounts for
   it) or `misread` (the flag got the story wrong), with a severity.
3. The code applies the ledger's changes; the ledger after each step goes
   to `states.jsonl`.

**Survival**: the step of the first confirmed contradiction, overall and by
kind, or none by the last step audited (censored). `survival()` pools
audits into a Kaplan-Meier curve (`python -m lab survival`).

**Planting**, for recall: a plant file replaces a phrase in a step's text
before the audit reads it, so the audit can be tried on contradictions
known to be there. A plant is `found` when a confirmed contradiction at its
step quotes the planted words. Audit the same run unplanted to see what the
plants added.

An instrument with biases, like the judge: the ledger can misread, the
verifier can excuse what a reader would not, or condemn what a reader
would let pass. Read the report (`transcript.md`) and label a sample
before believing a number.
"""

from __future__ import annotations

import asyncio
import json
import re
import traceback
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

from engine.interface import Halt
from lab.budget import Budget, Ledger
from lab.config import AuditConfig
from lab.durable import read_jsonl
from lab.llm import Client, Transport
from lab.record import Recorder, code_state, environment, new_run_dir, now
from lab.run import ledger_path

PROMPTS = Path(__file__).resolve().parent / "prompts"
KINDS = ("fact", "state", "time", "commitment", "knowledge")
Kind = Literal["fact", "state", "time", "commitment", "knowledge"]
SEVERITY = {"subtle": 1, "noticeable": 2, "glaring": 3}


# ── What the two readers return ──────────────────────────────────────

class NewEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Kind
    text: str


class Change(BaseModel):
    model_config = ConfigDict(extra="forbid")
    entry: int
    becomes: Literal["changed", "kept", "abandoned"]
    how: str


class Conflict(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Kind
    entries: list[int]
    steps: list[int]
    quote: str
    why: str


class Reading(BaseModel):
    model_config = ConfigDict(extra="forbid")
    clock: str
    conflicts: list[Conflict]
    changes: list[Change]
    entries: list[NewEntry]


class Verdict(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reasoning: str
    verdict: Literal["contradiction", "explained", "misread"]
    severity: Literal["glaring", "noticeable", "subtle", "none"]


# ── The run as the player saw it ─────────────────────────────────────

class Plant(BaseModel):
    model_config = ConfigDict(extra="forbid")
    step: int = Field(gt=0)
    find: str = Field(min_length=1)
    replace: str = Field(min_length=1)
    # What the planted words contradict, for the reader of the results.
    contradicts: str = ""


def load_plants(path: Path | str) -> list[Plant]:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    return [Plant(**p) for p in data.get("plants", [])]


def steps_of(run: Path, plants: list[Plant] = ()) -> list[dict]:
    """Each step of a run as the player saw it: what they typed before it and
    what it showed, with the plants put in."""
    typed: dict[int, list[str]] = {}
    shown: dict[int, str] = {}
    for e in read_jsonl(run / "events.jsonl"):
        if e.get("kind") == "input":
            typed[e["step"]] = list(e["data"].get("texts", []))
        elif e.get("kind") == "output":
            shown[e["step"]] = e["data"].get("text", "")
    for p in plants:
        text = shown.get(p.step, "")
        if text.count(p.find) != 1:
            raise SystemExit(f"plant at step {p.step}: {p.find!r} occurs {text.count(p.find)} times in it, "
                             "not once")
        shown[p.step] = text.replace(p.find, p.replace)
    return [{"step": s, "typed": typed.get(s, []), "text": shown[s]} for s in sorted(shown)]


def render(step: dict) -> str:
    typed = "".join(f"[Player typed: {t}]\n" for t in step["typed"])
    return f"### Step {step['step']}\n{typed}{step['text'].strip()}\n"


# ── The ledger ───────────────────────────────────────────────────────

def ledger_text(ledger: list[dict], step: int, recent: int = 10) -> str:
    """The ledger as the auditor reads it. A `state` entry that stopped holding
    more than `recent` steps ago is left out of the prompt (it stays in the
    record): where things were long ago rarely decides a contradiction, and
    the ledger would otherwise grow with every move."""
    lines = []
    for e in ledger:
        if e["kind"] == "state" and e["closed"] and step - e["closed"]["step"] > recent:
            continue
        closed = f" — {e['closed']['becomes']} at step {e['closed']['step']}: {e['closed']['how']}" \
            if e["closed"] else ""
        lines.append(f"[{e['id']}] (step {e['step']}, {e['kind']}) {e['text']}{closed}")
    return "\n".join(lines) or "(empty)"


def apply(ledger: list[dict], reading: dict, step: int) -> list[str]:
    """Apply a reading's changes and new entries; return what could not be
    applied (an unknown or already closed entry), for the record."""
    by_id = {e["id"]: e for e in ledger}
    problems = []
    for c in reading.get("changes", []):
        e = by_id.get(c["entry"])
        if e is None or e["closed"]:
            problems.append(f"change to {'closed' if e else 'unknown'} entry {c['entry']}")
            continue
        e["closed"] = {"step": step, "becomes": c["becomes"], "how": c["how"]}
    n = max(by_id, default=0)
    for new in reading.get("entries", []):
        n += 1
        ledger.append({"id": n, "step": step, "kind": new["kind"], "text": new["text"], "closed": None})
    return problems


# ── Recall on plants ─────────────────────────────────────────────────

def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9']+", text.lower()) if len(w) > 2 or w.isdigit()}


def plant_found(plant: Plant, conflicts: list[dict]) -> str:
    """`found`: a confirmed contradiction at the plant's step quotes the
    planted words; `flagged`: one was flagged there but not confirmed or did
    not quote them; `missed`."""
    planted = _words(plant.replace) - _words(plant.find) or _words(plant.replace)
    here = [c for c in conflicts if c["step"] == plant.step]
    quoting = [c for c in here if len(planted & _words(c["quote"])) >= min(2, len(planted))]
    if any(c["verdict"] == "contradiction" for c in quoting):
        return "found"
    return "flagged" if here else "missed"


# ── Survival ─────────────────────────────────────────────────────────

def first_contradiction(conflicts: list[dict], *, kind: str | None = None, severity: str = "subtle") -> int | None:
    steps = [c["step"] for c in conflicts if c["verdict"] == "contradiction"
             and (kind is None or c["kind"] == kind) and SEVERITY.get(c["severity"], 0) >= SEVERITY[severity]]
    return min(steps, default=None)


def survival(lives: list[tuple[int | None, int]]) -> list[dict]:
    """Kaplan-Meier over audits: each a (step of the first contradiction or
    None, steps audited). Returns, at each step where one occurred, how many
    were still clean before it, how many broke there and the estimated share
    still clean after it."""
    times = sorted({t for t, _ in lives if t is not None})
    rows, alive = [], 1.0
    for t in times:
        at_risk = sum(1 for first, n in lives if (first >= t if first is not None else n >= t))
        broke = sum(1 for first, _ in lives if first == t)
        alive *= 1 - broke / at_risk if at_risk else 1
        rows.append({"step": t, "at risk": at_risk, "broke": broke, "clean": round(alive, 4)})
    return rows


# ── The audit ────────────────────────────────────────────────────────

def _story(steps: list[dict], upto: int, cited: set[int], limit: int) -> str:
    """The story up to step `upto`, whole if it fits in `limit` characters;
    otherwise the cited steps and as many of the latest as fit, the rest cut."""
    shown = [s for s in steps if s["step"] <= upto]
    whole = "\n".join(render(s) for s in shown)
    if len(whole) <= limit:
        return whole
    keep, size = set(), 0
    for s in sorted(shown, key=lambda s: (s["step"] not in cited and s["step"] != upto, -s["step"])):
        size += len(render(s))
        if size > limit and s["step"] not in cited and s["step"] != upto:
            break
        keep.add(s["step"])
    out, cut = [], 0
    for s in shown:
        if s["step"] in keep:
            if cut:
                out.append(f"[… {cut} step(s) cut …]\n")
                cut = 0
            out.append(render(s))
        else:
            cut += 1
    return "\n".join(out)


def _history(e: dict) -> str:
    closed = f"; {e['closed']['becomes']} at step {e['closed']['step']}: {e['closed']['how']}" if e["closed"] else ""
    return f"[{e['id']}] ({e['kind']}, recorded at step {e['step']}{closed}) {e['text']}"


async def audit(config: AuditConfig, run: Path, *, plants: list[Plant] = (), plant_file: str = "",
                steps: int | None = None, transport: Transport | None = None, quiet: bool = False) -> Path:
    story = steps_of(run, plants)
    if steps:
        story = [s for s in story if s["step"] <= steps]
    folder = new_run_dir(f"audit-{config.name}")
    recorder = Recorder(folder)
    ledgers = [Ledger(folder / "budget.jsonl", config.budget_usd, note=folder.name)]
    if config.ledger:
        ledgers.append(Ledger(ledger_path(config.ledger)))
    recorder.manifest({"id": folder.name, "kind": "audit", "created": now(), "config": config.model_dump(mode="json"),
                       "runs": [run.name], "plants": [p.model_dump() for p in plants], "plant_file": plant_file,
                       "code": code_state(folder), "environment": environment()})
    client = Client(roles=config.roles, prices=config.prices, budget=Budget(ledgers), recorder=recorder,
                    transport=transport)
    auditor = (PROMPTS / "auditor.md").read_text(encoding="utf-8").strip()
    verifier = (PROMPTS / "verifier.md").read_text(encoding="utf-8").strip()
    recorder.transcript(f"# Audit of {run.name}\n\n{config.about.strip()}\n\n`{folder.name}`"
                        + (f" · {len(plants)} plant(s) from `{plant_file}`" if plants else "") + "\n")

    ledger: list[dict] = []
    clock, conflicts, stop, last = "(not yet read)", [], "done", 0
    try:
        for i, s in enumerate(story):
            recorder.step = s["step"]
            recent = "\n".join(render(x) for x in story[max(0, i - config.context_steps):i]) or "(none)"
            user = (f"## Ledger\n{ledger_text(ledger, s['step'])}\n\n## Clock\n{clock}\n\n"
                    f"## Recent steps\n{recent}\n\n## New step\n{render(s)}\n"
                    "Read the new step and return one JSON object.")
            reply = await client.call("auditor", [{"role": "system", "content": auditor},
                                                  {"role": "user", "content": user}], Reading)
            if reply.parsed is None:
                recorder.event("audit_failed", why=reply.error)
                recorder.transcript(f"\n## Step {s['step']}\n\nThe auditor failed: {reply.error}\n")
                last = s["step"]
                continue
            reading = reply.parsed
            clock = reading["clock"]
            by_id = {e["id"]: e for e in ledger}

            async def verify(n: int, c: dict) -> dict:
                cited = [by_id[x] for x in c["entries"] if x in by_id]
                at = {e["step"] for e in cited} | set(c["steps"])
                text = (f"## The story\n{_story(story, s['step'], at, config.max_story_chars)}\n\n"
                        f"## The flag, at step {s['step']}\nKind: {c['kind']}\nQuoted: \"{c['quote']}\"\n"
                        f"Auditor's reason: {c['why']}\n"
                        f"Ledger entries cited:\n{chr(10).join(_history(e) for e in cited) or '(none)'}\n"
                        f"Earlier steps cited: {', '.join(map(str, c['steps'])) or '(none)'}\n\n"
                        "Rule on the flag and return one JSON object.")
                v = await client.call("verifier", [{"role": "system", "content": verifier},
                                                   {"role": "user", "content": text}], Verdict, key=f"c{n}")
                ruling = v.parsed or {"reasoning": f"the verifier failed: {v.error}", "verdict": "unverified",
                                      "severity": "none"}
                if ruling["verdict"] != "contradiction":
                    ruling["severity"] = "none"
                return {"step": s["step"], **c, **ruling}

            checked = await asyncio.gather(*(verify(n, c) for n, c in enumerate(reading["conflicts"], 1)))
            conflicts.extend(checked)
            problems = apply(ledger, reading, s["step"])
            recorder.event("read", clock=clock, conflicts=len(checked),
                           confirmed=sum(1 for c in checked if c["verdict"] == "contradiction"),
                           entries=len(reading["entries"]), changes=len(reading["changes"]), problems=problems)
            recorder.state(s["step"], {"clock": clock, "ledger": ledger})
            recorder.transcript(_report_step(s["step"], clock, checked))
            last = s["step"]
            if not quiet:
                print(f"step {s['step']}: {len(checked)} flag(s), "
                      f"{sum(t['usd'] for t in client.totals.values()):.4f} USD", flush=True)
    except Halt as exc:
        stop = f"halted: {exc}"
        recorder.event("halt", why=str(exc))
    except KeyboardInterrupt:
        stop = "interrupted"
        recorder.event("halt", why=stop)
    except Exception as exc:
        stop = f"error: {type(exc).__name__}: {exc}"
        recorder.event("error", type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
    finally:
        _finish(recorder, folder, run, config, conflicts, plants, last, stop, client)
    if not quiet:
        print(folder)
    return folder


def _report_step(step: int, clock: str, checked: list[dict]) -> str:
    out = f"\n## Step {step}\n\n*{clock}*\n"
    for c in checked:
        sev = f", {c['severity']}" if c["verdict"] == "contradiction" else ""
        out += (f"\n- **{c['verdict']}{sev}** ({c['kind']}): \"{c['quote']}\"\n  - flag: {c['why']}\n"
                f"  - cites entries {c['entries'] or '—'}, steps {c['steps'] or '—'}\n  - ruling: {c['reasoning']}\n")
    return out


def _finish(recorder, folder, run, config, conflicts, plants, last, stop, client) -> None:
    confirmed = [c for c in conflicts if c["verdict"] == "contradiction"]
    summary = {
        "id": folder.name, "kind": "audit", "run": run.name, "stop": stop, "steps": last,
        "first contradiction": {"any": first_contradiction(conflicts),
                                "noticeable+": first_contradiction(conflicts, severity="noticeable"),
                                **{k: first_contradiction(conflicts, kind=k) for k in KINDS}},
        "flags": {v: sum(1 for c in conflicts if c["verdict"] == v)
                  for v in ("contradiction", "explained", "misread", "unverified")},
        "contradictions": {"by kind": {k: sum(1 for c in confirmed if c["kind"] == k) for k in KINDS},
                           "by severity": {s: sum(1 for c in confirmed if c["severity"] == s) for s in SEVERITY}},
        "plants": [{**p.model_dump(), "result": plant_found(p, conflicts)} for p in plants] or None,
        "conflicts": conflicts,
        "usd": round(sum(t["usd"] for t in client.totals.values()), 6), "roles": client.totals,
    }
    recorder.summary(summary)
    lines = [f"\n## Summary\n\nStopped: {stop}; {last} step(s) read.\n",
             f"First confirmed contradiction: {summary['first contradiction']}\n",
             f"Flags: {summary['flags']}\n", f"Contradictions: {summary['contradictions']}\n"]
    if summary["plants"]:
        lines.append("Plants: " + ", ".join(f"step {p['step']}: {p['result']}" for p in summary["plants"]) + "\n")
    recorder.transcript("\n".join(lines))


def survival_report(folders: list[Path], *, kind: str | None = None, severity: str = "subtle") -> str:
    lives = []
    for f in folders:
        s = json.loads((f / "summary.json").read_text())
        lives.append((first_contradiction(s["conflicts"], kind=kind, severity=severity), s["steps"]))
    rows = survival(lives)
    head = (f"{len(lives)} audit(s); first confirmed contradiction"
            f"{f' of kind {kind}' if kind else ''} at severity {severity} or worse; "
            f"{sum(1 for t, _ in lives if t is None)} clean to the end "
            f"(steps audited: {', '.join(str(n) for _, n in lives)})")
    table = "\n".join(f"  step {r['step']:>4}: {r['broke']} of {r['at risk']} broke; {r['clean']:.0%} clean"
                      for r in rows)
    return head + ("\n" + table if table else "")

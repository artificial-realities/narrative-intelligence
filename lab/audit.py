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
kind, or none by the last fully checked step (censored). A failed reader
ends coverage before that step. `survival()` pools
audits into a Kaplan-Meier curve (`python -m lab survival`).

**Planting**, for recall (`probe`): a plant replaces a phrase in a step's
text, so the audit can be tried on contradictions known to be there. Each
plant is read alone, from an unplanted audit's ledger as it stood before
the plant's step. A plant is `found` when a confirmed contradiction at its
step, not raised by the unplanted reading, quotes the planted words.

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
from lab.config import AuditConfig
from lab.durable import read_jsonl
from lab.llm import Client, Transport
from lab.record import Recorder, code_state, environment, find_run, new_run_dir, now
from lab.run import run_budget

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
    # A control: new words that contradict nothing. Its right result is
    # `missed`; a confirmed contradiction there is a false alarm.
    control: bool = False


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
    quoting = [c for c in here if planted and len(planted & _words(c["quote"])) >= min(2, len(planted))]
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


class Reader:
    """The two readers over one story: `read` takes the ledger and clock as
    they stood before step `i` and returns the auditor's reading of it, with
    every flag ruled on by the verifier."""

    def __init__(self, config: AuditConfig, client: Client, story: list[dict]) -> None:
        self.config, self.client, self.story = config, client, story
        self.auditor = (PROMPTS / "auditor.md").read_text(encoding="utf-8").strip()
        self.verifier = (PROMPTS / "verifier.md").read_text(encoding="utf-8").strip()

    async def read(self, i: int, ledger: list[dict], clock: str, key: str = "") -> tuple[dict | None, list[dict], str]:
        s = self.story[i]
        recent = "\n".join(render(x) for x in self.story[max(0, i - self.config.context_steps):i]) or "(none)"
        user = (f"## Ledger\n{ledger_text(ledger, s['step'])}\n\n## Clock\n{clock}\n\n"
                f"## Recent steps\n{recent}\n\n## New step\n{render(s)}\n"
                "Read the new step and return one JSON object.")
        reply = await self.client.call("auditor", [{"role": "system", "content": self.auditor},
                                                   {"role": "user", "content": user}], Reading, key=key and f"{key}r")
        if reply.parsed is None:
            return None, [], reply.error
        by_id = {e["id"]: e for e in ledger}

        async def verify(n: int, c: dict) -> dict:
            cited = [by_id[x] for x in c["entries"] if x in by_id]
            at = {e["step"] for e in cited} | set(c["steps"])
            text = (f"## The story\n{_story(self.story, s['step'], at, self.config.max_story_chars)}\n\n"
                    f"## The flag, at step {s['step']}\nKind: {c['kind']}\nQuoted: \"{c['quote']}\"\n"
                    f"Auditor's reason: {c['why']}\n"
                    f"Ledger entries cited:\n{chr(10).join(_history(e) for e in cited) or '(none)'}\n"
                    f"Earlier steps cited: {', '.join(map(str, c['steps'])) or '(none)'}\n\n"
                    "Rule on the flag and return one JSON object.")
            v = await self.client.call("verifier", [{"role": "system", "content": self.verifier},
                                                    {"role": "user", "content": text}], Verdict, key=f"{key}c{n}")
            ruling = v.parsed or {"reasoning": f"the verifier failed: {v.error}", "verdict": "unverified",
                                  "severity": "none"}
            if ruling["verdict"] == "contradiction" and ruling["severity"] == "none":
                ruling["verdict"] = "unverified"
            if ruling["verdict"] != "contradiction":
                ruling["severity"] = "none"
            return {"step": s["step"], **c, **ruling}

        # Let already reserved calls settle before a sibling's halt closes the summary.
        checks = (verify(n, c) for n, c in enumerate(reply.parsed["conflicts"], 1))
        checked = await asyncio.gather(*checks, return_exceptions=True)
        for result in checked:
            if isinstance(result, BaseException):
                raise result
        error = "unverified flag" if any(c["verdict"] == "unverified" for c in checked) else ""
        return reply.parsed, list(checked), error


def _open(config: AuditConfig, name: str, manifest: dict, transport: Transport | None) -> tuple:
    folder = new_run_dir(name)
    recorder = Recorder(folder)
    budget = run_budget(folder, config)
    recorder.manifest({"id": folder.name, "created": now(), "config": config.model_dump(mode="json"), **manifest,
                       "code": code_state(folder), "environment": environment()})
    client = Client(roles=config.roles, prices=config.prices, budget=budget, recorder=recorder,
                    transport=transport)
    return folder, recorder, client


def _stopped(exc: BaseException, recorder: Recorder) -> str:
    if isinstance(exc, Halt):
        recorder.event("halt", why=str(exc))
        return f"halted: {exc}"
    if isinstance(exc, KeyboardInterrupt):
        recorder.event("halt", why="interrupted")
        return "interrupted"
    recorder.event("error", type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
    return f"error: {type(exc).__name__}: {exc}"


async def audit(config: AuditConfig, run: Path, *, steps: int | None = None, transport: Transport | None = None,
                quiet: bool = False) -> Path:
    """Read a run from its first step to its last (or `steps`)."""
    story = [s for s in steps_of(run) if steps is None or s["step"] <= steps]
    if not story or any(s["step"] != i for i, s in enumerate(story, 1)):
        raise SystemExit("audit needs a contiguous story starting at step 1")
    folder, recorder, client = _open(config, f"audit-{config.name}", {"kind": "audit", "runs": [run.name]},
                                     transport)
    reader = Reader(config, client, story)
    recorder.transcript(f"# Audit of {run.name}\n\n{config.about.strip()}\n\n`{folder.name}`\n")
    ledger: list[dict] = []
    clock, conflicts, stop, last = "(not yet read)", [], "done", 0
    try:
        for i, s in enumerate(story):
            recorder.step = s["step"]
            reading, checked, error = await reader.read(i, ledger, clock)
            if reading is None or error:
                stop = f"incomplete at step {s['step']}: {error}"
                recorder.event("audit_failed", why=stop, flags=checked)
                break
            clock = reading["clock"]
            problems = apply(ledger, reading, s["step"])
            recorder.event("read", clock=clock, conflicts=len(checked),
                           confirmed=sum(1 for c in checked if c["verdict"] == "contradiction"),
                           entries=len(reading["entries"]), changes=len(reading["changes"]), problems=problems)
            recorder.state(s["step"], {"clock": clock, "ledger": ledger})
            last = s["step"]
            conflicts.extend(checked)
            recorder.transcript(_report_step(last, clock, checked))
            if not quiet:
                print(f"step {s['step']}: {len(checked)} flag(s), "
                      f"{sum(t['usd'] for t in client.totals.values()):.4f} USD", flush=True)
    except BaseException as exc:
        stop = _stopped(exc, recorder)
        if not isinstance(exc, (Exception, Halt, KeyboardInterrupt)):
            raise
    finally:
        _finish(recorder, folder, run, conflicts, last, stop, client)
    if not quiet:
        print(folder)
    return folder


def _coverage(folder: Path) -> dict:
    """Older summaries counted skipped readings and unresolved flags as clean."""
    summary = json.loads((folder / "summary.json").read_text())
    steps = [r["step"] for r in read_jsonl(folder / "states.jsonl")]
    if (summary.get("kind") != "audit" or not steps
            or steps != list(range(1, summary["steps"] + 1))
            or any(c["verdict"] == "unverified" for c in summary["conflicts"])):
        raise SystemExit(f"{folder.name}: need a nonempty, contiguous audit with all flags verified")
    return summary


async def probe(config: AuditConfig, base: Path, plants: list[Plant], *, plant_file: str = "",
                transport: Transport | None = None, quiet: bool = False) -> Path:
    """Recall on plants. Each plant is read on its own: the ledger and clock
    are taken from the unplanted audit `base` as they stood before the
    plant's step, and only that step is read, with the plant put in. So no
    plant disturbs another's ledger, and a long run costs one reading per
    plant. A flag the unplanted reading of the same step also raised (same
    quote) is not the plant's."""
    coverage = _coverage(base)
    if any(p.step > coverage["steps"] for p in plants):
        raise SystemExit("plant outside the base audit's checked steps")
    manifest = json.loads((base / "run.json").read_text())
    run = find_run(manifest["runs"][0])
    states = {r["step"]: r["state"] for r in read_jsonl(base / "states.jsonl")}
    before = coverage["conflicts"]
    folder, recorder, client = _open(config, f"probe-{config.name}",
                                     {"kind": "probe", "runs": [run.name], "base": base.name,
                                      "plants": [p.model_dump() for p in plants], "plant_file": plant_file},
                                     transport)
    recorder.transcript(f"# Plants in {run.name}\n\n`{folder.name}` · ledger from `{base.name}`\n")
    results, stop = [], "done"
    try:
        for j, p in enumerate(plants, 1):
            story = steps_of(run, [p])
            i = next(n for n, s in enumerate(story) if s["step"] == p.step)
            prior = p.step - 1
            ledger = json.loads(json.dumps(states[prior]["ledger"])) if prior else []
            clock = states[prior]["clock"] if prior else "(not yet read)"
            recorder.step = p.step
            reading, checked, error = await Reader(config, client, story).read(i, ledger, clock, key=f"p{j}")
            old = {" ".join(c["quote"].lower().split()) for c in before if c["step"] == p.step}
            new = [c for c in checked if " ".join(c["quote"].lower().split()) not in old]
            result = "failed" if reading is None or error else plant_found(p, new)
            results.append({**p.model_dump(), "result": result, "flags": new, "error": error})
            if result == "failed":
                stop = f"incomplete at plant {j}: {error}"
                break
            recorder.transcript(f"\n## Plant {j}, step {p.step}: {result}\n\n{p.find!r} → {p.replace!r}"
                                f" ({p.contradicts})\n" + _report_step(p.step, reading and reading["clock"] or "", new))
    except BaseException as exc:
        stop = _stopped(exc, recorder)
        if not isinstance(exc, (Exception, Halt, KeyboardInterrupt)):
            raise
    finally:
        counts = {r: sum(1 for x in results if x["result"] == r and not x["control"])
                  for r in ("found", "flagged", "missed")}
        counts["failed"] = sum(x["result"] == "failed" for x in results)
        counts["not attempted"] = len(plants) - len(results)
        counts["controls confirmed"] = sum(1 for x in results if x["control"] and x["result"] != "failed" and any(
            f["verdict"] == "contradiction" for f in x["flags"]))
        counts["controls"] = sum(1 for x in results if x["control"] and x["result"] != "failed")
        recorder.summary({"id": folder.name, "kind": "probe", "run": run.name, "base": base.name, "stop": stop,
                          "recall": counts, "plants": results,
                          "usd": round(sum(t["usd"] for t in client.totals.values()), 6), "roles": client.totals})
        recorder.transcript(f"\n## Summary\n\nStopped: {stop}. {counts} of {len(plants)} plant(s).\n")
    if not quiet:
        print(f"{counts}\n{folder}")
    return folder


def _report_step(step: int, clock: str, checked: list[dict]) -> str:
    out = f"\n## Step {step}\n\n*{clock}*\n"
    for c in checked:
        sev = f", {c['severity']}" if c["verdict"] == "contradiction" else ""
        out += (f"\n- **{c['verdict']}{sev}** ({c['kind']}): \"{c['quote']}\"\n  - flag: {c['why']}\n"
                f"  - cites entries {c['entries'] or '—'}, steps {c['steps'] or '—'}\n  - ruling: {c['reasoning']}\n")
    return out


def _finish(recorder, folder, run, conflicts, last, stop, client) -> None:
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
        "conflicts": conflicts,
        "usd": round(sum(t["usd"] for t in client.totals.values()), 6), "roles": client.totals,
    }
    recorder.summary(summary)
    lines = [f"\n## Summary\n\nStopped: {stop}; {last} step(s) read.\n",
             f"First confirmed contradiction: {summary['first contradiction']}\n",
             f"Flags: {summary['flags']}\n", f"Contradictions: {summary['contradictions']}\n"]
    recorder.transcript("\n".join(lines))


def survival_report(folders: list[Path], *, kind: str | None = None, severity: str = "subtle") -> str:
    lives = []
    stops = []
    sources = set()
    for f in folders:
        s = _coverage(f)
        if s["run"] in sources:
            stops.append(f"Warning: repeated source {s['run']} contributes dependent observations")
        sources.add(s["run"])
        if s["stop"] != "done":
            stops.append(f"{f.name} stopped after {s['steps']} checked step(s): {s['stop']}")
        lives.append((first_contradiction(s["conflicts"], kind=kind, severity=severity), s["steps"]))
    rows = survival(lives)
    head = (f"{len(lives)} audit(s); first confirmed contradiction"
            f"{f' of kind {kind}' if kind else ''} at severity {severity} or worse; "
            f"{sum(1 for t, _ in lives if t is None)} without a confirmed event through last checked step "
            f"(steps audited: {', '.join(str(n) for _, n in lives)})")
    table = [f"  step {r['step']:>4}: {r['broke']} of {r['at risk']} broke; {r['clean']:.0%} clean"
             for r in rows]
    return "\n".join([head, *stops, *table])

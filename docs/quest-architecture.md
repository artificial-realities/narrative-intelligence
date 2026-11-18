# Quest Architecture Proposal

## What This Is

A catalog of short, wildly different interactive films. Each one opens with
a clear quest — rescue someone, survive something, pull off a heist — and
the viewer steers with their own words. Any approach that fits the world can
work. Success is judged by what actually happens in the story, not by
following a script.

Each story has its own tone, world rules, stakes and failure conditions.
Some have in-story deadlines. All of them end.

**Launch plan:** 2–3 free stories, then a paid catalog.

---

## Agent Naming

Goldfish and Elephant become **Writer** and **Editor**.

Standard practice in multi-agent systems (Anthropic, OpenAI, LangGraph) is
descriptive role names: planner, writer, evaluator, researcher. No
metaphors.

| Old name | New name | Role |
|----------|----------|------|
| Goldfish | **Writer** | Writes the next beat (1–4 clips). On the critical path. |
| Elephant | **Editor** | Reviews the broader narrative every ~10 clips. Maintains the notebook (characters, seeds, truths). Off the critical path. |
| _(new)_ | **Referee** | Judges quest-progress claims. Small LLM call, only on beats with claims. |

---

## Quest Definition

A quest is a JSON file that defines the story's shape. The engine and
prompts stay story-agnostic; the quest file is what makes each story
different.

```jsonc
{
  "id": "chads-flight",
  "title": "Chad's Flight",
  "tone": "bro comedy, escalating chaos, heart of gold underneath",
  "start": "opening/",           // baked opening sequence, or a Frame Zero
  "side": "viewer suggests, hero tries",

  "goal": "Get Chad on his flight to Vegas.",
  "clock": {
    "starts": "8:31 AM, Saturday",
    "deadline": "Flight boards at 10:00 AM. Doors close at 10:15 AM."
  },
  "length_minutes": 15,

  "rules": [
    "This is the real world. No magic, no sci-fi.",
    "Chad is cooperative but useless — hungover, one shoe, zero initiative.",
    "Airport security is strict and cannot be bribed or bypassed."
  ],

  "conditions": [
    { "id": "awake",    "text": "Chad is conscious and moving under his own power" },
    { "id": "id",       "text": "Chad has a valid photo ID accepted by the airline" },
    { "id": "airport",  "text": "Chad is physically at the departure gate" },
    { "id": "boarded",  "text": "Chad is on the plane and the door hasn't closed" }
  ],

  "failures": [
    { "id": "missed",   "deadline": true },
    { "id": "arrested", "text": "Chad or the viewer gets arrested" },
    { "id": "quit",     "text": "Chad refuses to go and genuinely means it" }
  ],

  "route": [
    { "id": "wake",     "text": "Noise, water, coffee — classic methods",    "serves": "awake" },
    { "id": "wallet",   "text": "Track down the Uber with Chad's wallet",    "serves": "id" },
    { "id": "drive",    "text": "Borrow a car or convince someone to drive",  "serves": "airport" },
    { "id": "checkin",  "text": "Get through security and to the gate",       "serves": "boarded" }
  ],

  "cast": ["chad", "viewer"]
}
```

**Key rules:**
- **Conditions** are what must all be true for success. They can be met in
  any order. Once met, a condition stays met.
- **Route** is the suggested path, the one the story is roughly paced for.
  But the viewer can skip, combine or replace steps. A stolen passport
  satisfies `id` just as well as finding the wallet.
- **Failures** are ways to lose. `deadline: true` means code checks the
  story clock; the others are judged by the Referee.
- **Rules** are world constraints the Writer must respect.

---

## How a Quest Plays

### The Story Clock

Each clip carries a `time_passes` field (in story-minutes). The engine
adds it to a running clock in the world state. Deadline checks are
deterministic: code compares the clock to `quest.clock.deadline`.

### Writer Claims

Every `ClipSpec` gains a `quest` field:

```jsonc
{
  "quest": [
    { "id": "awake", "evidence": "Chad sits up and asks where his shoe is" }
  ],
  "time_passes": 4
}
```

The Writer claims which conditions are met (or which failure triggered) in
each clip, with one-line evidence. It can claim zero, one or several per
clip.

### Validation (Code)

The existing validator gains quest checks. These are mechanical, no
judgment:

- Unknown condition/failure id → violation
- Claiming an already-met condition → violation
- Claiming success without every condition met → violation
- Clock past deadline → auto-trigger `missed` failure (code, not the Writer)
- Quest already ended → violation

Violations use the existing single re-ask path.

### Referee (LLM)

Runs only on beats that contain quest claims. Sees the clip's action, the
evidence, the quest definition and the world state. Returns a ruling per
claim:

- **accept** — the evidence supports the claim given the world state.
- **reject** — with a one-line reason.

A rejected success/failure claim makes the Writer rewrite the beat with
the ruling. A rejected progress claim is simply dropped (the condition
stays unmet).

The Referee is small and fast: a single structured-output call, no
creativity.

### Editor Audit

The Editor's periodic review gains quest awareness:

- Route milestone statuses (which are done, which are skipped).
- Missed claims the Writer should have made (sent to the Referee).
- Time pressure and pacing notes in the notebook.

---

## Endings

A terminal claim (the last condition met, or a failure triggered) on clip
N:

1. Drops the rest of the current beat (the existing `abort_beat` path).
2. Switches to **epilogue mode**: one Writer call, 2–4 clips, viewer input
   closed. The Writer knows the outcome and wraps up.
3. The producer stops (same path as `--clips`).
4. When the last epilogue clip airs, the run is marked ended and the page
   shows an end card.

A rollback of clip N removes the outcome (the quest is live again).

**No pre-rendered endings.** A re-seed resets costumes and props, so
endings must be generated live. The end card is a static overlay.

---

## Baked Openings

Each quest ships with authored opening beats in `opening/beats.json`.
These are not free-form prose — they're proper `BeatPlan` structures that
run through `apply_clip` + `compile_clip`, plus the Editor's first pass,
then get rendered to video.

This produces a story-folder state at clip K (world state + last frames).
A new playthrough copies that state, and the first live beat is technically
a resume via `resume_from`. The viewer's first input prompt appears after
the opening ends.

---

## Seeding for Variants

Different viewers playing the same quest should see small differences even
before they start steering. This keeps replays fresh and makes the world
feel alive.

**How it works:**

Each quest defines a set of **variant seeds** — small randomised details
that don't affect the quest structure:

```jsonc
{
  "variants": [
    { "slot": "chad_shirt",  "options": ["Hawaiian shirt", "inside-out hoodie", "no shirt"] },
    { "slot": "uber_driver",  "options": ["Karen who lectures him", "stoned philosophy major", "retired cop"] },
    { "slot": "weather",      "options": ["pouring rain", "absurdly sunny", "foggy"] }
  ]
}
```

At the start of a run, the engine picks one option per slot (random, or
deterministic from a seed integer the viewer can share). The resolved
variants are injected into the Writer's context as world facts. The quest
conditions and route don't change — only colour and flavour.

**Open question:** should the baked opening be variant-aware (multiple
rendered openings) or should variants only kick in at the live boundary?
Multiple openings cost GPU time; variant-only-after-opening is simpler but
the opening feels identical on replay.

---

## Checkpoints and Replay

Ported from the story-map branch. A checkpoint is a full story-folder
snapshot (world state + last frames + quest state).

**Automatic checkpoints at:**
- End of the baked opening (every playthrough starts from here)
- Each condition met
- Editor's turning-point marks

**Replay** is a new run from the opening checkpoint. Same quest, same
opening, fresh story clock, all conditions reset.

**Resume** is loading a mid-run checkpoint and continuing. The viewer picks
up where they left off.

---

## Quest Log (for the future map)

`quest.jsonl` — one line per event, written on air:

```jsonc
{ "clip": 42, "type": "progress", "id": "awake", "evidence": "...", "story_time": "8:47 AM", "location": "apartment", "via": "route:wake" }
{ "clip": 58, "type": "progress", "id": "id", "evidence": "...", "story_time": "9:12 AM", "location": "uber_hq", "via": "own_way", "inputs": [12, 15] }
{ "clip": 91, "type": "failure",  "id": "missed", "story_time": "10:15 AM", "location": "highway" }
{ "clip": 42, "type": "checkpoint", "path": "state/042/" }
```

This is all the map needs: location + time per event, which conditions
were met and how, which viewer inputs led there, and where the checkpoints
are. The map overlay (viewer's route vs suggested route) is a later
feature that reads this log.

---

## Example: Chad's Flight

### A — The Responsible Route (success, ~100 clips)

The viewer follows the suggested route. Wake Chad with coffee. Track
down the Uber driver through the app, recover the wallet. Borrow the
neighbour's car (the neighbour has Opinions). Navigate traffic, get
through security with minutes to spare. Chad boards. Epilogue: Chad
sends a selfie from seat 24B.

Conditions met: `awake` → `id` → `airport` → `boarded`.

### B — The Creative Shortcut (success, ~60 clips)

The viewer realises Chad's passport is in his jacket pocket, skipping
the wallet hunt entirely. They call a mate who's already heading to the
airport. Chad's through security in 40 minutes. Faster, messier, still
valid — the conditions don't care how.

### C — The Disaster (failure)

The viewer tries to fake an ID. Airport security is strict (world
rule). Chad gets detained. `arrested` failure triggers. Epilogue: Chad
calls from airport holding, remarkably chill about the whole thing.

### D — The Clock Runs Out (deadline failure)

Everything is going fine but every step takes slightly too long. The
viewer doesn't realise how tight the margin is. At 10:15 AM story time,
code triggers `missed`. Epilogue: Chad and the viewer sit in the
airport food court, Chad eating a pretzel, oddly at peace.

### E — Different Quest Type: "The Alibi"

A mystery-flavoured quest with a different kind of failure:

> Your flatmate's expensive drone crashed into the neighbour's
> conservatory. The neighbour is out until 6 PM. Fix the conservatory,
> hide the evidence, and have an airtight alibi ready.

Failure `caught`: the neighbour finds evidence, or someone cracks under
questioning. Failure `confess`: the viewer or flatmate voluntarily
confess (a valid but losing move). No deadline failure here — the
tension is about being thorough, not fast.

---

## Open Decisions

1. **Viewer ↔ Hero relationship.** The viewer suggests, but who acts?
   Options: (a) the viewer IS the hero, first person; (b) the viewer
   advises a named hero who interprets suggestions in-character; (c) it
   depends on the quest. This shapes every prompt.

2. **Referee model and cost.** Use gpt-5.6-luna (same as Writer/Editor)
   or a cheaper/faster model? A wrong referee call ruins the quest, so
   accuracy matters more than speed.

3. **Conditions staying met.** Once `awake` is met, can Chad pass out
   again and un-meet it? Current proposal: no, conditions are
   permanent. Simpler, but less dramatic.

4. **Input during opening and epilogue.** Currently: no input during
   opening, no input during epilogue. Should the viewer be able to steer
   the epilogue? ("Chad, don't eat that pretzel.")

5. **Dropping endless mode.** FFF's core is a story that never ends.
   This project's stories end. Do we strip endless-mode code, keep it as
   a flag, or leave it and just never use it?

6. **Referee name.** The document calls it Referee. Alternatives: Judge,
   Arbiter, Validator. (Or just keep Referee.)

---

## Staged Plan

### Stage 1 — One quest, text mode, full lifecycle

Implement the quest definition, Writer claims, code validation, and
endings. No Referee yet (trust the Writer's claims). Run scripted text
films to prove the full lifecycle: start → progress → success, start →
progress → failure, and start → deadline.

_Cost: ~$0.10–0.25 per text film (needs permission)._

### Stage 2 — Referee + Editor audit

Add the Referee LLM call and the Editor's quest-aware review. Run text
films that test claim rejection and the Writer's rewrite loop.

### Stage 3 — Baked opening (GPU)

Author the opening beats, render them, and wire up the resume-from
handover. First playable video quest.

_Cost: GPU rental (needs permission)._

### Stage 4 — Checkpoints and replay

Port checkpoint logic from story-map. Automatic checkpoints at
conditions. Replay from the opening checkpoint.

### Stage 5 — Later

The route map, hints, variant seeding, more quests, the catalog, and
payments.

---

## Repo Cleanup

This repo was cloned from FFF. The codebase is the working engine; the
docs and assets are still FFF's. Clean up as the quest project takes
shape, not all at once.

**Delete (FFF-specific, no value here):**
- `SETUP.md` — FFF setup walkthrough (Vast rental, keys, costs)
- `frame_zero.json` + `frame_zero.png` — Mac in The White (FFF's
  opening); each quest will ship its own opening
- `docs/decisions.md` — FFF's experiment history and measurements;
  this project will record its own
- `story-map` branch — FFF's story-map code; port checkpoint logic
  from FFF's repo when Stage 4 needs it

**Rewrite (structure needed, content is FFF):**
- `README.md` — currently describes FFF's infinite story and MacLaren;
  replace with the quest project's own README
- `AGENTS.md` — conventions and commands still apply, but the framing
  ("Freedom from Finality", "infinite story") needs to change
- `docs/ARCHITECTURE.md` — documents the engine (still true), but
  framed as FFF throughout; strip to what applies and let this doc be
  the new north star

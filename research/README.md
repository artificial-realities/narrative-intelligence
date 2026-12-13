# What we know

The consolidated state of the research: short, current, rewritten as
understanding changes. Raw evidence stays in `runs/` (local); what
supports a finding is cited by run id and commit, and the smallest
sanitized excerpt goes in `evidence/` when others need to see it. Longer
investigations, when worth a page, go in `notes/`.

Experiments, each with its configs and plan, are in `experiments/`.

Status words: *open* (nobody has looked), *hypothesis* (a guess to test),
*observed* (seen, not measured), *supported* (evidence cited, survived a
critical read), *dead end* (tried, failed, why).

## Open questions

- **Progression.** Is a turn-like step of a few moments the right unit at
  all? What should advance a reality when nobody acts: time, events,
  characters' intentions?
- **Genesis.** How much should be authored before a reality begins, and in
  what form: a premise, a typed world, a set of characters with histories?
- **Memory.** What must be kept as fact, and what can be summarised? Others
  find memory modules do not reliably make long runs consistent, and that
  promises and time are what break.
- **Agency.** Do characters need their own minds, or can one storyteller
  voice them all? The one large comparison found separate character agents
  richer at a small cost in consistency (judge-measured). Between the two
  lies a shared mind for a group (a family, a faction, the background
  cast), and a mix that gives close characters their own minds and runs
  distant ones together, promoting them as they matter. The difference may
  lie less in how many models than in what each one knows: a mind that
  holds every character's secrets may be unable to keep them.
- **Coherence over time.** What breaks first in a long run, and when? Others
  measure it as survival to the first contradiction: few runs anywhere
  survive 100 turns.
- **Freedom vs. pull.** What draws a free player into a compelling
  situation without railroading them? Nobody has a validated measure of it.
- **A world of its own.** Does off-screen life (threats, ambitions that
  advance unseen) make a reality feel alive, and does a player notice?
- **Evaluation.** Which checks, judges and simulated players agree with a
  human reader, and where do they mislead? Known so far: short runs hide
  most contradictions, models detect plot holes near chance, simulated
  players are too cooperative. Built, not yet tried on real text: a
  continuity audit (`lab audit`, `lab probe`, `lab survival`) that keeps
  its own ledger of what the player was shown, has each flag checked, and
  reports steps to the first contradiction.

The landscape behind these, with sources and how far each is to be
trusted: [notes/2026-12-13-landscape.md](notes/2026-12-13-landscape.md).

## In progress

- [experiments/2026-12-13-baseline-survival](experiments/2026-12-13-baseline-survival/README.md):
  validate the audit on planted contradictions, then measure how long the
  baseline survives over six 80-step runs, and what breaks first. Configs
  ready; paused 2026-12-13: the owner declined the ~$32 it needs. A
  cheaper design (fewer or shorter runs, a cheaper auditor) can come back
  with a smaller ask.

## Hypotheses

From others' evidence, untested here:

- Most contradictions in a long baseline run concern time and commitments,
  which its world model does not hold (no story clock; promises live only
  in prose). An explicit clock and commitment ledger would delay the first
  contradiction.
- The baseline's characters fail most where motives are needed: they act
  without an established reason, yield to the protagonist, hand out what
  they should withhold. Requiring each action to serve an established goal
  would reduce this.
- Comparisons over runs shorter than about 50 steps, or judged only by a
  model, will mislead us about coherence.

## Findings

None yet. Inherited observations, unmeasured, are in
[notes/2026-12-12-inherited.md](notes/2026-12-12-inherited.md).

## Decisions

- 2026-12-12: the quest game and its video pipeline left the active
  repository (tag `quests-final`); the engine core became
  `engine/baseline`; the lab was built for headless, recorded, budgeted,
  replayable runs.

## Dead ends

None recorded yet.

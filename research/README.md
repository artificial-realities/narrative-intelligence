# What we know

The consolidated state of the research: short, current, rewritten as
understanding changes. Raw evidence stays in `runs/` (local); what
supports a finding is cited by run id and commit, and the smallest
sanitized excerpt goes in `evidence/` when others need to see it. Longer
investigations, when worth a page, go in `notes/`.

Experiments, each with its configs and plan, are in `experiments/`.

Status words: *open* (unresolved here), *hypothesis* (a guess to test),
*observed* (seen, not measured), *supported* (cited evidence withstood
independent scrutiny), *dead end* (tried, failed, why).

## Open questions

- **Progression.** Is a turn-like step of a few moments the right unit at
  all? What should advance a reality when nobody acts: time, events,
  characters' intentions?
- **Genesis.** How much should be authored before a reality begins, and in
  what form: a premise, a typed world, a set of characters with histories?
- **Memory.** What must be kept as fact, and what can be summarised? The
  survey below reports mixed consistency gains from memory modules and
  failures involving promises and time.
- **Agency.** Do characters need their own minds, or can one storyteller
  voice them all? In the surveyed WSE-bench comparison, judges rated
  separate agents richer with a small consistency cost. Between the two
  lies a shared mind for a group (a family, a faction, the background
  cast), and a mix that gives close characters their own minds and runs
  distant ones together, promoting them as they matter. The difference may
  lie less in how many models than in what each one knows: a mind that
  holds every character's secrets may be unable to keep them.
- **Coherence over time.** What breaks first in a long run, and when? The
  survey reports few clean 100-turn runs in *Stick to the Script*.
- **Freedom vs. pull.** What draws a free player into a compelling
  situation without railroading them? The survey found no validated
  measure for our setting.
- **A world of its own.** Does off-screen life (threats, ambitions that
  advance unseen) make a reality feel alive, and does a player notice?
- **Evaluation.** Which checks, judges and simulated players agree with a
  human reader, and where do they mislead? The survey flags risks with
  short runs, missed plot holes and cooperative simulated players.
  Their extent here is unknown. Built, not yet tried on real text: a
  continuity audit (`lab audit`, `lab probe`, `lab survival`) that keeps
  its own ledger of what the player was shown, has each flag checked, and
  reports steps to the first contradiction.

The landscape behind these, with sources and how far each is to be
trusted: [notes/2026-12-13-landscape.md](notes/2026-12-13-landscape.md).

## Paused

- [experiments/2026-12-13-baseline-survival](experiments/2026-12-13-baseline-survival/README.md):
  validate the audit on planted contradictions, then measure how long the
  baseline survives over six 80-step runs, and what breaks first. Configs
  ready. The owner declined the estimated $32 on 2026-12-13 and asked
  to let this rest. No runs or funding.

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

- **Observed in scripted histories.** A shared protagonist can reduce
  retrieval of player choices to recency ([boat probe](experiments/2026-12-13-mark-recall/README.md),
  `375476d`). Another layer can rescue an old choice. But one passing
  mention of a ship made the complete prompts for two different song
  choices identical. A longer recent window even hid a checkpoint
  ([paired test and scope](experiments/2026-12-13-return-memory/README.md),
  `bd006e9`). No model answers tested. In a recorded lighthouse run,
  rolling prose preserved two older details with
  [a possible shift in timing](evidence/2026-12-13-lighthouse-beam.md).
- **Observed in six 24-step runs** at `b522d5fd`. Every older summary
  any entity could retrieve was already shown. The 72 appearances
  covered only four different summaries. The [coverage test](experiments/2026-12-13-archive-coverage/README.md)
  (`61ea12e`) concerns silent or time-passing players and one retrieval
  route. It does not measure what the roles remembered.
- **Observed in the same runs.** The validator put all 16 explicit
  departures back in the scene by treating participation as presence
  at the end. [Honoring the exits](experiments/2026-12-13-archive-coverage/README.md#did-departures-cause-the-repeated-returns)
  changed no summary returns with fixed replies (`af0df32`). Effects on
  live behavior are unknown.

Inherited observations, unmeasured, are in
[notes/2026-12-12-inherited.md](notes/2026-12-12-inherited.md).

## Decisions

- 2026-12-12: the quest game and its video pipeline left the active
  repository (tag `quests-final`); the engine core became
  `engine/baseline`; the lab was built for headless, recorded, budgeted,
  replayable runs.

## Dead ends

None recorded yet.

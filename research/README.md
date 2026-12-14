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
  characters' intentions? In the baseline, nothing does unless someone in
  the protagonist's scene carries it (finding below). Whether silence
  should pass time is a design choice for the owner: the quest era chose
  a world that waits for the player, the vision one that does not.
- **Genesis.** How much should be authored before a reality begins, and in
  what form: a premise, a typed world, a set of characters with histories?
- **Memory.** What must be kept as fact, and what can be summarised?
  Even an immediate promise can lose its recipient. In the
  [paired café scenes](experiments/2026-12-14-spoken-reply/README.md)
  (`19a1438`, probe `0368685`), swapping who whispered changed the
  player's view but left the baseline state and both roles' next
  messages identical. Keeping recent exchanges with a deferred
  instruction preserved the cue through eight beats of interruption.
  If four beats passed before the player replied, both roles still
  lost the cue. Scripted replies only.
- **Agency.** Do characters need their own minds, or can one storyteller
  voice them all? In the surveyed WSE-bench comparison, judges rated
  separate agents richer with a small consistency cost. Between the two
  lies a shared mind for a group (a family, a faction, the background
  cast), and a mix that gives close characters their own minds and runs
  distant ones together, promoting them as they matter. The difference may
  lie less in how many models than in what each one knows: a mind that
  holds every character's secrets may be unable to keep them. In the
  baseline it cannot keep them out of a character's choices, whichever
  side they help (finding below). Would a mind that knows only its own
  part decide well enough to be worth a call?
- **Coherence over time.** What breaks first in a long run, and when? The
  survey reports few clean 100-turn runs in *Stick to the Script*.
- **Freedom vs. pull.** What draws a free player into a compelling
  situation without railroading them? The survey found no validated
  measure for our setting. Count chances to respond after an offer.
  In the [fixed-script control](experiments/2026-12-14-player-attribution/README.md)
  (`b522d5fd`, plan `51a20d3`), Edda asked twice but the player got
  one turn before she left. All 66 readings passed on by the Editor
  in six waiting runs cited every input so far. Those counts cannot
  establish a preference. No human players tested.
- **A world of its own.** Does off-screen life (threats, ambitions that
  advance unseen) make a reality feel alive, and does a player notice?
  The baseline has none yet to notice (finding below).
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
  would reduce this. The keeper cases below give mixed reasons to
  expect that rule to help.
- Comparisons over runs shorter than about 50 steps, or judged only by a
  model, will mislead us about coherence.

From our own runs, untested:

- A character's choice made by a call that sees only what that character
  knows removes the leak (the guard near one half, the guide near the
  unsaid rate) at the cost of one call, without a worse story.
- A story clock with the world's moves as dated entries, applied off
  screen when due, would let a reality move without the player where the
  baseline stalls (the empty-chair lighthouse is the test case), at the
  risk of a world that lurches.

## Findings

- **Observed in two controlled tests: characters act on what only the
  Writer knows, for or against the protagonist, invisibly**
  ([omniscient leak](experiments/2026-12-14-omniscient-leak/README.md),
  [whose side](experiments/2026-12-14-whose-side/README.md), `70ca503`
  and `1b2c753`, 140 runs, $0.18). Authored worlds; only a hidden truth
  varies. A guide who last saw a well dry chose it in 16 of 30 runs when
  it held water, 3 of 30 when dry, 7 of 20 with nothing said, with the
  same stated uncertainty in both. A gate guard opened the one of two
  identical crates that hid saffron in 51 of 60 runs, landing the
  protagonist before the magistrate. The narration never told, no cue
  appeared, and no single transcript shows it. Predicted and coded before
  the key was read; not yet checked by another reader. One cheap model at
  low effort, two beats each; a stronger Writer is untested.
- **Observed: the baseline's world does not live off screen** (12 runs
  of 24 steps at `b522d5f`, three premises, nobody playing or the player
  only giving time; $0.36). The world model never records a development
  away from the protagonist; off-screen life exists only as the Editor's
  prose and arrives only when someone walks into the scene. It cannot
  even keep a departure (the validator item below). With nobody playing,
  a premise moved only where a character in the scene could carry it
  (both caravans), and stalled for minutes of story time where the
  protagonist was the one asked to decide or the other person was
  withdrawn (both fairs, both lighthouses). Handing over two or three
  days did not help where no one in the scene carried it: no one came to
  either lighthouse, the late boat never arrived, and the Editor copied
  its `world_moves` word for word. One reader's codes, one cheap model;
  [experiment, codes and what to try next](experiments/2026-12-13-empty-chair/README.md).
- **Revised after [checking the disclosures](experiments/2026-12-14-keeper-disclosure/README.md)**
  in the same records (`b522d5f`, plan `eacd72f`). Both silent keepers
  exposed a fault unasked. Only Halden explained his silence. His lamp
  stayed lit. Rusk kept his blackout private. Separate practical warnings
  from personal admissions when testing motives. One reader's
  reinterpretation, no causal test.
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

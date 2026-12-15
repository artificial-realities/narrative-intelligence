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

- **Progression.** Should time, events or characters' intentions drive the
  next step? How far should the world advance while a player thinks?
  If a long action spans a deadline, when can the player intervene?
  The quest era chose to wait for the player. Silence and explicitly
  asking for time to pass are different tests.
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
  distant ones together. What must the chooser know, and when should
  the storyteller learn the truth? A guard often chooses a crate and
  reveals its contents in a single moment (finding below).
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
  Can we distinguish an event established before anyone reports it
  from one invented when the news arrives?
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

- Where a character has no grounds to choose (the gate), only taking
  the choice from the Writer who knows removes the leak: the engine's
  seeded dice, or a call that sees only what the character knows. Either
  costs drama the Writer now supplies: without a hidden truth it still
  lets the guard find the saffron (finding below).
- The instruction that reduced the guide's tendency to choose by
  hidden water will still help with a live Editor. Does its effect
  depend on the guide having evidence? Vary the evidence in one scene.
- Keeping the time of a trigger and what can cancel its consequence
  would help carry commitments across scenes. Test the same cracked
  drive across its deadline, with and without intervention. Advancing
  the world and deciding when to tell the player are separate problems.

## Findings

- **Supported in two authored openings.** Choices track a fact hidden
  from the characters. A guide recommended the well in 16/30 runs with
  water, 3/30 when dry, 7/20 when unspecified. No one said it would
  hold water. A guard picked the crate hiding saffron in 51/60 runs
  without a visible clue. Two readers agreed on every choice in the
  same 140 recordings (`70ca503`, `1b2c753`, gpt-6-luna at low effort,
  two beats). The [guide check](experiments/2026-12-14-guide-choice-check/README.md)
  (`bb477ae`) left the Editor and Writer both in play; the perspective
  test below separates them. The
  [guard check](experiments/2026-12-14-guard-choice-check/README.md)
  (`97566d3`) leaves word order and a preference for revealing the
  packet open. The guard committed before the first ordinary player
  turn in 56/60 scenes. By beat two, 49 showed a packet and 39 named
  saffron. No human players or independent sample.
- **Observed at the gate** in the [perspective test](experiments/2026-12-15-perspective/README.md)
  (`1f371ec` to `d8b661e`, 838 two-beat runs in all, $1.29). With
  the notebook fixed and clause order crossed, the guard opened the
  saffron crate in 74/78 openings, 72/79 with the instruction to
  respect ignorance, 63/80 with explicit reasoning (gpt-6-luna, low).
  gpt-6.2-sol singled it out in 39/40. With no secret sentence, 21/27
  openings showed a discovery. One reader. A preference for discovery
  could help explain the guard's luck.
- **Supported for the guide** by a [second reading](experiments/2026-12-15-guide-timing/README.md)
  (`4972422`, same 528 caravan runs). With 18 scripted notebooks the
  wet minus dry gap in north advice fell from +44 to −8 points with
  the instruction. With water, 16 fewer north, 15 more east and one
  more open. Even adverse completions leave a drop if calls stand.
  The reasoning prompt and field gave +36 and brought advice forward.
  The live Editor gap was larger (+60) in a separate baseline comparison.
  Its contribution remains uncertain. Two scenes cannot isolate why
  the instruction helped in only one.
- **Observed before the first player turn.** Of 295 openings still
  awaiting a route, just two had named Tamar and the cost in rations.
  [Pausing after the first moment](experiments/2026-12-15-guide-timing/README.md#how-early-is-the-answer)
  leaves 362 open but only one names Tamar. Mara's question gives both
  options to the Writer. Players see a shorter briefing. One authored
  setup, fixed text, no human players.
- **Revised after [checking deadlines](experiments/2026-12-15-when-due/README.md)**
  (`c3489e2`). In the twelve [empty-chair runs](experiments/2026-12-13-empty-chair/README.md)
  (24 steps at `b522d5fd`, one model, $0.36), both silent caravans
  travelled for hours while fairs and lighthouses stayed in one room.
  The waiting keepers repeated chores for hours. None of the four
  boats had a new arrival date. Off-screen life can progress in prose.
  A runner reported a council decision in the bailiff’s absence. The
  Editor tracked the next hearing from tomorrow to today before news
  arrived. Edda's portrait put her back at work in the store while the
  scene still listed her at the lighthouse. This is a second reading
  of the same stories. There was no separate council simulation.
- **Observed in [paired replays](experiments/2026-12-15-when-due/README.md#same-hour-different-deadline).**
  At hour 60 a hypothetical report was due in one history and an
  hour away in the other. Even with the first fog check dated in a
  summary, each role received identical messages across the pair.
  Keeping the date in the notebook distinguished them. Scripted times
  and fixed replies on one lighthouse record (`b522d5fd`, replay `97910c9`).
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

- 2026-12-15: prompting the one Writer who knows the truth, or using a
  stronger one, to stop a character's blind choice from following it
  (the gate: an instruction, a reasoning schema, gpt-6.2-sol at low
  effort; the [perspective test](experiments/2026-12-15-perspective/README.md)).
  The schema took the rate from 95% to 79%, still far above one half.
  Untried: higher reasoning effort, other wordings.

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
  would reduce this. (In both silent lighthouse runs a keeper silent by
  the premise gave up his secret to an apprentice who had said nothing.)
- Comparisons over runs shorter than about 50 steps, or judged only by a
  model, will mislead us about coherence.

From our own runs, untested:

- A story clock with the world's moves as dated entries, applied off
  screen when due, would let a reality move without the player where the
  baseline stalls (the empty-chair lighthouse is the test case), at the
  risk of a world that lurches.

## Findings

- **Observed: the baseline's world does not live off screen** (12 runs
  of 24 steps at `b522d5f`, three premises, nobody playing or the player
  only giving time; $0.36). The world model never records a development
  away from the protagonist; off-screen life exists only as the Editor's
  prose and arrives only when someone walks into the scene. With nobody
  playing, a premise moved only where a character in the scene could
  carry it (both caravans), and stalled for minutes of story time where
  the protagonist was the one asked to decide or the other person was
  withdrawn (both fairs, both lighthouses). Handing over two or three
  days did not help where no one in the scene carried it: no one came to
  either lighthouse, the late boat never arrived, and the Editor copied
  its `world_moves` word for word. One reader's codes, one cheap model;
  [experiment, codes and what to try next](experiments/2026-12-13-empty-chair/README.md).
- **Observed in a synthetic probe** (baseline `a43df7f`). When every
  player choice shares a present protagonist, explicitly naming the
  original boat cannot retrieve its naming record after five newer marks
  for the Writer or ten for the Editor. The Editor can also crowd out
  marks through earlier inputs. [Controlled histories and limits](experiments/2026-12-13-mark-recall/README.md)
  cover only the player sections. Whether this causes forgetting in play
  is open.

Inherited observations, unmeasured, are in
[notes/2026-12-12-inherited.md](notes/2026-12-12-inherited.md).

## Decisions

- 2026-12-12: the quest game and its video pipeline left the active
  repository (tag `quests-final`); the engine core became
  `engine/baseline`; the lab was built for headless, recorded, budgeted,
  replayable runs.

## Dead ends

None recorded yet.

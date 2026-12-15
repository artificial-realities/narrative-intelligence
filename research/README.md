# What we know

The state of the research, rewritten as understanding changes. Start
with *Where we stand* and *Directions*: they say what the work is for.
Raw evidence stays in `runs/` (local); a finding cites run ids and
commits, the smallest sanitized excerpt goes in `evidence/` when
others need to see it, and an investigation worth a page goes in
`notes/`. Experiments, each with its configs and plan, are in
`experiments/`.

Status words: *open* (unresolved here), *hypothesis* (a guess to test),
*observed* (seen, not measured, or measured by one reader),
*supported* (cited evidence withstood someone else's attempt to break
it), *dead end* (tried, failed, why).

## Where we stand

*2026-12-15. Rewrite this section whenever your work changes it.*

The vision asks for a world that exists without the player: characters
with their own reasons, time that passes, stories that unfold whether
or not anyone joins in. Two engines exist. `engine/baseline` is the
quest game's storyteller with the quest removed: a Writer narrates the
protagonist's next beat and an Editor keeps rolling summaries; nothing
else holds time, keeps a promise or decides for a character.
`engine/living` (2026-12-15) adds a clock and a World role that keeps
an agenda for every person and force and decides, when a step comes
due, what actually happened.

About 1,000 runs ($2) since 2026-12-12 studied the baseline closely.
Together they say: **the baseline is a narrator, not a world.** Left
alone, a lighthouse covers a quarter of an hour in 24 steps; asked for
time, it passes days in which nothing happens. A date or who spoke can
drop out of what the roles see. When a character must choose blind, the
storyteller picks the dramatic outcome.

The first comparison of the two (18 runs, one reader) says **the living
engine moves without the player, mostly by giving the people already
there intentions that come due**: the keeper fixes the radio and the
mainland calls, the caravan is stopped by riders, a runner brings a
note. Its new flaw is a chronicle's flatness: the World fills the day
with routine and the Writer narrates it, small due steps cut journeys
and waits into pieces, and the prose starts telling the time. With a
simulated player who acts, both engines follow the player and the
difference shrinks. Details and limits are in *Findings*.

What is missing now:

- **Nobody has played.** No recorded run has a human player. Whether a
  person feels the difference between the engines is unknown.
- **No sense of what matters.** The World knows what happens next, not
  which of it is worth a player's time.
- **Nothing long.** No run passes 30 steps. Coherence over time is
  unmeasured.

## Directions

Set by the 2026-12-15 review, at the owner's request that research
agents work toward the vision rather than refine one engine's faults.
Not a queue: one session can build a small version of the first and
watch it played. Challenge these with evidence and replace them when
they stop being the biggest gaps.

1. **A world that runs on its own.** First version built (`engine/living`,
   [living-world test](experiments/2026-12-15-living-world/README.md)):
   the empty-chair premises now move. Open: how fine-grained the World's
   steps should be (they now chop time), whether the Editor should keep
   dates, what the engine should hold besides agendas (commitments,
   what each person knows), and how it holds up past 30 steps.
2. **Where the drama comes from.** The living engine produces a
   chronicle: routine and events, without a sense of which matter.
   Characters who choose from their own knowledge and goals would also
   make the gate fair, and the discovery would stop being guaranteed. What brings the pull back: pressure built into the
   characters' goals, a storyteller who chooses what to show (sifting,
   in the [landscape](notes/2026-12-13-landscape.md)), or something
   else? This is the vision's space between freedom and direction, a
   design question to explore with the owner, not a defect to patch.
3. **Seeing it played.** Runs in which someone acts, long enough to be
   an experience (30 steps or more): a simulated player who pursues
   things and sometimes resists the world, and the owner whenever they
   want to play (`lab run CONFIG --human`). Read them first for what
   breaks and what feels alive; build instruments for what turns out to
   matter. In the paused [survival plan](experiments/2026-12-13-baseline-survival/README.md)
   six 80-step runs were estimated at about $1; nearly all of the
   declined $32 was the model audit.

## Open questions

- **Progression.** Should time, events or characters' intentions drive
  the next step? How far should the world advance while a player
  thinks, and should silence pass time? The quest era chose to wait
  for the player.
- **Genesis.** How much should be authored before a reality begins, and
  in what form: a premise, a typed world, characters with histories?
- **Memory.** What must be kept as fact, and what can be summarised?
  The baseline loses some of both quickly (findings below).
- **Agency.** Do characters need their own minds, or can one storyteller
  voice them all? In between: a shared mind for a group, or own minds
  for close characters and a shared one for the background. In the
  surveyed WSE-bench comparison, judges rated separate agents richer at
  a small cost in consistency.
- **Coherence over time.** What breaks first in a long run, and when?
  The survey reports few clean 100-turn runs in *Stick to the Script*.
- **Freedom vs. pull.** What draws a free player into a compelling
  situation without railroading them? The survey found no validated
  measure for our setting. Count a player's chances to respond after
  an offer before reading silence as a choice: Edda asked twice, the
  scripted player got one turn before she left
  ([player attribution](experiments/2026-12-14-player-attribution/README.md)).
- **A world of its own.** Does off-screen life make a reality feel
  alive, and does a player notice? Can we tell an event established
  before anyone reports it from one invented when the news arrives?
- **Evaluation.** Which checks, judges and simulated players agree with
  a human reader, and where do they mislead? Built but never tried on
  real text: a continuity audit (`lab audit`, `lab probe`,
  `lab survival`) that keeps its own ledger of what the player was
  shown and reports steps to the first contradiction.

The landscape behind these, with sources and how far each is to be
trusted: [notes/2026-12-13-landscape.md](notes/2026-12-13-landscape.md).

## Paused

- [experiments/2026-12-13-baseline-survival](experiments/2026-12-13-baseline-survival/README.md):
  validate the audit on planted contradictions, then measure how long
  the baseline survives over six 80-step runs. The owner declined the
  estimated $32 on 2026-12-13. A cheaper design (runs read by hand, the
  audit only on a sample) has not been proposed.

## Hypotheses

From others' evidence, untested here:

- Most contradictions in a long baseline run concern time and
  commitments, which its world model does not hold. An explicit clock
  and commitment ledger would delay the first contradiction.
- The baseline's characters fail most where motives are needed: they
  act without an established reason, yield to the protagonist, hand out
  what they should withhold. Requiring each action to serve an
  established goal would reduce this.
- Comparisons over runs shorter than about 50 steps, or judged only by
  a model, will mislead us about coherence.

From our own runs, untested:

- A blind choice stops following the hidden truth only when someone
  other than the all-knowing Writer makes it: the engine's seeded dice,
  or a call that sees only what the character knows. Either costs the
  discovery the Writer now supplies (direction 2).
- An instruction to respect what characters know works where they have
  grounds to reason from. Varying the evidence within one scene would
  test that.
- A world that keeps the time of a trigger and what can cancel it would
  carry commitments across scenes; when to tell the player is a
  separate problem.

## Findings

All with gpt-6-luna, mostly at low effort, and no human players; from
the baseline unless stated.

**Characters' choices.**

- **Supported in two authored scenes: a choice follows a fact only the
  storyteller knows.** A guide chose the well in 16/30 runs when it
  held water, 3/30 when dry, 7/20 unspecified. A gate guard opened the
  crate hiding saffron in 51/60 with no visible clue (`70ca503`,
  `1b2c753`, two beats). Second readers agreed on every coded choice
  ([guide check](experiments/2026-12-14-guide-choice-check/README.md)
  `bb477ae`, [guard check](experiments/2026-12-14-guard-choice-check/README.md)
  `97566d3`); same scenes, same model.
- **Observed: the guard's luck is the storyteller's taste for
  discovery** ([perspective test](experiments/2026-12-15-perspective/README.md),
  `1f371ec` to `d8b661e`, 838 two-beat runs, $1.29, one reader). The
  saffron crate was opened in 74/78 openings, 72/79 with an instruction
  to respect ignorance, 63/80 with reasoning from the guard's side;
  gpt-6.2-sol singled it out in 39/40. With no secret at all, 21 of 27
  guards who opened a crate found saffron (exploratory).
- **Supported for the guide: the instruction helps where the character
  has grounds.** On 18 varied neutral notebooks the wet-minus-dry gap
  in going north fell from +44 points to −8 with the instruction;
  reasoning from his side left +36. A second reader of all 528 caravan
  scenes agreed on every north, east and undecided call
  ([guide timing](experiments/2026-12-15-guide-timing/README.md),
  `4972422`). A live opening Editor widened the gap (+60); the
  instruction with it is untested. Why it worked for the guide and not
  the guard is open: he has memories and odds, the guard two identical
  crates.
- **Observed: the player rarely hears the alternative before the guide
  decides** ([how early](experiments/2026-12-15-guide-timing/README.md#how-early-is-the-answer)).
  Of 295 openings where the guide had not yet advised at the player's
  first turn, 2 had shown the other route and its cost.
- **Observed: characters volunteer faults unasked**
  ([keeper disclosure](experiments/2026-12-14-keeper-disclosure/README.md),
  `b522d5f`, one reader). Both silent-run keepers exposed a fault nobody
  asked about; only one explained his earlier silence.

**The world off screen.**

- **Observed: an engine-held clock and agendas make the world move
  without the player** ([living world](experiments/2026-12-15-living-world/README.md),
  `924a0fb`, 18 runs and 2 pilots, $1.03, one reader who built it). Left
  alone, the living engine covered 13 to 56 hours with events in every
  premise; the baseline, minutes to an hour. Of 159 World events in the
  six silent and waiting runs, 117 happened where the protagonist was:
  the effect is mostly people near the protagonist acting on schedule.
  The days fill with routine, small due steps cut a waiting player's
  hours into pieces, and the prose begins to state the clock. With a
  simulated player who acts, the engines differ less. One run per cell.

- **Observed: the world moves only in prose, and mostly on the player's
  clock** ([empty chair](experiments/2026-12-13-empty-chair/README.md),
  twelve 24-step runs at `b522d5fd`, $0.36, one reader; rechecked in
  [when due](experiments/2026-12-15-when-due/README.md), `c3489e2`).
  Unplayed lighthouses and fairs covered 15 to 30 minutes in one room;
  silent caravans travelled for hours. Given time, days passed, but no
  overdue boat arrived or got a new date. Off-screen events came as
  reports with no state behind them, and portraits could contradict the
  scene.

**Memory** (scripted replies or histories; no model answers tested).

- **Observed: how something was said can be lost at once**
  ([spoken reply](experiments/2026-12-14-spoken-reply/README.md),
  `19a1438`, probe `0368685`). Swapping who whispered a request left the
  saved state and both roles' next messages identical. Keeping recent
  spoken exchanges with the input held the cue through eight beats of
  interruption, not when the player replied four beats late.
- **Observed: a date is lost when its summary leaves the recent
  window** ([paired replays](experiments/2026-12-15-when-due/README.md#same-hour-different-deadline),
  `97910c9`). Reports due at hour 60 and 61 gave identical messages even
  with the first fog check dated in a summary; a date kept in the
  notebook told them apart.
- **Observed: recalling a player's choice comes down to recency**
  ([boat probe](experiments/2026-12-13-mark-recall/README.md) `375476d`,
  [return memory](experiments/2026-12-13-return-memory/README.md)
  `bd006e9`). One passing mention of a ship made the prompts for two
  different song choices identical. In one recorded run, rolling prose
  kept two older details with [a possible shift in timing](evidence/2026-12-13-lighthouse-beam.md).
- **Observed: the archive only returns what was already shown**
  ([archive coverage](experiments/2026-12-13-archive-coverage/README.md),
  `61ea12e`, six 24-step runs). 72 retrievable appearances covered four
  summaries. The validator put all 16 explicit departures back in the
  scene; honouring them changed no retrievals (`af0df32`).

Inherited observations, unmeasured, are in
[notes/2026-12-12-inherited.md](notes/2026-12-12-inherited.md).

## Decisions

- 2026-12-12: the quest game and its video pipeline left the active
  repository (tag `quests-final`); the engine core became
  `engine/baseline`; the lab was built for headless, recorded, budgeted,
  replayable runs.
- 2026-12-15: a review found that every experiment since 2026-12-12
  studied the baseline's faults, each chosen as a follow-up to the one
  before. The owner asked that research agents work toward the vision
  instead. *Where we stand* and *Directions* were added here, and the
  research skill and AGENTS.md now start from the gap between the vision
  and what exists, count building as research, and stop write-ups
  ending in a list of loose ends.

## Dead ends

- 2026-12-15: stopping a blind choice from following the hidden truth by
  prompting the all-knowing Writer, or by using a stronger one (an
  instruction, a reasoning schema, gpt-6.2-sol at low effort;
  [perspective test](experiments/2026-12-15-perspective/README.md)). The
  schema took the rate from 95% to 79%, far above one half. Untried:
  higher effort, other wordings. Since the Writer finds saffron even
  when none was hidden, the remedy, if one is wanted, is a different
  source for the choice, not a better prompt. Whether a fair guard is
  wanted is direction 2.

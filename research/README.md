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

*2026-12-16. Rewrite this section whenever your work changes it.*

The vision asks for a world that keeps moving when the player leaves,
and that moves differently because they were there.

**The storyteller.** In `engine/baseline` a Writer narrates the next
beat and an Editor keeps rolling summaries. About 1,000 runs ($2)
since 2026-12-12 showed how much depends on the narrator. A lighthouse
left alone covers a quarter of an hour in 24 steps. Asked for time, it
passes days with little to show for them. Dates and speakers drop out
of memory. Blind choices favour dramatic discoveries.

**A world that keeps time.** `engine/living` adds a clock and a World
that plans for people and forces and decides what happens when a step
comes due. In the first comparison (18 runs, one reader), the keeper
fixes the radio, the mainland calls, riders stop the caravan. Much of
the movement comes from people already on the scene and much of the
day fills with routine. When a simulated player takes the initiative,
both engines follow and the difference shrinks.

**Leaving something in another person's hands.** In living a scout
can go off and find water while the player works with the caravan.
But it can take hours for the World to reconsider his plans.
`engine/relay` lets a decision in the scene change an agenda straight
away. In one play a clerk left a tally on a desk while the player
negotiated elsewhere. The player returned, asked and used it. In
another situation both engines delivered the same requested drawing
by the time anyone looked. No general advantage established.

**When interests collide.** In [Crossing](experiments/2026-12-16-crossing/README.md)
three workers share one ferry. Changing whom Kit promised to help
reversed which cargo led while the clerk was away in all nine pairs,
including when one model decided for everyone. A rule that knows only
each favourite cargo and what's aboard predicts 249 of 270 moves.
Yet Ada once unloaded her own side's apples and sent tiles for a rival
who had fixed her roof. Changing an old kindness alone gave a weaker
signal that didn't hold up in [one repeated scene](experiments/2026-12-16-crossing/records.md#same-past-at-watch-8).
Everyone used the same boat rules. Even a World allowed to add freight
only introduced news. One model, one reader, a scripted clerk.

**Where the drama comes from.** `engine/director` adds two switches to
living: *fronts* (the World plans escalating dangers, secrets that
press, people who want something from the protagonist) and a
*Director* that reads the whole story and cuts or sends someone to the
protagonist. In 24 runs of 40 steps (one reader, a model judge), both
together read best and plain living worst. Fronts
helped a curious player most; the Director helped a passive one. But
the Director's model judgement added nothing: it never chose to send
anyone itself, and what helped was a timer and cuts over sleep. In
every arm about half of what concerned the protagonist reached the
player; the best secrets stayed buried.

**Secrets with someone who wants them out.** `engine/holders` keeps
fronts, drops the Director, and has the World name once, at the start,
the secrets that matter, each with a teller who has a reason and a
cost. A timer sends a teller when nobody has come for five steps. In 12
runs (one reader) 0.80 of what concerned the protagonist reached the
player, against 0.60, even a player who never went looking. But the
secrets came by recital: the teller walks in and states the truth. The
reveals that read as drama met a moment that made silence cost
something. Without the Director's cuts, runs were slower and flatter.

**Whose decision?** A bailiff twice refused to leave her desk to
witness the return of a charter. In another play the World handed a merchant's
agenda to the player character and the Writer had her order grain
barges held back. [Reading the full scenes](experiments/2026-12-16-refusal/README.md)
changes the earlier conclusion that players stayed free throughout.

What is missing now:

- **Nobody has played.** No recorded run has a human player. Whether a
  person feels the difference between the engines is unknown.
- **What matters arrives as information, not drama.** A ledger fixed at
  the start (who holds which secret and why they'd tell) gets the
  stakes to the player; a model judging each step did not. Nothing yet
  builds the situation in which a secret has to come out, so tellers
  recite.
- **Little long play.** We've followed a few simulated players to
  48–56 steps. Coherence over sustained play is unmeasured.

## Directions

Set by the 2026-12-15 review, at the owner's request that research
agents work toward the vision rather than refine one engine's faults.
Not a queue: one session can build a small version of the first and
watch it played. Challenge these with evidence and replace them when
they stop being the biggest gaps.

1. **A world that runs on its own.** [Living](experiments/2026-12-15-living-world/README.md)
   gives people plans. [Relay](experiments/2026-12-15-in-their-hands/README.md)
   lets the scene change them. [Crossing](experiments/2026-12-16-crossing/README.md)
   makes one person's action change another's options. Try a bargain
   that costs someone something to keep. Hold the material situation
   fixed and change who previously helped or refused. Does the next
   decision change, and can a returning player tell why? A repeated
   fight over a shared resource can look alive with almost no memory.
2. **Where the drama comes from.** First answer in the
   [director test](experiments/2026-12-15-director/README.md): pressure
   in the World's plans (fronts) plus a timer that sends someone with a
   stake to the protagonist, not a model curating. Second answer in
   the [holders test](experiments/2026-12-16-holders/README.md): a
   ledger of secrets whose holders want them out gets the stakes to the
   player, but by recital. Next: press situations, not tellers. Bring
   about the moment in which a secret bears on someone's decision (asked
   to trust, about to be found out, out of water) and let telling be
   what they do in it. Keep the secret's sentence out of anything the
   Writer stages. Skip waits as well as sleep, as the Director's cuts
   did. Check both what happens after a refusal and who makes
   consequential choices before the player gets a say. Read whole
   beats for this. A clipped scene can hide the decisive line.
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
- A consequence left in the world for someone else to act on will
  outlast one held only in a recent report. A clerk's written count
  and an older summary already disagreed on the first return.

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

**Where the drama comes from.**

- **Observed: fronts and a code-timed press add pull; a model's
  judgement of what matters does not**
  ([director test](experiments/2026-12-15-director/README.md),
  `c428b68`, 24 runs of 40 steps, $3.61 with three pilots and the judge;
  one reader who built it, blinded; one run per cell). Turns the player
  did not start: plain 16, fronts 21, Director 27, both 28. Mean rank
  by my blinded reading: both 5.2, fronts 6.5, Director 6.5, plain 7.8;
  the judge's "keep playing" agreed (both 10–2, plain 2–8). Over three
  pilots and 24 runs the Director model never chose a press; every one
  of 35 was the timer's. Its readings followed activity. It cost
  coherence (judge 3–8 against director-off). Stakes reached were
  about half in every arm.
- **Observed: a ledger of secrets with tellers who want them out gets
  the stakes to the player, by recital**
  ([holders test](experiments/2026-12-16-holders/README.md), `1697894`,
  12 runs of 40 steps against the director test's 6 `both` runs, $1.65
  with two pilots and the judge; one reader who built it, partly blind:
  I recognised the `both` runs). Truths about the protagonist reached:
  0.80 against 0.60, homebody 0.79 against 0.51. All 24 secrets brought
  unasked followed a timer press, and 12 read as convenient. The pressed
  step carries the secret's sentence and the Writer stages it. Fewer
  turns (2.8 a run against 4.5) and longer flat stretches without the
  Director's cuts. Judge "keep playing" 2–2; the player's choices shaped
  less in holders (3–7). No forcing seen, but read mostly in clipped
  beats (see the next finding).
- **Observed once, the Writer gave the player a merchant’s decision**
  ([after a refusal](experiments/2026-12-16-refusal/README.md),
  `20261215-215129-director-homebody-fair-fronts`, `54e7965`, one
  reader). At 12 only the actor ID changed. At 21 the player mentioned
  a stock check and the Writer added the merchant's order. The foreman
  was still holding barges at 32. Only this play in 24 matched the
  actor check. In free replay, `world_ownership: restore` (`9e7eeaa`)
  put the merchant back in the Writer's prompt. Effect on play unknown.

**The world off screen.**

- **Observed in four shared histories.** A job can change what happens
  before anyone asks about it ([in their hands](experiments/2026-12-15-in-their-hands/README.md),
  `cc5103f`, [records](evidence/2026-12-15-in-their-hands.md#six-comparisons-after-the-pilot)
  `a8a5aaf`, six pairs and a pilot, $0.85, one reader who built relay).
  Adding a time for a count was the only change in the next World
  prompt. In that play the tally was ready before the player asked.
  Without it the count was still open after two checks. Both engines
  recorded a scout's private discovery, a chalk drawing when requested
  and no drawing after cancellation. In one cancellation the Writer
  blocked five attempts to reach the artist because someone else wanted
  an answer. In no pair did relay alone show a result before the player checked.
  Replies after the fork vary even on identical prompts.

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
  A [clock check](experiments/2026-12-15-in-their-hands/clock.md)
  found an appeal at eleven shown twice. The engine capped elapsed
  time after the Writer had already shown the end of a long wait.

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

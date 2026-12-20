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

*2026-12-20. Rewrite this section whenever your work changes it.*

The vision asks for a world that keeps moving when the player leaves,
and that moves differently because they were there.

**The main direction since 2026-12-16 is a small town of agents.** The
owner decided to start from Stanford's Generative Agents (Park et al.
2023): a few characters, each their own agent with a memory stream,
daily plans and reflection, walking a tile map and meeting by chance,
with no player. Their code is imported unchanged in
`engine/generative_agents` and runs headless through `lab/ga`
(recorded, priced, capped). The owner's path from here (*Directions*):
replicate their town faithfully, keep benchmarks beside it, refine it,
then bring in narrative, then a player.

**There is now a small town to build on**
([experiment](experiments/2026-12-19-small-town/README.md),
`n12-final-a.yaml`): twelve of their people, a game day in about an hour
for about $1, where the 25-person town took 17.8 hours and $3.58. It gives
the paper's kind of result (the party known by 7 or 8 of 12, about 70 % of pairs
knowing each other at the end; paper 13 of 25 and 74 %), and
`python -m lab.ga.bench RUN...` reports it beside the paper's numbers.
What we know of it, two runs per variant and one reader:

- Faults in their code are fixed: memories recalled without dates, the same
  event stored again and again, habits that never reached the planner, each
  day planned from the first day's list.
- Conversations still start by a fail-safe that always says yes. Asked in
  earnest, the model nearly always declines and the town falls silent, so why
  two people talk has yet to be designed.
- Object states are still two thirds of memory, though there is a third as
  much of it.
- Two runs of the same town differ more in how far news goes (3 and 9 of 12
  name the candidate) than one variant from the next.

**Its people now have wants and secrets of their own**
([experiment](experiments/2026-12-20-wants/README.md), `inner:` in a config).
Each has a private sheet of what they want, hide and think of the others, may
refuse, dodge or leave, and keeps appointments as facts. Friction went from
none in 323 conversations to 10 to 18 %, and the mechanism does it: the same
facts as plain text changed nothing. Two clean two-day runs show that the town's
benchmarks hold with it.

**What makes them choose seems to be the world, not more inside their heads**
([experiment](experiments/2026-12-20-promises/README.md)). Promises and
decisions kept as facts did not make more follow from talks: Sam, who wants to
be mayor, and Jennifer, who is against it, put it off in five runs. Told that the
list of candidates closes on Tuesday at three, they decided that morning, the
news went round, and a third person ended up as the only candidate. One run.

The replication before it, with 3 and with 25 people:
[3 people](experiments/2026-12-16-generative-agents/README.md),
[25 people](experiments/2026-12-17-ga-parallel/README.md),
[how it works](notes/2026-12-16-generative-agents-engine.md).

**Before this** (paused, still in the repo and its experiments): a
storyteller engine (`engine/baseline`) and world engines built on it
(`living`, `relay`, `director`, `holders`; crossing in an experiment).
They showed that a World with a clock and plans keeps a place moving,
that pressure built into plans plus a timer brings drama better than a
model judging each step, and that secrets reach the player best when
someone wants them out, but by recital. Details in the findings below.

What is missing now:

- **Nobody has played.** No recorded run has a human player.
- **The world forces no choices.** People disagree and promise to wait. About
  half of their quarrels lead to a later talk that moves on, but little is
  settled without something from outside. Love stays unsaid.
- **What people say of their day is not tied to what they did.** One apologised for
  not going where the record shows they stood.
- **No cornerstone yet.** Their characters' fixed backstory (`learned`)
  is the nearest thing; nothing checks new beliefs against it.

## Directions

**The owner's path (2026-12-17).** Stages, each kept working before the
next:

1. **Replicate their world and setup**: the 25-person town for two game
   days, broadly matching the paper. Speed matters more than a perfect
   copy: the world must work and make sense, and tests must not take
   long. Then shrink to 10 to 15 persons as the well-researched starting
   point the later stages build on.
2. **Benchmarks kept alongside it**: the paper's measures (how far the
   party and the candidacy spread, who knows whom, who came to the party)
   and ours (memory, repetition, cost, wall time), rerun after every
   change.
3. **Refine their engine** where it is broken or wasteful (the
   conversation fail-safe, object states as memory, news that never
   becomes plans), without losing those benchmarks.
4. **Narrative in an ordinary town**: what gives this world stories (the
   vision's drama, cornerstones, changing a character and watching).
5. **Benchmarks for narrative and creativity**, kept beside the ones
   that check the world works and makes sense.
6. **Make it very good.**
7. **A player in the world**: how they change the town and its stories.
8. On toward the vision.

Where we are on it (set 2026-12-19; challenge with evidence):

1. **Stages 1 and 2 are done** as far as the next one needs: a 12-person town
   that runs in hours, and one command for the benchmarks.
2. **Stage 3 has had its plain faults fixed.** Left, and a change of design,
   so the owner's call: whether object states should be memories at all.
3. **Stage 4 has begun.** Tensions survive a conversation, and with a deadline
   one was settled. Next, in this order: tie what people say of their day to what they did;
   give things that matter a state in the world (a list with names on it); then a
   town with several events that close, run out or happen once, run without and
   with them on more than one seed, to see whether the deadline did it. *The owner is
   taking a break here (2026-12-20); new paid runs need a new budget.*
4. **Stage 5 has a first instrument**, `python -m lab.ga.story`: friction,
   refusals, secrets told, turns, and with `--follow` what comes of a talk
   later. Friction is not quality; read the lines.

**A possible direction: coincidence** (the owner's idea, 2026-12-20; nothing
built or tested). Much of what people tell of their lives turns on chance: the
right person walks in at the wrong moment. In a town where everyone follows
their own day, such crossings can really happen instead of being written, so:
does the town already have them, do its people notice and make something of
them, and should the world ever nudge one along without it feeling arranged?
A first glimpse, unplanned: Maria's passing remark met the closing of the list
and made her the only candidate for mayor.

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

- 2026-12-16: the directions set on 2026-12-15 (a world that runs on its
  own through the World engines, where the drama comes from, seeing it
  played) gave way to the small town of agents. Their engines and
  experiments stay; the last *Where we stand* that covered them is in
  `research/README.md` at commit 3c8343a.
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

**Generative Agents' town** ([experiment](experiments/2026-12-16-generative-agents/README.md),
gpt-6-luna at effort none, their code with our harness).

- **Supported by their code, any model: conversations start by a
  fail-safe.** `run_gpt_prompt_decide_to_talk` asks for step-by-step
  reasoning in 20 tokens and parses a label its template spells
  differently, so every start is the fail-safe *yes* (all 5 in run
  `20261216-222339-ga-n3-day`). With the model's answer counting
  (variant `answer_decisions`, `20261217-010349-ga-n3-day-decisions`)
  it said no 32 of 33 times and the day had one conversation.
- **Observed: an invitation brings a guest only with a time and place.**
  Seed 0 day 2 (`20261217-005813-ga-n3-day2`): no guest; Klaus waited
  for details nobody gave. Seed 1 (`20261217-042151-ga-n3-seed1-day2`):
  told "5 to 7", Klaus was at the party at 5:10. One run each.
- **Observed: memory and reflection are mostly furniture and
  restatement.** Object states are 72 to 77 % of memory in our days (58
  to 68 % in their saved day), 42 % of calls and 77 to 84 % of the
  importance that triggers reflection; 45 to 65 % of thoughts are within
  cosine 0.9 of an earlier one (theirs 69 to 78 %).

- **Observed: a tension needs a mechanism, not only a description**
  ([wants](experiments/2026-12-20-wants/README.md), one reader who built it).
  27 talks per arm from one saved town: friction in 1 with their code, 0 with the
  facts added as text, 13 with private sheets and leave to refuse. In the
  town: 24 of 137, 12 of 74 and 8 of 56 conversations, against 0 of 323;
  10 to 15 % in five whole runs after the schedule fix.
- **Observed: promises kept as facts changed little, a deadline did**
  ([promises](experiments/2026-12-20-promises/README.md), one reader who built it).
  Talks that move on from an earlier one: 26 and 41 % with sheets only, 29
  and 32 % with promises. With a deadline known to all, 46 % and the first
  decision between Sam and Jennifer in six runs (`20261220-113922-ga-n12-deadline-a`,
  one run).
- **Corrected 2026-12-20: "quarrels seldom lead anywhere".** That rested on a
  label for turns. Asked what follows, about half of the talks with friction led to a later
  one that moved (same experiment).
- **Observed: their planner loses hours after a conversation** (same
  experiment; fixed in `719c36f`). 262 to 522 minutes in the two-day runs of 2026-12-19,
  so some of what those runs show of meetings rests on shortened days.
- **Observed: the place in the day's plan decides who reaches the party**
  ([small town](experiments/2026-12-19-small-town/README.md), seven runs of 12
  people, one reader). Plans naming the cafe: 15 of 19 went there. Plans
  without it: 1 of 9, and 7 held the party elsewhere. Replanning with a fresh
  list for the day, the cause I guessed first, changed nothing (17 of 19 both
  ways).
- **Observed: without dates they do not know what is over.** The same saved
  25-person town, asked again with dates on its memories: 9 of 10 say the
  party has been, from 4 (`20261219-170421`, `20261219-171201`). New 12-person
  runs: 18 of 22, from 5 of 15.
- **Observed: the paper's one-shot interview is unsteady.** The same saved
  town gave 11, then 7 of 25 who know of the party. We ask three times and
  take the majority.
- **Observed: who meets limits who knows whom.** In the 25-person town 96 of
  300 pairs were ever awake in one room, and 94 talked.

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

- 2026-12-16: the owner made Generative Agents the project's main
  direction: replicate it faithfully (their code, town and characters),
  understand it, then build our own small town whose characters rest on
  cornerstones. Keep tiles; characters reason about places. Budget $15
  (ledger `generative-agents`), raised to $25 on 2026-12-17 and in steps to $39.5 by 2026-12-20 ($38.27 spent). The earlier directions are
  paused.
- 2026-12-17: the 25-person two-day run was stopped on day 1 at the
  owner's word: sequential calls made it about three days of wall time.
- 2026-12-17: the owner asked to keep their design but fix outright what
  plainly does not work in their code, rather than preserve it.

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

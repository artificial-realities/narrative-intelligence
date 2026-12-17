# Replicating Generative Agents

*Started 2026-12-16. Owner's decision that day: build on Generative
Agents (Park et al. 2023) as the project's new starting point, replicate
it faithfully, understand it, and use what we learn for our own engines.
Budget $15 in ledger `generative-agents`.*

## Question

Does their engine, run headless with today's small models, behave as
their saved run and their paper say it does? Where it breaks, why? And
what in it is worth keeping for a world that lives on its own?

## What was done

- Their code imported unchanged (6d2ca28), then changed in small
  commits: no key in code, no selenium; every model call through
  `lab/ga/ga_hook.py` (recorded, priced, capped); a headless runner
  (`python -m lab.ga.run CONFIG`); their history file loaded after 3
  steps as their saved day did. A viewer (`lab.ga.view`), measures
  (`lab.ga.analyze`) and the paper's interview (`lab.ga.interview`).
- Models: gpt-6-luna at effort none for both their completion calls
  (text-davinci-002/003, shut down) and their chat calls (gpt-3.5-turbo,
  shut down); text-embedding-3-small for embeddings. Why and prices in
  the configs. Their completion prompts are continued by a chat model
  with an instruction, chosen from a probe of six prompts (in
  `n3-hour.yaml`); stop sequences are applied to the reply.

## Plan and predictions (written before the first full day)

1. One game day of the 3-person town (`n3-day.yaml`), compared with
   their saved day `July1_the_ville_isabella_maria_klaus-step-3-20`.
   Predictions: cost under $1; Klaus and Maria hear of the party by
   evening (both did in theirs); most memory is object states, as in
   theirs (58-68%); reflections repeat as much as theirs (Isabella:
   83 of 138 thoughts exact repeats); our model is better at following
   their formats, so fewer silent fail-safes than their code met, but
   the decide-to-talk prompt will still fail into its default *yes*
   (20 tokens for step-by-step reasoning, and its parser looks for a
   different label than the prompt shows).
2. Then, if the day costs what is predicted: the 25-person town for two
   game days, as in the paper, interviewed at the end with its
   questions. Paper (7.1.2): the party reached 13 of 25 agents, the
   candidacy 8 of 25, network density 0.167 to 0.74, 5 of 12 invited
   came. Prediction: the party spreads to fewer than 13, because our
   model is more literal about schedules, and the candidacy spreads
   less than the party.
3. With what is left: repeated 3-person days for variance; ablations;
   reading prompts and replies.

## What we found

Runs (all in `runs/`, ledger `generative-agents`): their saved day
`ga-reference/July1_the_ville_isabella_maria_klaus-step-3-20`; our day
`20261216-222339-ga-n3-day` (seed 0) and `20261216-225637-ga-n3-day-seed1`;
seed 0 continued through the party day `20261217-005813-ga-n3-day2`; the
variant where decisions count `20261217-010349-ga-n3-day-decisions`.
Measures: `python -m lab.ga.analyze RUN`; interviews in runs named
`*-ga-interview`.

**It runs, cheaply.** A 3-person day is 7,400 to 9,400 calls, $0.28 to
$0.36 and 2.5 to 4 hours (calls are sequential, 1 to 3 s each). Our
model follows their formats well enough: every day finished; about 60
replies a day still fail their checks five times and a fail-safe is used
silently, most often for the reflection insights (their 150-token limit
cuts our model's longer insights) and for event triples.

**Compared with their saved day (3-person town, day 1):**

| | theirs | ours, seed 0 | ours, seed 1 |
|---|---|---|---|
| conversations | 8 | 5 | 4 |
| party known at the end (interview) | 3 of 3 | 3 of 3 | 3 of 3 (all with time and place) |
| memory that is object states (Isabella, Klaus, Maria) | 68, 58, 60 % | 77, 74, 72 % | 76, 74, 75 % |
| thoughts within cosine 0.9 of an earlier one | 78, 69, 72 % | 45, 65, 65 % | 54, 55, 61 % |
| exact repeats among thoughts | 83, 55, 57 | 10, 12, 11 | 31, 19, 12 |
| Isabella calls herself a regular, an employee | 22, 14 times | 0, 0 (1 "customer") | 0, 0 (1 "customer") |
| steps in someone else's home | 31 (Isabella in Giorgio Rossi's apartment) | 0 | 0 |

The broad behaviour matches: sensible routines (Isabella runs the cafe,
Klaus writes in the library, Maria studies), the party spreads to both
others within the day, conversations are polite and agreeable. Ours
paraphrases where theirs repeats verbatim, and keeps Isabella an owner.
(Their run's thoughts were re-embedded with our embedding model for the
comparison.)

**Who talks to whom is not decided by anyone.** Their check for "would
X start a conversation with Y?" can never pass (20 tokens for
step-by-step reasoning, and it looks for a label the prompt spells
differently), so its fail-safe *yes* starts every conversation; this
holds for their code with any model. When the model's answer counts
(variant, same seed), it says no 32 times of 33 ("there is no
indication that she intends to..."), the day has one conversation
instead of five, Isabella invites Maria, and Klaus never hears of the
party. Neither is judgement: one is proximity plus a 2-hour cooldown,
the other a literal reading of a prompt that gives no motive.

**Reflection mostly restates.** Our characters reflected 6 to 17 times
a day (theirs 6 to 9; Isabella most, as she sees most objects change),
not the paper's two or three, because object states (*desk is being
used*) count toward the trigger: they supply 77 to 84 % of the
importance that sets it off (theirs 45 to 59 %). Half to two thirds of the thoughts
are paraphrases of earlier ones (*Klaus has romantic feelings for
Maria*, ten ways). Object states leak into insight: *The library table
is consistently occupied across all 30 observations.* 42 % of all calls
rate the importance of such states.

**The party itself (seed 0, day 2): nobody comes.** Isabella hosts from
5 to 7. Klaus eats dinner at the cafe at 5:15 and goes back to the
library: he had said "maybe we can catch up at Isabella's party tonight,
if the time and place get confirmed", and no one confirmed them. Maria
helps set up, sorting the same banners by colour in three separate
conversations, then leaves to stream games from *Isabella's apartment*,
where she stays for the evening, eating from Isabella's fridge (one bad
choice of place, then their rule "stay in the current area if the
activity can be done there" keeps her there). TODO: seed 1, where Klaus
was told the time and place.

TODO: seed 2; the 25-person town.

## What it changes

To fill in.

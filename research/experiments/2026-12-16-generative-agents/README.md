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

To fill in.

## What it changes

To fill in.

# Wants, secrets and kept appointments

*Started 2026-12-19 in the evening. Ledger `generative-agents`; the owner gave $4
for this (cap $30).*

## Question

The 12-person town has tensions in its characters' files, and in 696
conversations none of them surfaced ([small town](../2026-12-19-small-town/README.md)).
If each person keeps a private sheet of what they want, hide and think of the
others, apart from the agreeable summary that is rewritten every night, do those
tensions survive talk and lead to something?

## What is added

`persona/cognitive_modules/inner.py`, on with `inner:` in a config; without it
their code is as it was.

- **A sheet** ([inner.yaml](inner.yaml)): wants, hides, how one stands with whom.
  Each line rests on a line of their own files.
- **Talk** sees the speaker's sheet, never the other's, and says that one need
  not agree, answer or tell the truth.
- **After a talk** the sheet changes only where the talk gave a reason.
- **Appointments are facts** (who, when, where), agreed in talk or set by
  oneself in the morning to look someone up. They enter the day's schedule at
  once, happen at their place, and who does not turn up is remembered.

## Predictions (before the first run)

Two runs of two days, seeds 0 and 1, against the seven without sheets.

1. Friction (objecting, refusing, snapping, evading) in 10 to 30 % of
   conversations, 0 before.
2. In each run at least two of the six tensions reach the person they concern:
   Klaus and Maria, Tom and Jane, Tom and Sam, Jennifer and Sam, Mei and Eddy,
   John and Tom.
3. Most agreed appointments are kept by both.
4. The old benchmarks stay within the spread of the earlier runs.

What would count against it: everyone quarrels; every secret is out on day 1;
the same scene again and again.

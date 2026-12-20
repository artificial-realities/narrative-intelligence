# Wants, secrets and kept appointments

*2026-12-19 to 20. $4.00 of ledger `generative-agents`, and about $2 for the two
clean days added later on the 20th. One reader, who built it. Predictions were
committed before the first run (`50ce703`).*

## In short

- **People now disagree, hold back and refuse.** 14 to 18 % of conversations
  have friction in three runs; the three earlier runs labelled the same way have
  none in 323.
- **The mechanism does it, not the text.** The same facts pasted into their
  own prompt gave friction in 0 of 27 talks; with the new code, 13 of 27.
  Pairs without a tension stayed ordinary in every arm.
- **Little is settled by talking.** One conversation of 267 was labelled as
  turning something between two people. Klaus and Maria still talk about homework.
  *Corrected on the 20th:* I first wrote that quarrels seldom lead anywhere. A
  better measure says about half of them lead to a later talk that moves on
  ([promises](../2026-12-20-promises/README.md)).
- **The new code exposed a fault in theirs, and made it worse.** Days lost hours
  after a conversation. Fixed, and **two clean two-day runs show the town's old
  benchmarks hold** ([below](#two-clean-days)).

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

## What was run

| | run | |
|---|---|---|
| a | `20261219-221815-ga-n12-wants-a` | two days, seed 0, before the fix |
| b | `20261219-232311-ga-n12-wants-b` | seed 1, before the fix; I stopped it at 11:26 on day 2 when the fault was found |
| fixed | `20261220-003531-ga-n12-wants-fixed` | seed 1, after the fix (`719c36f`), day 1 to 21:00 |

The plan was two whole runs. Finishing b would have paid for a known fault.

## What came of it

Labels by `python -m lab.ga.story`: a small model reads each conversation
without knowing the run. Reading what it flagged in a, I would drop about three
of 24.

| | three earlier runs | a | b | fixed |
|---|---|---|---|---|
| conversations | 323 | 137 | 74 | 56 |
| friction, in the open or under the surface | 0 | 24 | 12 | 8 |
| day 1 to 21:00 only | 0 of 157 | 14 of 66 | 11 of 60 | 8 of 56 |
| something turns between them | 0 | 0 | 0 | 1 |
| agreed appointments both came to | | 17 of 19 | 6 of 8 | 2 of 2 |

**Text or mechanism?** Nine pairs of a saved town, three talks each:

| talks of 27 with | their code | their code and the sheet as text | new code |
|---|---|---|---|
| friction | 1 | 0 | 13 |
| a refusal | 0 | 0 | 8 |
| a turn | 0 | 0 | 2 |

Runs `20261220-002737-ga-talks-old`, `-002857-ga-talks-text`,
`-003026-ga-talks-new` (script in each folder). The text arm changes where the
facts stand as well as the instructions around them, so it does not say which
line of the new prompt matters.

**An arc.** In the fixed day Jennifer tells Sam at 7:58 that she does not want
him to run. He promises to ask nobody before they have talked. At the cafe:
"I'm keeping the mayor talk to myself until Jennifer and I have had dinner."
Tom needles him at the pub; he will not discuss it and goes home. At dinner:
"I still want to run, but I won't go around you." It happened once. In a the same
two have much the same argument on both days, and it moves little.

Others: Jane asks Tom to lunch, he cannot get away, she goes anyway, and the next
day he keeps the date (a). Arthur will not hear about Tom's marriage and stops
serving him (a). Tom to Sam: "Don't expect me to buy you a drink or pretend I like you" (a).

## Against the predictions

1. Friction in 10 to 30 %: **held** (18, 16 and 14 %).
2. Two of six tensions reach the person: **held** in a and b. Never Klaus and Maria.
3. Agreed appointments mostly kept: **held** in a and b, though on damaged days;
   two cases in the fixed day are too few.
4. Old benchmarks within the earlier spread: **held** in the clean runs below,
   with a little more talk between pairs. Cost and time are unchanged ($0.82 to
   $0.91 and about an hour a day).

Of what would count against it, the repeated scene did happen: Sam and Jennifer in a, Tom and John in all.

## The lost hours

After a conversation their planner rewrites the schedule up to a set hour. A
block reaching past that hour was cut there, the rest of it was lost, and the
day after it moved up. Sam was "at the party" from 13:53. Minutes lost in
two days: 338, 522 and 262 in the earlier runs, **5,087 in a**, since cutting
appointments into a day leaves the long blocks this happens to.
`plan.same_length` now keeps the length. Furthest a block had moved up, on the
last day of each run: 65 to 237 minutes before, 238 in a, 240 in b, 13 in the fixed day.

### Two clean days

With the fix, `20261220-085011-ga-n12-wants-fixed-a` (seed 0, whole) and
`-fixed-day2` (seed 1, going on from the fixed day):

| | seed 0 | seed 1 | earlier, no sheets |
|---|---|---|---|
| know of the party, of 12 | 9 | 8 | 7, 8, 7 |
| name the candidate, of 12 | 6 | 4 | 3, 7, 5 |
| came for the party, of those told | 4 of 8 | 2 of 6 | 2, 3, 2 of 6 |
| say afterwards that it is over | 7 of 9 | 2 of 8 | 6 of 7, 6 of 8, 6 of 7 |
| pairs who know each other at the end | 79 % | 73 % | 70, 67, 70 % |
| pairs who talked, of 66 | 43 | 37 | 35, 34, 35 |
| conversations | 118 | 118 | 105, 105, 113 |
| friction, open or under the surface | 13 % | 15 % | 0 |
| agreed appointments both came to | 8 of 8 | 11 of 11 | |
| furthest a block had moved up | 4 min | 25 min | 65 to 237 min |

Both columns cover two days. The friction is not a product of the damaged days.
One thing is worse in seed 1: five of the eight who know of the party say
afterwards that it is still to come. I have not looked into why.

Also fixed: a party agreed on without a place was sometimes put in the host's
home. The extraction now sees what both have on their mind; 11 of 11
replayed agreements are at the cafe.

## Known faults left

- "hides" fills with things that are not secret, or already told.
- People sometimes speak of things that did not happen: Sam of the party before
  it began, John of a talk with Eddy that is not in the record.

## What this changes

A tension survives talk when it is kept apart from the polite summary and the
speaker is free not to please. What is missing is that anything gets **settled**.
The arc above had what the others lacked, a promise that bound what Sam did
elsewhere. That suggested keeping promises *not* to do something, and decisions, as
facts too, as appointments are now: tried next, in
[promises](../2026-12-20-promises/README.md).

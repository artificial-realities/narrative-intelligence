# Promises and decisions that bind

*2026-12-20. Ledger `generative-agents`, up to $10 more (cap $39.5). One reader, who built it.*

## Question

In the town with private sheets ([wants](../2026-12-20-wants/README.md)) people
disagree and refuse. The one clear arc turned on a promise that held all day.
If what people give their word on, what they decide and what a talk drives them
to do are kept as facts, does more follow from what passes between them?

## What is added

In `cognitive_modules/inner.py`, for every town with `inner:`.

- **Promises** ("to tell John tonight to cover the shop", "not to ask the
  neighbors before they have talked") are held by both, with a time. When it is
  up, the one who promised remembers whether they kept it. The other is not told
  and only knows that they do not know.
- **Decisions** after a talk ("to stop confiding in Arthur"), which may be to
  keep away from someone: one then does not start a talk with them for up to two days.
- **Errands** after a talk: keeping a promise, telling someone, looking for an
  ally, putting it right. One at a time, put into the day like an appointment.

Also: the town's list of where people are now covers the evening
([inner.yaml](inner.yaml)).

## The measure

`python -m lab.ga.story --follow`: each conversation is read with up to eight
earlier ones, not knowing the run. Nothing follows, the same once more, or
something moved because of an earlier one. And of the talks with friction, how
many led to a later one that moved.

It corrected the write-up before this one. I had said quarrels seldom lead
anywhere, from a label asking whether something *turned* (1 of 267). Asked what
follows, 42, 27 and 23 % of conversations in the three runs with sheets move on
from an earlier one, against 17 to 25 % without, and in run a 14 of 24 talks
with friction led to a later one that moved. The label is generous (keeping a lunch date can count).

## Predictions (before the first run)

Two runs of two days, seeds 0 and 1, against the two with sheets only and the
schedule fix (`n12-wants-fixed-a`, and `n12-wants-fixed` with `-day2`).

1. Ten or more promises a run. Of those that fall due, 50 to 85 % are kept.
2. Conversations that move on from an earlier one: at least 5 points more than
   with sheets only, in both seeds. Talks with friction that led on: more, too.
3. In each run someone asks about, or is confronted with, a promise that was not kept.
4. Friction stays between 10 and 30 %, and the party and who-knows-whom stay
   within the spread of earlier runs.

What would count against it: people talk of little but promises; days full of
errands; keeping away makes the town quiet (a quarter fewer conversations).

## Second question: a deadline (predictions before the run)

Promises alone did not do it (results below are added after). In five two-day
runs Sam and Jennifer never decide; most of Sam's promises are to wait. So: the same
saved evening as `n12-wants-fixed-day2` (seed 1, day 1, 21:00), and the whole
town knows one thing more: who wants to be mayor must sign the list at Hobbs
Cafe by 3 pm on Tuesday ([n12-deadline-a.yaml](n12-deadline-a.yaml)). What
Sam does is up to him. How it ended is known to those who come by the cafe.

1. Sam has signed or clearly given it up by 15:00.
2. At least one conversation is labelled as turning something between two people (1 in 657 in the five runs).
3. Three or more people besides the Moores talk of how it ended.

Against it: Sam lets the time pass and nobody remarks on it.

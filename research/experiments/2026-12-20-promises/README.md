# Promises and decisions that bind

*2026-12-20. Ledger `generative-agents`, $8.70 of up to $10, the two clean days of
[wants](../2026-12-20-wants/README.md) included. One reader, who built it. The
predictions were committed before the runs they concern.*

## In short

- **Keeping promises and decisions as facts did not make more follow from talks.**
  Two runs with them look like two without. Most of what Sam promised was to wait.
- **With a deadline from outside, the choice was made.** When the whole town knew
  that the list for mayor closes on Tuesday at three, Sam and Jennifer sat down at
  nine and he gave it up for her. In five runs without a deadline they never
  decided. It is one run.
- **The news travelled**, and one thing nobody planned came of it: Maria
  mentioned in passing that she would sign, and ended the day as the only candidate.
- **A serious fault showed:** John stood at the cafe for most of an hour before
  three, then apologised for never getting there, and Tom was angry with him for it.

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

Promises alone did not do it (results below). In five two-day
runs Sam and Jennifer never decide; most of Sam's promises are to wait. So: the same
saved evening as `n12-wants-fixed-day2` (seed 1, day 1, 21:00), and the whole
town knows one thing more: who wants to be mayor must sign the list at Hobbs
Cafe by 3 pm on Tuesday ([n12-deadline-a.yaml](n12-deadline-a.yaml)). What
Sam does is up to him. How it ended is known to those who come by the cafe.

1. Sam has signed or clearly given it up by 15:00.
2. At least one conversation is labelled as turning something between two people (1 in 657 in the five runs).
3. Three or more people besides the Moores talk of how it ended.

Against it: Sam lets the time pass and nobody remarks on it.

## Results: promises and decisions

Labels by `lab.ga.story`, blind to the run; the rest counted.

| two days, 12 people | sheets only, seed 0 | seed 1 | promises, seed 0 | seed 1 | deadline, seed 1 |
|---|---|---|---|---|---|
| conversations | 118 | 118 | 157 | 127 | 142 |
| friction | 13 % | 15 % | 13 % | 10 % | 11 % |
| moved on from an earlier talk | 26 % | 41 % | 29 % | 32 % | 46 % |
| the same once more | 18 % | 23 % | 18 % | 25 % | 16 % |
| talks with friction that led on | 8 of 15 | 9 of 17 | 9 of 21 | 7 of 13 | 9 of 16 |
| longest thread of talks | 5 | 5 | 5 | 3 | 7 |
| promises, decisions, errands after a talk | | | 15, 13, 6 | 3, 12, 10 | 6, 9, 12 |
| promises that fell due, kept | | | 5 of 7 | 1 of 1 | 5 of 5 |
| agreed appointments both came to | 8 of 8 | 11 of 11 | 19 of 23 | 12 of 12 | 17 of 17 |
| know of the party, of 12 | 9 | 8 | 9 | 7 | 9 |
| came for the party, of those told | 4 of 8 | 2 of 6 | 6 of 7 | 3 of 7 | 2 of 9 |
| pairs who know each other at the end | 79 % | 73 % | 89 % | 82 % | 83 % |

Runs, in order: `20261220-085011-ga-n12-wants-fixed-a`, `-fixed-day2`,
`20261220-090350-ga-n12-promises-a`, `20261220-090409-ga-n12-promises-b`,
`20261220-113922-ga-n12-deadline-a`. The deadline run and `-fixed-day2` share their
first day to 21:00.

1. Ten or more promises: **held in one run of two** (15 and 3). The share kept is
   of too few to judge. It is also too kind: in both runs some were settled as
   kept when only repeated or not yet due. Fixed before the deadline run.
2. More follows from talks: **failed** (+3 points in seed 0, -9 in seed 1).
3. Someone is confronted with a broken promise: **not checked closely** in these two.
4. Friction between 10 and 30 %, the old benchmarks within the spread: **held**,
   but with more talk and more pairs who know each other.

Promises that bind keep things as they are. Sam promised again and again not to
do anything before they had talked, kept it, and so nothing happened.

## Results: the deadline

| | |
|---|---|
| Monday 21:25 | Sam promises Jennifer to ask nobody before they talk at nine |
| Tuesday 9:50 | They talk. "If I asked you not to run, would you be willing to let it go?" "I'd be disappointed, but I won't make you carry the cost." "Then I'm asking you not to run, Sam." "All right, Jen. I won't run." |
| 10:26 to 14:04 | Sam tells Giorgio, Maria, Tom and John |
| 12:14 | Tom does not believe it and goes to look at the list |
| 13:58 | John promises Tom to check it before three |
| 14:08 | Maria: "I'm signing it now, then I really need to get back to my problems" |
| 15:00 | The list closes without Sam |
| 16:20 | John tells Tom he never made it. "Hell, John, I was counting on you" |
| 17:10 | Giorgio tells Klaus that Maria's is the only name. Klaus means to look her up at the dorm and ask her why, but never gets there |
| 19:24 | Sam and Jennifer: he is "disappointed, but at peace", and will ask which path in the park needs mending |

1. Sam has signed or clearly given it up by 15:00: **held**.
2. At least one conversation labelled a turn: **held**, the one at 9:50 (the
   run's other is from the shared first day).
3. Three or more besides the Moores talk of how it ended: **held** (Tom, John,
   Giorgio, Maria, Klaus, Jane, Mei).

What it does not show:

- **It is one run.** It differs from `-fixed-day2` in the deadline and in the
  promises code, so either, or luck, may have done it. In the five runs without a
  deadline two had that code and did not decide.
- **The list took over the day.** By a word search 42 of Tuesday's 82 conversations mention
  it or the election. Everyone was told of it, and it shows.

## Faults seen

- **People's words are not tied to what they did.** John was at Hobbs Cafe from
  14:07 to 14:56 and said there that he had checked. At 16:20 he says he never made it,
  the record then counts his promise as broken, and he is ashamed in the evening. Good drama
  about something that did not happen.
- **The list is only talk.** There is no sheet with names on it. Maria "signs", John
  then says nobody has, and the town's record of the outcome speaks only of Sam.
- Three of the nine who know of the party say after it that it is still to come;
  five of eight in the earlier run from the same evening.

## What this changes

Characters who may refuse each other, and who keep their word, can put a choice
off for ever. What made them choose was the world. It agrees with the
storyteller engines, where pressure with a timer brought drama and a model
judging each moment did not. So what to build next is less another faculty in
the characters than **a world whose events force choices**: things that close,
run out, or happen once. Maria is a first glimpse of the owner's idea of
coincidence: a passing remark met a deadline, and she became a candidate.

Before that, two repairs: what someone says of their own day should come from
what they did, and a thing that matters should exist in the world with its
state, so that going there to look tells you something.

# A 12-person town to build on

*Started 2026-12-19. Ledger `generative-agents` ($25; the owner released the
$15.09 left for this work on 2026-12-19, then raised the cap to $26; $0.39 is
left).*

## In short

- **The 12-person town runs a game day in about an hour for about $1**
  (25 people: 17.8 hours, $3.58) and gives the paper's kind of result.
  Use `n12-final-a.yaml` as the base from here.
- **One run says little about news.** Two runs of the same town, differing
  only in the seed: 3 and 9 of 12 could name the candidate.
- **Guests missed the party because the place got lost**, not because they
  did not want to go. Of 19 guests whose plan for the day named the cafe, 15
  went there; of 9 whose plan did not, 1 did and 7 held the party somewhere
  else, mostly at the host's apartment.
- Memories with dates fix the confusion about whether the party is over. An
  ongoing event stored once an hour cuts memory to a third, and nothing we
  measure got worse.
- **The town has tensions on paper and none in play.** In 696 conversations
  nobody quarrels, and two people with a crush on each other talk 22 times
  without mentioning it. That is the next problem.

## Question

Can the 25-person town shrink to one that runs two game days in hours, keeps
what the paper measures, and is steady enough that a change shows? Then: what
do the plain faults found in the 25-person run cost, once fixed?

## The twelve

Isabella, Giorgio, Arthur (cafe, its regular, the pub next door); Klaus, Maria,
Eddy, Mei (college); Mei, John, Eddy (one family); Tom and Jane Moreno; Sam and
Jennifer Moore. They hold both of the paper's news items (the party, Sam's
candidacy), bridges between the circles (Mei and Eddy; Giorgio, who asks about
the election in the cafe; Arthur), and the town's ready-made tensions: Klaus and
Maria's crush, Eddy and his parents, Tom and Jane's strained marriage, Tom's
dislike of Sam. None of their descriptions names anyone left out.

## What made the 25-person town slow

From its 149,557 recorded calls: 90 % of the wall time was waiting for calls.
Reflection alone stopped the whole town for about 60 s each time (45 small
calls in a row), a conversation for 66 s. Three in four importance ratings
repeated an earlier prompt word for word. Each retrieval normalised thousands
of vectors again and printed every memory.

Changed (what is asked stays the same, except that a repeated rating is reused
and each side's view of the other is summarised once per conversation, not per
line): independent calls at once; the next action chosen in the background
while the current one lasts (`lab/ga/parallel.py`); vectors normalised once.

## Why people do not mix (from the 25-person run, free)

Of 300 pairs only 96 were ever awake in the same room in two days, and 94 pairs
talked. So nearly everyone who meets talks; the network is limited by where
daily plans take people, not by memory or by unwillingness.

## Plan and predictions (written before any run)

1. Two base runs, two game days each, seeds 0 and 1. Predictions: under 5 h of
   wall time and $2 to $3 each; the party known by 5 to 9 of 12, the candidacy
   by 5 to 9; all or nearly all who are told a time and place come; density at
   the end 0.5 to 0.7 (a smaller town, already better acquainted); object
   states about 70 % of memory; some guests speak of the party as to come.
2. A benchmark command that reports the above beside the paper's numbers, run
   on the base runs and the saved 25-person town.
3. Fixes for faults in their code found while reading it, then two runs to
   compare: no prompt in a conversation tells the hour, and memories are
   recalled without dates; *you already talked N minutes ago* disappears once
   the persona's first ever conversation is 8 hours old (it tests the oldest,
   not the latest); recency favours the oldest memory; an event still going on
   is stored again (53 % of stored events repeat one stored under 10 minutes
   before, 29 % under one minute).

## What happened

Eight runs: two of each of the first three towns, the final one, and the saved
25-person town for comparison. `python -m lab.ga.bench RUN...` prints the whole
table. Runs marked * were stopped in the evening of day 2 to save money and were
not interviewed. Run ids: 25 people `20261217-214048`; base `20261219-171233`,
`-171032`; time `-171903`, `-171905`; changes `-172904`, `-172906`; final
`-191545`, continued in `-211900` (the cap stopped it for a while at 16:36 on day 2).

| | paper | 25 people | base a, b | time a*, b* | changes a, b | final |
|---|---|---|---|---|---|---|
| know of the party | 13 of 25 | 10 of 25 | 7, 8 of 12 | | 7, 8 of 12 | 7 of 12 |
| name the candidate | 8 of 25 | 10 of 25 | 3, 9 of 12 | | 3, 7 of 12 | 5 of 12 |
| of those who know of it, say the party is over | | 9 of 10 (fixed recall) | 3 of 7, 2 of 8 | | 6 of 7, 6 of 8 | 6 of 7 |
| at the cafe then, of those told | 5 of 12 | 7 of 10 | 3 of 6, 4 of 7 | 5 of 7, 4 of 9 | 4 of 6, 3 of 6 | 4 of 6 |
| there for the party, of those told | | 5 of 10 | 3 of 6, 2 of 7 | 4 of 7, 4 of 9 | 2 of 6, 3 of 6 | 2 of 6 |
| know each other at the end | 74 % | 40 % | 68, 68 % | | 70, 67 % | 70 % |
| pairs ever in one room | | 32 % | 48, 52 % | 48, 44 % | 52, 55 % | 56 % |
| memories per person-day | | 1,699 | 1,977, 2,047 | 2,212, 2,238 | 663, 686 | 704 |
| events repeated within 10 min | | 53 % | 54, 54 % | 55, 56 % | 7, 7 % | 6 % |
| thoughts per person-day | | 160 | 183, 189 | 199, 201 | 65, 71 | 73 |
| thoughts that repeat | | 25 % | 27, 25 % | 30, 28 % | 12, 17 % | 14 % |
| wall hours per game day | | 17.8 | 1.0, 1.0 | 1.0, 1.0 | 0.8, 0.8 | 1.0 |
| USD per game day | | 3.58 | 1.04, 1.04 | 1.17, 1.21 | 0.88, 0.90 | 1.04 |

**Against the predictions.** Right: wall time, the party (5 to 9 of 12),
acquaintance (0.5 to 0.7, at the top), object states, guests speaking of the
party as to come. Wrong: the candidacy (3 in one run), and that nearly all who
were told would come (about half were at the cafe, fewer for the party: Maria once
streamed games there all evening). The cost of a two-day run was about $2,
the bottom of the guess.

**Which fixes are shown to work**

| Fix | Evidence | How sure |
|---|---|---|
| Dates on memories, the hour in conversations | Same saved 25-person town asked before and after: party is over 4 of 10, then 9 of 10. New runs: 5 of 15 without, 18 of 22 with it (and the next fix) | good |
| Ongoing events stored once an hour | Memory a third, repeated thoughts about half, social measures within the spread of the seeds | good for size; two runs cannot show small harm |
| Habits reach the planner | Tom plans and makes a pub evening (231 minutes on day 1; never there in the six other towns) | works; changes only Tom and Giorgio here, and pairs who meet on day 1 stayed the same (31; 32 and 32) |
| A fresh list for each new day | Replanning Feb 14 for 19 people who meant to go: 17 plan the party with it, 17 without | corrects a fault; no measured effect |
| Notes after a talk know the place, and are asked for when and where | 180 recorded talks replayed: notes of the party naming the cafe go from 38 of 119 to 107 of 133 | helps the notes; not shown to change who comes |

**The last fix has a side effect.** Asked for when and where, 14 of 180 notes
now record that nothing was said (1 of 180 before). In the final run Maria noted
"no time or location was mentioned", and that sentence, not her memories of the
"café's party", made her plan. Of the four guests there who planned to go, two
named the cafe, and those two came for the party. Arthur went to the host's
apartment and Maria streamed games in the cafe.

Two other wordings, on the same 180 talks, with the bar set before looking (as
many notes naming the cafe, almost none saying that nothing was said). Neither
meets it, so the first stays:

| asked | party notes naming the cafe | "not mentioned" | gives the time of the talk as if planned |
|---|---|---|---|
| theirs | 38 of 119 | 1 of 180 | not counted |
| say when and where (in use) | 107 of 133 | 14 | 4 |
| keep what was given, leave out what was not | 92 of 131 | 1 | 17 |
| say when and where, not if unknown | 86 of 126 | 1 | 0 |

An appointment kept as a sentence is fragile. Better to keep it as what it is:
who, when, where.

**How the place decided it.** Every guest with the party in the plan for Feb 14,
seven towns (plans from the saves, places from the tiles; the pattern was found in
the first six, and the final run fits it):

| plan for the day | at the cafe | elsewhere | did not go |
|---|---|---|---|
| names the cafe | 15 | 2 | 2 |
| does not | 1 | 7 | 1 |

The place is lost in talk: people say "the party", standing in the cafe.

**Where the drama went.** All 696 conversations of the seven 12-person runs,
searched for words of conflict and of love, hits read; a sample read whole (one
reader). Talk is sensible and fits what people are doing, and everyone agrees
with everyone:

- No quarrel, refusal or open disagreement. The only "arguments" are in Klaus's
  paper.
- Klaus and Maria, each with a crush marked *very important*, talk 22 times and
  neither mentions it.
- Tom, who does not like Sam, never talks with him in any of the runs.
- Tom and Jane's strained marriage comes up in 5 of their 42 talks, as a wish to
  reconnect. By day 2 they plan "distraction-free time".

A word search misses quiet tension. Details are invented and then kept (Eddy
gets a sibling). In the four runs checked nobody did one thing for more than two hours.

## What this changes

- Compare changes on this town, with at least two seeds, and look at the
  mechanism (what a plan or a note says), not only at how far news went: the
  seeds differ more than the variants do.
- Cheap tests on saved towns (asking again, planning again, replaying recorded
  talks: 2 to 26 cents) found or refuted causes that a $2 run could not.
- Stage 4 can start from here. The town works, remembers and keeps some
  appointments; what it lacks is anyone who wants something another will not
  give. The tensions are written in the history file and the model smooths them
  away.

**Limits.** Two runs per town and one of the final. Ten of 25 or 12 people
make coarse percentages. The fixes were added on top of each other, so
"changes" holds the time fix too. A model sorts the interview answers. The base
towns were interviewed without dates, as they ran.

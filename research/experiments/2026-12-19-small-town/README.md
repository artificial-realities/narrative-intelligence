# A 12-person town to build on

*Started 2026-12-19. Ledger `generative-agents` ($25; the owner released the
$15.09 left for this work on 2026-12-19).*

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

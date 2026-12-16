# What happened when three players left work with someone

Recorded `living` plays (`cbab262b`, simulated players). Compare the
[full-view readings](../experiments/2026-12-15-in-their-hands/readings.md).
Step numbers refer to displayed beats. The World runs *before* the
Writer on steps where something is due. Use `python -m lab show RUN`
with `--player-view`, `--state STEP` or `--call N`. Times below use the
engine clock. An operation in the Writer's answer can differ from the
saved state.

## An inspection someone actually made

`20261215-174758-living-playing-caravan-living` (E). Genesis already
fixed the water, the obstructed trough and Iven's interest in the route.
Call 2 gave him a future argument for the route and a check on the lead
animals. Neither is the solo trip the player suggests at 9.

| Step | Evidence |
|---|---|
| 12 | At 08:17–08:19 Mara sends him. Iven says “I will.” His state says he walks south. His presence flag still has him with the caravan. |
| 14 | Writer call 36 sees the old plan and takes the full 489 minutes from 08:21 to the next item, Mara's decision. |
| 15 | First World call since the opening (39). Iven's absence now matters to Mara's decision. His agenda changes to an inspection at 17:00 and return at 19:00. |
| 17 | World call 45 records the water and blocked trough at the cistern, known to Iven alone. His location and presence change. |
| 19 | At 18:00 the player asks how long he has been gone. Mara says “A little over two hours.” Writer call 52 has a timed report that he was already away at 16:30 and the timed inspection, without the departure time. He had set out by 08:19. |
| 20–21 | Writer call 54 shows the return at the end of a 59-minute wait. World call 57 gets that report in its input and records it. The inspection preceded the telling. The World entry for the return came after it. |

A character can be wrong. The default display had no clock. It showed
hours passing at 14, with no exact departure time. This is a mismatch
with the engine clock, weak evidence of a contradiction a player would
notice. The player's frequent mentions of Iven, including just before
he returns, leave open what would have happened without them.

## A count with no appointment

`20261215-174758-living-playing-fair-living` (D). At 20 the Writer
judges the request partly successful. Eight minutes aren't enough. Yet
the input is absorbed. Nessa is counting by 18:20. World calls 59, 62,
71, 74 and 80 all have evidence of the count, including three after the
bailiff leaves. None schedules or resolves it. At 19:06 Nessa's state
still says “continuing to count the fair papers.” Her agenda still
concerns her reputation at 19:30. No deadline was promised.

## A note before the next call

`20261215-174758-living-playing-lighthouse-living` (B). Len takes the
note at 23 and is on his way at 15:44. The village is a 20-minute
walk. His state at 30 still has him walking, his location still reads
`radio_room`. The Editor expects him to look for Miri. The run ends at
16:09. The World was last called at 15:30 and isn't due until 16:15
(Miri's appointment in the village). There is no evidence it has yet
considered the delivery. Reaching the village needn't mean finding her.

## What the pilot changed for Len

`20261215-205350-hands-pilot-relay` (`e845e01`, same history through
B23, then 16 new steps, $0.04366). Listener call 43 puts delivery on
the agenda for 16:04, ahead of Miri's 16:15 appointment. World call
47 records delivery, known to Len and Miri, and changes the note's
location and state. Miri checks the shop records (step 29). Len
learns of the negative result (30) and searches the post office (31).
In view, Len comes back asking Oren about spares (31), asks again (35),
then leaves saying “I’ll tell Miri there’s nothing here” (36).
Mara never gets the direct answer in these steps.

The check on who can change a plan has a cost. At 34 the Listener
cites Oren's negative answer to retire Len's further question (call
79). Code refuses because it is Len's step, even though the answer
looks like grounds to cancel it. It matters that Len could also
choose to insist. No pilot changes. There is no matched control for
this continuation.

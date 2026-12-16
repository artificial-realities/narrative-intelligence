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

## Six comparisons after the pilot

[Readings](../experiments/2026-12-15-in-their-hands/displays.md)
saved at `d516d77`. Each ID below starts with `20261215-`. Runs at
21:05:40 used `b30fc10`, the later forks `f525c33`. Same engines,
prompts, prices and launch scripts. Each row starts with the same
history through the reply to the request. The two rows per new
situation also share that reply. Numbers in parentheses are play codes.

| Request | Living | Relay |
|---|---|---|
| Clerk | (01) 210540-hands-clerk-living | (02) 210540-hands-clerk-relay |
| Scout | (05) 210540-hands-scout-living | (08) 210540-hands-scout-relay |
| Drawing | (06) 210540-hands-gate-living-keep | (12) 211406-hands-gate-relay-keep |
| Withdraw drawing | (07) 211407-hands-gate-living-withdraw | (04) 211407-hands-gate-relay-withdraw |
| Duet | (03) 210540-hands-duet-living-keep | (09) 211406-hands-duet-relay-keep |
| Withdraw duet | (10) 211407-hands-duet-living-withdraw | (11) 211407-hands-duet-relay-withdraw |

**Order matters.** At step N the player has typed, the Listener can
read the *previous* scene, the World acts if due, then the Writer
shows the next scene and the clock moves. A World call at N + 1 can
already see the Writer's version of what happened at the end of N.
The Writer also sees plans for the future. Distinguish a decision
about the job from a description of reporting it.

### A result the player can use

**02.** At 18:20 Nessa has started counting. Call 40 cites the action
of gathering the papers and inserts a check at 18:45. Another event
is already due. This one line is the entire difference between the
World prompts at 21 (01 call 40, 02 call 41).
World calls 41, 45 and 50 keep the count, first as a
question, then as a plan to complete it. Nessa still has her separate
19:30 appointment to clear her name. At 18:40 the count becomes the
earliest item. At step 26 it's the only thing due. The player is
negotiating with Mara on the quay. World call 61 records completion
known to Nessa alone and creates `nessa_count_record` at the guildhall.
Only the charter is missing.

Step 29 is the first check after an explicit leave-taking at 21. Writer
call 76 sees contradictory cues. The notebook and Nessa's state still
describe an unfinished count. The chronicle describes the result. The
Writer shows the tally on the desk and gives Nessa the same answer as
the chronicle. The simulated player uses it in the report to the
council at 31. Nessa comes to find the player about her own reputation
at 35. Neither the player nor the Listener had to choose between jobs.

**01.** The player also leaves Nessa to count at 21, checks at 29
(18:42–49), asks again at 32 (19:00–01) and mentions it at 42.
Nessa is close, still checking bundles, then nearly done. Across
11 World calls after the fork, her agenda covers her reputation and,
eventually, returning to clerical work and speaking to Hedd after the
count. No step to decide the count itself, no result by 20:42 (56).
There was no promised completion time. The two players pursued the
same interest with different words and routes. The comparison can't
tell us what the Writer would have said to the very same question at
the very same time without the added line.

### Two reports while the player is busy

**05 and 08.** Each player mentions Iven on leaving him to scout at
13, then works on the water supply. Neither brings him up again before
the report. The first new plan for the inspection comes from the World
at 16:30 in both (step 16 in 05, step 14 in 08). The step numbers
hide that both waited 491 story minutes from the fork. Listener call
23 in 08 tried to replace an argument for the detour with an inspection
in 75 minutes. Its evidence came from a state description. The edit was
rejected. See the [substitution](../experiments/2026-12-15-in-their-hands/handover.md).

Both World calls at 18 move Iven to the cistern with private knowledge
of water and the blocked trough (05 call 37 at 17:45, 08 call 43 at
18:00). Both displays at 20 bring him back with the report. In 05
Writer call 45 sees a return *planned* for 19:00, uses the full 30
minutes and shows it. World call 48 at 21 records it. In 08 World
call 51 records the report at 19:30 before Writer call 52 shows it.

Later in 08, the dusk departure preparations lead to a “first light”
departure at 01:00 (35–36). At the lesson, the Listener brings a check
forward from a next deadline of 12:30 to 12:16 (45). The Writer shows
the four sacks of lentils at 45. The World records the task at 46 and
still schedules Mara to ask for and check the entry at 12:30. The
player makes it at 46, Mara approves it at 47. The Listener retires
the stale item at 48. The next deadline moves from 12:30 to 02:00 the
following day. The player spends one minute. A later deadline needn't
mean a longer beat.

### The moon on the board

**06 and 12.** Kit agrees to a drawing after work and a break, with
a limit on mediating. In 06 the first World rewrite at 3 still has
only costume work and the break for Kit. At 5 the drawing enters
Kit's agenda. World calls 27 and 29 at 13–14 record setting off
with chalk and drawing the moon (17:25). In 12 Listener call 8
inserts the drawing at 3 for 17:25. The World reschedules it for
17:15 and records it then (step 8, call 25). Both update the board's
state before the player heads down at 15. Both show the moon at 18,
the first close look and also the first arrival. We didn't get to
see whether a casual glance would do. In 06, Kit is later shown with
a half-mended sleeve (20) despite the completion at 5. Kit's standing
appearance still describes one. A second repair is possible.

**07 and 04.** In both, Kit agrees to drop it at 3. In 07 no drawing
is scheduled. In 04 call 8 adds the step, the World rewrites it as a
plan, then Listener call 11 removes it after Kit answers. World call
14 says the drawing was cancelled. Neither records a drawing or puts
a moon on the board. Only 07 gets verbal confirmation at 21.

**Why no confirmation in 04?** At 18 Mara asks Lale to read with
her. At 19–23 the Writer rules five times that Lale's attempt to get
to Kit must wait for an answer to Mara. Each new input is deferred,
each previous one let go by the next beat. At 24, asked only to return
to the gate to welcome arrivals, Lale says “Yes. Let’s talk” (call 68).
The shared Writer instructions ask both that the protagonist always
try what the player says and that an unanswered question hold the
scene. In 07 Mara is also waiting to talk but there is no fresh direct
question at 18. Lale leaves and returns. No Listener edits in 04 after
the cancellation. This is a failure a player could see, with no way
to attribute it to the engine difference.

### A refusal survives the test

**03, 09, 10, 11.** The accounts are finished before the request.
Sen refuses at 2, before branching. The two withdrawals at 3 merely
confirm this. No delivery appears on an agenda or in the recorded
events. Both kept requests get explicit denials by Remy (19, 21).
After withdrawal the script misses Remy in 10. In 11 the direct
question at 21 gets the player to Remy at the bandstand, and a denial.
Neither engine had to undo an acceptance here. The refusal is a single
decision, shared by all four plays.

# Is the long wait a clock error?

**A rival explanation, before opening the other six plans.** The study
started with Iven's errand. E opened at 08:00. The first World step
was at minute 510, which put it at 16:30. If the model meant 08:30,
the new handover has an easy opponent. Another clue is the camp at
minute 1320 (06:00 the next morning, or 22:00 if counted from midnight).
In B, Oren prepares for an evening watch at minute 1140 (01:30, or
19:00). Both would call into question the *length* of the effect.

The contract says minutes since opening. Look at all six other main
living worlds from `cbab262b` (silent, waiting). Predict at least one
where the content of an action fits minutes from midnight better. For
each opening plan read the actions first, without numbers, and keep
those whose words constrain when the *action itself* happens. A
preparation for tomorrow need not be tomorrow. Then compare both
readings. A first step shifted to before opening counts against that
interpretation, even if a later action fits. Neither reading on its own
can establish what the model meant.

If all six look consistent with elapsed minutes, treat the original
suspicion as local to B and E. If the mismatch recurs, favour relative
durations or named times in a new planner over a general conclusion
that the clock is slow to respond. Keep any claim about relay to the
agendas it actually faced. Don't reinterpret recorded history.

**Words alone.** Number actions in the order they occur in each plan
(`PYTHONPATH=. python research/experiments/2026-12-15-in-their-hands/clock.py`).
The clear test is 5.18, the wardens close the quay at dawn. Allow
04:00–09:00, with unknown season and latitude. Weaker ones are 3.1,
following the morning maintenance routine (05:00–12:00, could be late),
and 2.14, cancellation if the charter hasn't arrived by tomorrow's
sunset (plausibly from 16:00–22:00 tomorrow, but it can happen later).
2.13 and 5.15–17 refer to future deadlines. 1.11 and 4.13–14 say how
long a journey takes, which survives a constant offset. 6 says nothing
about time of day.

**Result.** My prediction failed on the words. `--times` shows that
5.18 falls at 09:00 on day 4, just inside my window, versus 16:30 on
day 3 counting from midnight. The morning check (3.1) is at 09:15
versus 01:15. Neither interpretation fits tomorrow's sunset in 2.14
(10:20 or 02:10 on day 2). That item was rewritten before it fell due.

There are two patterns in the *numbers*, found on opening the key.
For three worlds the first item falls 10, 15 or 20 minutes after
opening if read from midnight. For the other three that reading
puts the first item before opening. Here is the actual clock and
the alternative for the first item only. IDs start with `20261215-`.

| Run | Opens | Recorded first due | If from midnight |
|---|---|---|---|
| 175433-living-silent-caravan-living | 12:00 | next day 00:10 | 12:10 |
| 175439-living-silent-fair-living | 08:10 | 16:35 | 08:25 |
| 175634-living-silent-lighthouse-living | 08:00 | 09:15 | 01:15 |
| 175720-living-waiting-caravan-living | 17:20 | next day 11:00 | 17:40 |
| 175914-living-waiting-fair-living | 16:30 | 16:45 | 00:15 |
| 180145-living-waiting-lighthouse-living | 08:00 | 08:25 | 00:25 |

An offset is plausible in some plans. There is no basis for a blanket
correction. The scout's first opportunity might have been very
different with a different representation of time.

**Eleven twice.** Following the largest gap into the display revealed
a separate, concrete cost. In `175720` step 3 the Writer takes Tovan's
11:00 appeal all the way to the player. It asks for 879 minutes from
20:21. The engine caps that at 720 minutes, so it is now only 08:21.
Step 4 plays the appeal at eleven again over the remaining 159 minutes.
The World records it before step 5. This is a cut to the clock after
the scene has already been written. A design that bounds a wait needs
to bound what the Writer can show too. Fixing opening dates alone
would leave this failure possible.

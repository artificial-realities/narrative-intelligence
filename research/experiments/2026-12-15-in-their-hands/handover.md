# What gets through to the next role?

**After reading the records, before trying substitutions.** The Listener
in play 08 proposed the early inspection we wanted. It quoted Iven's
state instead of the scene. The check rejected it. In 02 and 12 a World
call was already due when the Listener added a job. A changed plan and
an earlier call are different interventions. The records also show two
different edits for Kit from the same apparent evidence.

Freeze each relay branch at the request, including the pilot, and feed
in its actual next player input. Check the proposals again. Collect the
next World or Writer prompt with and without the edit and compare the
original to the recorded prompt. Also try changing just the scout's
quote to his own “I will.” and to Mara's order. No sampling. Stop
before the next reply. For the scout, apply the original Writer's request
for elapsed minutes separately, as a stress test of the clock only.

I expect only the pilot's first edit to change the next deadline as
played. I expect the clerk and gate edits to change the World's input,
even with the same deadline, and the refusal to leave everything
identical. I expect the scout's own words alone to allow a 09:34
inspection into the Writer prompt and cap that beat at 75 minutes.

If changing the quote suffices, give the Listener a way to point
directly to a line of speech or action. Don't make a private state
eligible evidence of agreement. If the existing Writer or World never
sees the new step even then, address what gets into its prompt first.
Keep this separate from the question of whether Iven would actually
return sooner.

## What changed

[Probe](handover.py) at `98e8ea9`, using the [recorded plays](displays.md)
and their [key](compare.py). Run from the checkout with
`PYTHONPATH=. python research/experiments/2026-12-15-in-their-hands/handover.py`.
All seven unmodified next prompts and edit decisions matched the records.
Deleting the first edit in each play gave these comparisons.

| Play | Next role | Effect of the recorded first review |
|---|---|---|
| Pilot | Writer | Len's delivery, next due 16:04 instead of 16:15 |
| 02 | World | One extra line on Nessa's agenda. Still due at 18:20 |
| 04, 12 | World | One line for Kit added in 04, replaced in 12. Still due at 16:45 |
| 08 | Writer | Identical, still due at 16:30 |
| 09, 11 | Writer | Identical, still due at 09:35 |

In 08, supplying Iven's “I will.” in place of the state quote showed
the inspection to the Writer, set the next deadline to 09:34 and
limited a 491-minute request to 75 minutes. Mara's “Go, then.” did
none of those things. Both outcomes also reproduced with hand-selected
lines L4 and L3 in the subsequent `cite_lines` variant. No new reply
was generated. The original long wait and the [clock issue](clock.md)
make it particularly important to distinguish a limit on the clock
from what a Writer would actually show.

**Variation before the player can change their mind.** The two Kit
Listeners have identical prompt hashes. Both choose 17:25. One
retains the 17:20 return to the worktable and the other drops it.
They cannot yet see the player's step 3 withdrawal or departure.
Both Sen Listeners also match and do nothing. The first Writer inputs
in 03 and 09 match even across engines. Yet in 03 Sen stays for coffee
and in 09 leaves (World step 5). No Listener edit anywhere in 09.
Resampling after the fork can readily make a difference on its own.

**Did these comparisons isolate the first change?** I also compared
the no-edit prompts to the *actual* next call in each living play.
Settings, model, schema and system message match in all six pairs.
Both messages match exactly after removing the edit in five pairs,
including the clerk. Despite slight differences in what the players
typed, the World did not see the new instruction. Only the scout pair
differs. There the next call went straight to the Writer, with two
different instructions about how to help while Iven was gone. The
check isolates the first difference in the clerk's World input.
It doesn't control the answer or any later part of the play.

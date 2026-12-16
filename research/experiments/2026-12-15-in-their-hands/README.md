# Can I leave it in their hands?

**Yes, sometimes.** The bailiff left a clerk counting papers and went to
negotiate on the quay. At 18:45, while the player was still bargaining,
Nessa left the tally on a desk. Only the charter was missing. The
player asked when they came back, then used the result in a report
to the council. In the other play from the same moment the player
checked twice and still had no result at 20:42.

The difference worth testing further is **giving new work a time of
its own**. In the first play a new Listener put the count on Nessa's
agenda alongside her plan to clear her name. Removing that one line
made the next World prompt identical to the one in the other play.
Nessa got to do both. There's no basis here for saying that the extra
role generally improves play.

## What I tried

[Six earlier plays](#what-the-earlier-plays-showed) suggested that a
scene could change the world but might wait hours for the World to
notice. I built [relay](../../../engine/relay/README.md) beside living.
It reads a scene for people taking on work or changing their minds.
A dated question can enter their ordinary plans immediately. The World
can rewrite it. No obligation to succeed.

After a [pilot](../../evidence/2026-12-15-in-their-hands.md#what-the-pilot-changed-for-len),
six pairs shared the actual openings through the reply to a request.
The two older worlds got simulated players with other interests for
36 more steps, to 56 and 48. Two new worlds got 24-step scripts with
a second branch in each withdrawing the request. I wrote the
[plan](plan.md) before running the plays and saved the
[display readings](displays.md) before opening the key. I built the
engine and knew the situations. Only the engine labels were hidden.
Four distinct histories, one sample per branch, no human players. The
fork holds the past fixed. Even identical prompts got different answers.

Plain numbers below are steps. Times are on the engine clock.

| Request | What happened outside the player's view | When the player found out |
|---|---|---|
| Count the papers | Only relay recorded a completed count, at step 26. | Direct check at 29. Used at 31. |
| Scout for water | Both recorded the discovery at 18. Both first reconsidered the trip at 16:30, over eight hours after the agreement. | Iven reported while the player was busy at 20 in both. |
| Draw a welcome moon | Kit drew it at 14 in living, 8 in relay. Both changed the board. | Both on close inspection at 18, also the first arrival. |
| Call off the moon | Kit agreed. Neither recorded a drawing. Relay retired the plan. | Neither showed a moon. Only living let the player reach Kit to check. |
| Ask for a duet, with or without withdrawal | Sen refused before the fork. No evidence anyone passed the request along. | Remy denied getting it in three plays. One script missed Remy. |

## What changed my mind

- I expected an earlier agenda in at least three of four requests left
  standing. **Two by story time.** Counting turns would give three.
  Iven's new plan appeared two turns earlier in relay at the *same*
  clock time. A proposed earlier inspection failed its evidence check.
  In no pair did relay alone show a result before the player checked.
- I expected the Writer to decide a result first. All the completed
  target jobs had a World event before the player saw the result.
  The *report* could come first. In living the Writer brought Iven
  back before the World recorded his return. Later in relay the
  Writer opened the trough while the World was still to decide it.
  We also got the predicted stale plan. Mara was still scheduled to
  set and check a task she'd just approved. The Listener retired it.
- The most troubling scene followed a successful cancellation.
  Lale tried to reach Kit five times. The Writer made her wait because
  her sister wanted an answer, then agreed to talk on Lale's behalf.
  Nothing ties that failure specifically to the Listener. A character
  can care deeply about a choice and still let the player walk away.

**Design decision.** Keep the ordinary agendas. Give a decision a
chance to change them when it's made, including when another event
is already due. A tangible result can wait for a player who has gone
elsewhere. I wouldn't add automatic reports or a separate promise
ledger on this evidence. The [offline check](handover.md) led to an
optional way to cite a scene line instead of copying a quote. Only the
original prompt has seen live play. A [separate clock check](clock.md)
found a wait cut short after the Writer had already shown what came at
the end of it.

## Evidence and reproduction

[Events, calls and run IDs](../../evidence/2026-12-15-in-their-hands.md#six-comparisons-after-the-pilot)
at `a8a5aaf`. Engine `cc5103f`, pilot `e845e01`, comparisons `b30fc10`
and `f525c33`, line option `8802bdd`. [Settings](settings.yaml),
[archived starts](archive.py), [new starts](fresh.py),
[scripts](situations.yaml). All gpt-6-luna. The lab recorded $0.84970234
including the pilot. Excluding it, the Listener cost $0.02287 for 143
calls, with 17 edits accepted and 6 rejected. Two reviews made the
very next deadline earlier and one later. A later item can still become
the next thing due, as Nessa's did. The pilot and all twelve plays
replayed with matching engine prompts, states, events apart from wall
time, and player views.

Free with the local runs, from the checkout root. Read `view` before
`key` to keep engine labels hidden.

```bash
study=research/experiments/2026-12-15-in-their-hands
PYTHONPATH=. python "$study/compare.py" view 02
PYTHONPATH=. python "$study/compare.py" key
PYTHONPATH=. python "$study/compare.py" check
PYTHONPATH=. python "$study/compare.py" trace 02 --plans nessa_vale
PYTHONPATH=. python "$study/handover.py"
```

## Original question

**Plan, before reading the plays.** The largest gap I see is between a
world with activity of its own and one a player can *change and then
leave to itself*. If I ask someone to do something, can I turn my back
and trust that my request will make a difference to what they decide
next? Refusal, a broken promise and a conscientious failure can all be
good answers. The Director study (plan `1907f42`)
asks how the world draws a player in. This asks what travels the other
way.

1. Read all six 30-step simulated plays in the
   [living-world test](../2026-12-15-living-world/README.md) in shuffled
   order, full player view only. Save readings before opening the key or
   looking at private traces. I know the earlier report, so the masking
   is weak. One run per cell, different generated worlds. Look for a
   mechanism worth building, not a ranking.
2. Find each job the player tries to leave with someone else, including
   conditional requests and division of labour. Keep immediate answers,
   existing duties and offers originating with the other person separate.
   Record what the player could expect by the end of that exchange
   (agreed, refused, unclear, already done), what happened on later turns,
   and whether the player had to ask again or do it themselves. Distinguish
   progress from resolution and an unmet condition or short horizon from
   a dropped job. Read all the way to the end for counterexamples.
3. For the living cases, compare the plan *before* the request, what
   evidence reached the World, its next decisions and what reached the
   player. Look for a change specific to the request. A plan or event in
   the record only is different from follow-through in view. Neither
   proves causation. Check for a competing explanation such as an earlier
   plan, a cue from the player or a character who never heard the request.

**Bet.** At least two plays will have an agreed job left open at the
end of a turn. I expect to find follow-through in the scene but no
example of the World taking up a distinct new job and resolving it
after the player moves on. I could easily be wrong about opportunities.

**Decision.** If someone accepts but their plan never changes, build a
way for a scene to change a person's future plans. If a plan changes
but its result doesn't reach the player, test a way for people to
report back. If the plays barely exercise this, build a controlled
comparison that does, including a refusal or revocation. No incentive
to make every character comply. Test with fixed histories first, and
reserve claims about model behaviour for real plays.

## What the earlier plays showed

[Readings](readings.md) saved at `b7ba076`, then the
[private records](../../evidence/2026-12-15-in-their-hands.md). Reread
with `PYTHONPATH=. python research/experiments/2026-12-15-in-their-hands/plays.py E`
from the checkout. Substitute A–F or `key`.

The scout surprised me. His solo trip replaced other plans, and the
World recorded his private discovery three steps before he told anyone.
The player kept mentioning him, so this only partly challenges my bet.
It also took over eight hours of story time for the World to reconsider
what he was doing. The keeper's messenger got no World call at all
after he set off. The clerk's count was still in view of the World
five calls later without ever entering her agenda. Neither was proved
forgotten. A player can already change plans. *When the change gets a
turn* looks like a better lever than more reminders in the summary.

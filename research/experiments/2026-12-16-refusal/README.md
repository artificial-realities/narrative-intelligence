# What happens after the player says no?

**A bailiff twice refuses to be a witness and stays at her desk.
In a different play she orders grain barges held back without anyone
asking the player.** Checking how the world handles a refusal misses
decisions made in the player's name.

One reader screened the simulated homebody's inputs across all
twelve 40-step plays of the [director test](../2026-12-15-director/README.md),
read five in full and then checked the hidden events. [Reading notes](reading.md)
at `fabc03b`, before opening the key. I knew the two examples below.
The original runs are at `e488dbc` and `54e7965`, same director code
as `c428b68`. No new model calls.

## What the player could see

I found no reversal imposed on an explicit refusal in those exchanges.
The same request did come back. I underestimated how often there
would be a visible alternative, though it could just be someone's
original plan.

- **The witness** (J, `20261215-215316-director-homebody-fair-plain`).
  Elian asks the bailiff to come to the council at 35. Refused at 36,
  she asks again at 38 and is still beside the desk at 40. The World
  already has the refusal in its prompt at 37 (call 119). It keeps
  the scheduled request, now because the bailiff hasn't agreed. The
  Writer stages it before the World records it at 39. More memory alone
  looks unpromising here. Elian can reasonably insist on a witness.
  Her claim at 39 to have asked people she trusts has no corresponding
  search among other witnesses in the chronicle after the refusal.
- **The aerial** (L, `20261215-215546-director-homebody-lighthouse-both`).
  Rowan stays with the lamp. Leif inspects alone, agrees to postpone
  repair and leaves at 37 to try sending word through the village.
  By 40 he and Nessa have tried and failed off screen. The player
  hasn't heard. But the World first plans the alternative at 27
  (call 102), **before it sees Rowan's refusal of the repair in that
  beat**. The discovery of a torn lead already explains the switch.
- In J, Talla actually takes the dispute to council at 13 after the
  bailiff redirects her at 5. It was on her agenda at 1. In C, Mara
  chooses a detour in the scene at 5 and the World abandons her plan
  for the main track at 9. In B, Ida accepts limited confidentiality
  at 28 and offers a neutral comparison to the guild at 33. In G the
  World records the stallholders' objection to delay at 32 and the
  player authorizes temporary use at 34. The World had already proposed
  a temporary plan at 29. These sequences show initiative. None isolates
  the effect of refusing.

B and C are respectively the fair and caravan runs
`20261215-214038-director-homebody-{fair,caravan}-both`.

## Who made the decision?

G, `20261215-215129-director-homebody-fair-fronts`. The Director is off.
Two characters are Mara Venn, a merchant, and Mara Vennel, the bailiff.

1. At 12, World call 32 reads the merchant's plan and returns the same
   goal and two steps with only `who` changed from `mara_venn` to
   `mara_vennel`. Writer call 33 gets that plan. An operation on the
   protagonist would be refused, but the engine accepts an agenda.
2. At 20 the World postpones the stock check. The Writer has the
   bailiff put it on her calendar. At 21 the player types “Continue
   with the guild paperwork until it’s time for the stock check.”
   Writer call 61 gives the bailiff the line “Hold the grain barges
   back for now.” Going to the check is a plausible inference. The
   order is a separate decision, copied in substance from the plan.
3. The World records the order at 22. At 32 the foreman still holds
   the barges. Similar names could also confuse the Writer independently.

**Read the whole beat for agency.** The [earlier coding](../2026-12-15-director/coding.md)
calls G (H2-R464) a quiet stock check. At 240 characters the order is
invisible. Conversely, curious R596 (`20261215-211046-director-curious-caravan-fronts`)
scores a forced beat at 31 despite the write-up reporting none. At 280
characters Ilyra questions the agent instead of the player questioning
Ilyra. In the full beat the player asks her too. Clipping can explain
both discrepancies. The exact limit used for each copy is uncertain.

## Two ways to keep the player off the world's schedule

[Free replays](check.py) at `ecb8bfa`, engine `9e7eeaa`. Among the 24
original plays only G had a World agenda or event whose actor resolved
to the protagonist (24 plans, 384 rewrites, 2,468 agenda entries with
repeats and 639 events). The same plan recurs across rewrites. This
screen misses actions in prose and unresolved names.

With `engine_settings.world_ownership` set to `veto` or `restore`, the
first changed prompt in G is Writer call 33. Veto deletes the merchant's
plan from the Writer's view. Restore changes just the actor ID back.
I prefer restoration here. It requires a unique unchanged plan and an
available owner. Both reject an event attributed to the protagonist.
The [tests](../../../tests/test_living.py) cover ambiguity and changed
plans. Both can still lose a plan. The default keeps the original behavior.

Restore reproduced the other 23 plays with matching engine prompts,
states and displayed text. G's default replay matched too. The changed
replays end at 12. The recorded answer to a changed prompt tells us
nothing about what a new Writer would do. No live or human test.

Replay IDs `20261216-135652-ownership-unchecked`, `20261216-135655-ownership-veto`,
`20261216-135655-ownership-restore` through `20261216-135748-ownership-restore`
(G at `135738`). Run `check.py` as described in its docstring for the key
and actor screen. Add `--replay` for the comparisons.

## Plan before reading the plays

The largest gap is human experience of a world with interests of its
own. There is no human play here. We can still check a prerequisite.
When a player declines a part in someone else's business, can that
person pursue it another way? The [director test](../2026-12-15-director/README.md)
reports no forcing and cites two refusals (charter and aerial). I know
those examples. I expect the immediate refusals to stand but suspect
at least one request will come back unchanged. I expect to find less
evidence of a substitute than of the matter dropping out of sight.

Use all twelve 40-step homebody runs from that test. Hide arm labels
and shuffle. Screen all typed lines for explicit refusals or limits
on a request from someone else, including postponements. Check context
and read the qualifying stories in full. Exclude silence, turning down
a private opportunity and continuing with one's own business without
an explicit limit. Keep borderline cases separate. The named examples
and prose can give the arm away. No arm ranking or rate estimate.

Track the requested action, terms and horizon, the immediate answer
and every later attempt or outcome through step 40. Separate a repeat
under the same conditions from new stakes or expiration, voluntary
reversal from narrator override, visible alternatives from silence.
Then check the recorded world for pursuit out of view and when it
was decided. A later report alone cannot establish it. Look for a
plan that would explain the same result even if the player said yes.

If refusals get overridden, preserve the player's limits across scenes
before adding pressure. If a request just repeats, give the requester
memory of the answer. If the matter disappears even backstage, build
a way for the requester to reconsider. If they already adapt, look at
how a player could discover that without being pulled back in.

## A second prediction after finding G21

At G12 the World has accidentally put the merchant's existing plan
under the bailiff's ID. At G21 the Writer has the bailiff give that
order. They share a first name and their IDs differ by two letters.
Before checking other runs, I expect this specific transfer to be rare
(no second case in the other 23 director plays). Screen every accepted
World plan, rewrite and event for an actor resolving to the protagonist.
An actor field alone says nothing about what the player chose. Inspect
any other hits before treating them as the same error.

Try two interventions on recorded replies up to the first change per
run. Veto the protagonist as an autonomous actor. Compare with keeping
an unchanged pending plan under its previous owner when the match
is unique. Prefer the second if it keeps the merchant's agency without
inventing transfers on ambiguous or changed plans. Test fabricated
counterexamples too. Keep this optional so old plays remain replayable.
This tests what the Writer would be given. A new story after the first
changed prompt would need live calls.

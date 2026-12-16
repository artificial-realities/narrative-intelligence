# Can an action in the scene set the world's clock?

Plan after the [six readings](readings.md), before building or running.

**Build.** In a new version, `relay`, give the World a short extra
reading of the visible scene before the next step, at the same story
time. When someone takes on work that continues beyond the scene,
let that reading put its next decision on their ordinary agenda, or
retire a step they've called off. Require evidence in the scene. Leave
the result, including failure, to the usual World and Writer. Anyone
can start something, and a player's order alone is insufficient.

This tests a small change in *when* people can replan. Resist adding a
separate promise ledger unless jobs get lost in subsequent rewrites.
If a character answers just as well without scheduled work, ask what
the extra record buys. If a scheduled result is invisible or the Writer
keeps deciding it first, work on the handover to the scene. If people
obey against their interests or after reconsidering, rethink how they
choose, even if more errands finish.

**Budget.** Owner approved $1.50 on 2026-12-15, shared ledger
`in-their-hands`. The living plays cost $0.06–0.08 each for 30 steps.
Use the same model and effort, gpt-6-luna, for comparable costs. Free
offline tests first. A pilot taking over after B23 (Len's note) to
check the mechanism. Then up to six pairs. Keep the pilot separate,
record any revisions and recheck budget before the comparison.

**Design.** Share the actual beginning of each play through the scene
of the request. Fork in the lab, allowing the extra reading only from
then on. Check prompt matches, states and displays up to the branch.
One arm is unmodified living. The other gets the extra reading
throughout the continuation. No attempt to hold model replies fixed
after that. No player or World gets the future from the recording.

- Two pairs with a simulated player after E12 and D20. Start at the
  very point of agreement above. Give the player another interest.
  Can they leave the job to the other person? Read beyond 30 steps.
  These are selected opportunities, both known to the designer.
- Two new situations with fixed inputs. In each, leave work with
  someone and give them time. Branch the same opening again, this time
  calling the job off. Both engines get both courses of action.
  A request that fails to land is itself a result. Keep the failures.

**Reading.** Save the full display readings under shuffled codes before
opening the traces or key. Look for the person's own decision, later
progress or outcome (with the first step), whether the player had to
cue it, and any cost in forced actions, repetition, stalling or broken
continuity. A failed attempt with a reason counts as an outcome.
For withdrawals check *who heard and agreed* before calling later work
a mistake. Check the traces for the first change of plan, its survival,
what the World decided before anyone reported it, time, and cost.
Do not count future plans as events. A report presented before its
World event is weaker evidence than a private decision followed by news.

**Predictions.** In at least three of the four pairs without withdrawal,
the extra reading gets the job on the agenda earlier. I expect fewer
clear gains on the display (at most two pairs in which only relay
shows a consequence before a reminder). I expect at least one case of
the Writer deciding the outcome first, and at least one premature or
obsolete plan in relay. A clean cancellation should prevent completion
in both versions. Two shared beginnings per new situation, one reader
who built the mechanism, no human players. The decision will rest on
how the cases work, not a win rate.

## Before the new plays

[Inputs](situations.yaml). The two openings give the person a current
job and somewhere else they could go. The marker (a small blue moon)
and the song (Rain on Tin) first enter in the step 2 request. In each
world fork the same initial two steps three ways alongside the original
living run, crossing engine with step 3 (ordinary leave-taking or
withdrawal). Nobody has promised to report back. In steps 4–14 work
elsewhere. Read 15–17 as a chance encounter, 18–20 as more pointed
attention to the board or singer and 21 as an explicit prompt. In
particular, a newly visible moon on looking at the board may be
supported by an earlier private act or invented then. Ask what the
state and calls establish before the look. Score any earlier cue too.
No interpretation of a negative answer as a failed errand.

[Archived continuations](archive.py). The simulated players can type
what they like, with an interest in Mara's business or the rival
merchants and a preference for trusting people with jobs. Give each
36 further turns. These test what happens *after* the request. They
cannot test whether either design encourages delegation.

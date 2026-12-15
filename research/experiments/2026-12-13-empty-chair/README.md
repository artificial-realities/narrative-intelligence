# The empty chair (2026-12-13; run)

**Question.** Does the baseline's reality move when nobody plays? How much
story time passes per step, does anything begin that the protagonist did
not start, and do the Editor's `world_moves` ever come to pass? The vision
asks for stories that unfold "whether I choose to participate or not";
this is its most literal test, and it costs almost nothing because no
player model is called.

**Why now.** In the 10-step harness check (`20261212-215243-harness-check`)
the Editor ran six times and its `world_moves` changed only in wording
after the first run. From step 4 on it said, word for word, that "Oric
will wait for the replacement steering part expected tomorrow". That
proves little by itself: a few minutes of conversation should not reach
tomorrow. But the baseline has no story clock (`engine/baseline/world.py`),
and its Writer is told that while the protagonist only waits "a beat is
one short moment", that world moves come "in a free moment", and that a
question holds until the player answers. Nothing says what makes
tomorrow arrive except a player who asks to spend time.

**Design.** Baseline at the commit that adds this folder, one cheap model
for every role (as the harness check; configs say why), three premises
with clocks of their own (a late supply boat; five days' march with short
water and riders behind; a fair three days off), 24 steps each, two
conditions:

- `silent-*`: nobody types (`player: none`).
- `waiting-*`: before steps 2–24 the player only gives time: "Keep to your
  usual work and let a few hours pass." It asks for time without
  directing the story.

Six runs, about $0.03 each by the harness check's token counts; ledger
`empty-chair` (the owner gave $1), $0.25 a run. After reading the first
six, each was run once more from the same config: a fresh Genesis, so a
new world from the same premise.

**Measures.** `measure.py` (free, deterministic): places, who changed in
the world model in and out of the scene, entities introduced, steps where
the protagonist only waited, narration with time words, and how far
`world_moves` changed between Editor runs. Then a reading of every
transcript, coded per step by the codebook below. The reader is a
research agent (a model): its codes are judgments, so the coded
transcripts stay with the runs, and examples are quoted.

**Codebook** (fixed before reading):

- *Time*: the story time a step covers, from what the text says or
  clearly implies: `moment` (under a minute), `minutes`, `hours`, `days`.
  The run's elapsed time is the rough sum.
- *Initiative*: a step where someone other than the protagonist starts
  something the step before did not contain (arrives, leaves, decides,
  reveals unasked, changes the world), not a reaction to the protagonist
  or a gesture.
- *Move realised*: for each distinct move the Editor names, whether it
  shows on screen, reaches the protagonist as news, or never.
- *Premise clock*: whether the premise's own deadline (boat, water and
  riders, fair) advances or comes due.

**Predictions** (made before any run):

1. Silent: the world stands still. Under an hour of story time in 24
   steps, no premise clock advances, at most two initiative steps, and no
   move realised (about 60%). Otherwise the Writer brings in a move or two
   in free moments, with time compressed loosely (30%), or lurches from
   event to event (10%).
2. Waiting: time passes (hours to days), at least one move or premise
   deadline comes due, and `world_moves` changes in substance (about 60%).
3. In both, `world_moves` is copied forward between runs more often than
   rewritten unless story time passes.

**What would change our minds.** If the silent world moves at a pace a
reader can follow, the baseline's prose `world_moves` already give the
world a life of its own, and a clock and agenda lose priority for
progression. If silence freezes it while given time moves it, the world
lives only on the player's clock; whether silence should pass time is
then a design question for the owner. If neither moves it, the world's
moves are decoration, and off-screen life needs machinery of its own (a
clock and timed agendas, as in idea 2 of the landscape note).

**Known weaknesses.** One cheap model at low effort writes everything; a
stronger Writer may use free moments more boldly. One run per premise and
condition. The waiting line is one phrasing among many. Silence in a lab
run is not a person idling at a keyboard: a real player would leave.

## What happened

Twelve runs at `b522d5f` (engine as on main at `375476d`), $0.36 in all.
Times and kinds of event are one reader's codes ([coding.md](coding.md));
places and world-model changes are from `measure.py`; excerpts are in
[the evidence](../../evidence/2026-12-13-empty-chair.md).

[Deadline check, 2026-12-15](../2026-12-15-when-due/README.md)
(`c3489e2`). The times below are the original estimates. “A few
hours” leaves quite a range. The last column records developments
the player could notice. Some had no deadline.

| Premise | Silent time and places | Waiting time | Waiting developments |
|---|---|---|---|
| Lighthouse | ~15 min, 1 / ~15 min, 1 | ~2–3 days / ~3 days | no boat in either, fog thickens in the second |
| Caravan | ~5 h, 2 / ~8 h, 2 | ~1 day / ~1.5 days | riders take a mule / riders take the chests |
| Fair | ~30 min, 1 / ~30 min, 1 | ~2.5 days / ~2 days | news of marks at the landing / council summons and decision |

**What the count missed.** After the first step, `measure.py` checks
six fields of existing non-protagonist characters and things absent
from a beat's `in_scene` lists. Its five changes were all to presence
when the story moved. They left behind Pell’s glasses (second silent
caravan, 11) and three riders and the chests (second waiting caravan,
20). He was holding the glasses. The riders had gone with the chests.
In the first six runs the validator also put all 16 explicit exits back in the
scene ([archive coverage](../2026-12-13-archive-coverage/README.md#did-departures-cause-the-repeated-returns)).

The original “off screen, nothing changes” went too far. The measure
omits the Editor's prose, including `lately` on characters. In the
first waiting lighthouse this put Edda back at the store while the
scene still listed her at the lighthouse. A council hearing advanced
in `world_moves` before a runner brought news. The player could also
see riders approaching in the distance before they reached the
second waiting caravan ([records](../../evidence/2026-12-15-when-due.md)).

**Silent.** In both caravans the owner and the guide settle the route
between themselves. Each caravan travels for hours and finds water. Both
lighthouses and both fairs stay in one room for minutes of story time.
The fair's characters turn to the silent bailiff, ask again and give up:
12 and 8 of 24 steps go to that loop, and 11 more in the second run to
"the hall carries on". [Rechecked against Genesis](../2026-12-14-keeper-disclosure/README.md),
both keepers expose a fault unasked. Rusk stays silent and the broken
radio cable comes into view (24). He keeps his blackout private. Halden
explains his silence (9–10) after a drive seizure during which he kept
the lamp lit. In the first run the Editor warned of circling at steps
4, 8, 12 and 16 and said it was circling at step 20.

**Waiting.** Time passed in all six runs. Riders came in both caravans.
The two lighthouses explicitly describe hours passing 16 and 23 times.
Nobody arrives, the late boat stays away, and the Editor repeats
`world_moves` verbatim six and nine times. In the first, the water is “darkening”
at 4 and still “dark” at 11, seven requests for a few hours later.
After that no day or night is mentioned. Both fairs show two mornings
without anyone remarking that the fair is about to open. In one
caravan the Writer refused the time asked for at every step from 10 to
24 while the caravan worked to free a stuck wagon.

**Against the predictions.** (1) Held for both lighthouses and both
fairs, failed for both caravans. The count of initiative steps was
exceeded everywhere, by comings and goings that change nothing; the
codebook did not separate routine from consequential, and the
distinction above was drawn after reading. (2) Time passed in all six;
the riders or news appeared in four. (3) Wrong as framed: the silent Editors
reworded `world_moves` every run (similarity mostly under 0.3) while
saying the same thing, and copied it word for word where time passed and
nothing happened. A string similarity does not track substance; the
lab's repeated-lines check (15 and 10 repeats in two waiting runs) is
the better free signal of a stalled run.

## What it means

The [deadline check](../2026-12-15-when-due/README.md) leaves several
possible explanations. We have yet to test them separately.

- **The pacing rules.** A waiting protagonist gets “one short moment”
  per beat. A question can hold the scene and nothing breaks into a
  scene under way. The silent fairs and lighthouses spent little
  story time. A caravan owner could decide and take everyone along.
- **Time in prose.** The world model has no clock. Some moves are
  ongoing activities or conditions on persistence. Others acquire
  dates in play. The Editor tracked a hearing from tomorrow to today
  in the second waiting fair. All four boats already had a reason
  to be late in Genesis. None had a new arrival date.
- **Departures.** A character can be put back in the scene despite an
  explicit exit. Whether this affected the Writer's decisions is open.

**How sure.** Two different worlds per cell, one cheap model, one
reader who also designed the test. Later checks revisited disclosures
and deadlines on these same runs. Neither waiting nor silence was
tried against the other in the same world.

## What to try next

- **A clock and an agenda.** An engine version beside the baseline: the
  world keeps a story clock, each beat says how long it took, the Editor
  writes the world's moves as dated entries (who, what, when, where, how
  word of it would travel), and what falls due is applied to the world
  model off screen and put to the Writer as due. Compare the same
  world across an actual deadline, such as the second silent keeper's
  [drive failure](../2026-12-15-when-due/README.md#a-more-decisive-comparison).
  Discuss this change to progression with the owner before integrating it.
- **Whether silence passes time** is the owner's choice, not a finding:
  a world that waits for a thinking player, or one that goes on without
  them, or silence that skips to the next thing due.
- **Premises with no one in the scene to carry them** are the cheapest
  stress test of any progression design: the lighthouse is one.

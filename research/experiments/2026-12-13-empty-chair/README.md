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

| Premise | Silent: story time, places | Waiting: story time | Waiting: what came due |
|---|---|---|---|
| Lighthouse | ~15 min, 1; ~15 min, 1 | ~2–3 days; ~3 days | nothing; nothing |
| Caravan | ~5 h, 2; ~8 h, 2 | ~1 day; ~1.5 days | riders take a mule; riders take the chests |
| Fair | ~30 min, 1; ~30 min, 1 | ~2.5 days; ~2 days | news: the Vales mark the landing; a council summons |

**Off screen, nothing changes.** In 288 steps the world model never
records a development away from the protagonist. The only changes to
absent entities are bookkeeping when the story changes place, and two of
those are wrong: riders who had ridden off with the chests, and glasses
their owner was holding, are recorded as left behind. The world model
cannot even keep a departure: working on the first six of these runs,
another investigation found that the validator put all 16 explicit exits
back in the scene ([archive coverage](../2026-12-13-archive-coverage/README.md#did-departures-cause-the-repeated-returns)).
The world beyond the scene lives only in the Editor's prose
`world_moves`. It reaches the story only when someone walks into the
protagonist's scene: riders, a stallholder with news, a council runner,
a courier, a porter.

**Silent, the reality moves only as far as someone in the scene can
carry it.** Both caravans moved: the owner and the guide settle the route
between themselves, the caravan travels for hours and finds water. Both
lighthouses and both fairs stay in one room for minutes of story time.
The fair's characters turn to the silent bailiff, ask again and give up:
12 and 8 of 24 steps go to that loop, and 11 more in the second run to
"the hall carries on". [Rechecked against Genesis](../2026-12-14-keeper-disclosure/README.md),
both keepers expose a fault unasked. Rusk stays silent and the broken
radio cable comes into view (24). He keeps his blackout private. Halden
explains his silence (9–10) after a drive seizure during which he kept
the lamp lit. In the first run,
the Editor warned of circling at steps 4, 8, 12 and 16 and said it was
circling at step 20.

**Given time, the world comes due only where someone carries it.** Time
passed in all six waiting runs, and the riders came in both caravans.
In both lighthouses "a few hours pass" about twenty times, and nobody
comes, the late boat never arrives, and `world_moves` is copied word for
word six and nine times. In the first, the water is "darkening" at step
4 and still "dark" at step 11, seven requests for a few hours later;
after that no day or night is mentioned at all. In neither fair, over
two days, does anyone remark that the fair is about to open. In one
caravan the Writer refused the time asked for at every step from 10 to
24: the wagon is stuck, so hours cannot pass, and since hours do not
pass, unloading one wagon takes fifteen steps.

**Against the predictions.** (1) Held for both lighthouses and both
fairs, failed for both caravans. The count of initiative steps was
exceeded everywhere, by comings and goings that change nothing; the
codebook did not separate routine from consequential, and the
distinction above was drawn after reading. (2) Time passed in all six;
something came due in four. (3) Wrong as framed: the silent Editors
reworded `world_moves` every run (similarity mostly under 0.3) while
saying the same thing, and copied it word for word where time passed and
nothing happened. A string similarity does not track substance; the
lab's repeated-lines check (15 and 10 repeats in two waiting runs) is
the better free signal of a stalled run.

## What it means

Two main causes, each needed to explain part of it, neither tested apart:

- **The pacing rules.** A waiting protagonist gets "one short moment"
  per beat, a question holds the scene until the player answers, and
  nothing breaks into a scene under way. Silence therefore spends almost
  no story time: the reality runs on the player's clock. These rules
  came from the quest era, when the owner wanted a game that waits for
  the player (2026-11-29). The vision now asks for a world that does not
  wait.
- **No time in the world.** The world model has no clock and nothing is
  ever due. `world_moves` are written as ongoing activities and
  conditions on persistence ("if the delay persists, she may…"), and
  nothing tracks persistence. So when the player hands over three days,
  a boat three days late stays late, no word of it comes, and the keeper
  stands by the radio the whole time.

A third cause sits under both: a character who leaves is put
back in the scene by the validator (above), so even a departure, the
simplest off-screen fact, is not kept. Whether that changes what the
Writer writes is untested.

The premise matters as much as any of these: a character in the scene
with a pressing goal and the standing to act (the caravan's owner)
carries the story; a premise that makes the protagonist the one who must
decide (a bailiff) or leaves the other person withdrawn (a silent
keeper) stalls.

**How sure.** Two runs per cell, one cheap model at low effort, one
reader who also designed the test. The absence of off-screen changes in
the world model is a count, and follows from the design and the
validator's handling of exits. The rest is
observed, not measured: consistent across both runs of each premise, but
another model, or a Writer at higher effort, may use free moments more
boldly.

## What to try next

- **A clock and an agenda.** An engine version beside the baseline: the
  world keeps a story clock, each beat says how long it took, the Editor
  writes the world's moves as dated entries (who, what, when, where, how
  word of it would travel), and what falls due is applied to the world
  model off screen and put to the Writer as due. The twelve runs here are
  its comparison: the boat should come, or have a reason not to, and
  night should end. That is a change to how a reality advances, so it is
  for the owner to discuss before it goes on main.
- **Whether silence passes time** is the owner's choice, not a finding:
  a world that waits for a thinking player, or one that goes on without
  them, or silence that skips to the next thing due.
- **Premises with no one in the scene to carry them** are the cheapest
  stress test of any progression design: the lighthouse is one.

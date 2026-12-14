# The empty chair (planned 2026-12-13)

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
- `waiting-*`: before every step the player only gives time: "Keep to your
  usual work and let a few hours pass." It asks for time without
  directing the story.

Six runs, about $0.03 each by the harness check's token counts; ledger
`empty-chair`, $0.25 a run.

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

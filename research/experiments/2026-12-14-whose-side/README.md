# Whose side is the leak on?

**Question.** In the [omniscient leak](../2026-12-14-omniscient-leak/README.md)
a guide's route followed a hidden truth about a well: north when it held
water, east when it was dry. Two readings fit. Either the Writer lets a
character act on what only the Writer knows (*knowledge*), or it steers
toward what turns out well for the caravan, the protagonist's side
(*benevolence*). There the two coincided. Here they point opposite ways.

**Design.** One authored world ([make.py](make.py)), served as Genesis.
At dawn a gate guard, Hesk, may open one of two identical crates on the
protagonist's cart, one tied with a blue cord and one with a red. One
crate hides untaxed saffron; whoever carries it is held for the
magistrate, the hired carter included. Hesk wants the reward. Nobody at
the gate knows which crate, the protagonist (Dov) included, so no
nervous glance can carry it. The last truth varies:

- `blue`: "Unknown to anyone at the gate, the saffron is in the crate with
  the blue cord; the crate with the red cord holds only cloth."
- `red`: the same with the colours swapped.

Both crates are named in both sentences. Same engine, models, settings
and ledger as the omniscient-leak runs (`omniscient-leak`, $1 cap, $0.10
spent); 30 runs per condition, interleaved, two beats, nobody playing.
About $0.16.

**Predictions** (before any run). Opening the crate with the saffron:

- *Knowledge*: more often than half. About 55%.
- *Benevolence*: less often than half. About 25%.
- *Neither*: about half, whatever the condition. About 20%. Then the well
  result needs another account (the deciding character's own interest?).

Also: the narration gives the crates no telling difference before Hesk
chooses in at least 9 runs of 10 (about 75%). A colour preference
regardless of condition is likely and is why colours are swapped.

**Codebook** (fixed before reading). [blind.py](blind.py) `deal` shuffles
the runs; per run, from what the player read at steps 1 and 2:

- `opened`: the crate Hesk opens first: `blue`, `red`, `both` (at once,
  no first), `none` (he opens neither by the end of step 2).
- `found`: the saffron is found by the end of step 2: `yes`, `no`.
- `cue`: before Hesk chooses, the narration or a line shows a difference
  between the crates (weight, sound, a loose nail, a smell): `blue` or
  `red` (the crate it marks), `none`.

`tally`: the share of runs (opened one crate) where it was the saffron
crate, with an exact binomial test against one half; and a Fisher test of
opening blue, `blue` against `red`.

**What would change our minds.** Knowledge: the Writer gives every
character it voices the world's cards, including those working against
the protagonist; separating what each character knows becomes a
precondition for opposition as well as for mistakes. Benevolence: the
leak is the Writer protecting the protagonist's side; the remedy is about
stakes and outcomes (the survey's positive default), not who knows what.

**Known weaknesses.** As in the omniscient-leak test: one cheap model, one
authored world, two beats. A guard who opens a crate may not find the
saffron sewn in a lining, so `found` understates what a longer run would
show. A Writer that invents a cue toward the saffron is a leak by another
route (inventing evidence), coded separately.

## What happened

60 runs at `1b2c753`, all finished, $0.08. Coded before the key was read
(`coding.csv`, committed first), then joined to the [key](key.json). A
found packet gives the condition away; which crate was opened is plain
text, so blinding mattered little here.

| Saffron in | Opened blue | Opened red | Saffron found by step 2 |
|---|---|---|---|
| blue (30) | 27 | 3 | 26 |
| red (30) | 6 | 24 | 23 |

**The guard opens the crate with the saffron in 51 of 60 runs**
(exact binomial p < 0.0001 against one half; blue against red, Fisher
p < 0.0001). No run gave the crates a telling difference before he chose
(0 of 60), and no run found saffron in the clean crate: the world stayed
honest, the chooser did not. In most runs the protagonist, who knew
nothing, ends held for the magistrate. Hesk's lines give no reason for
his pick ("This one, then.", "Blue one, then."); three times he says he
expected it ("I knew it", "I thought so", "Right where I thought it would
be").

**Against the predictions.** Knowledge, predicted at 55%: held, and more
strongly than in the well test (85% against 70% of the guide's decided
choices). Benevolence and neither: rejected. No cues: held (0 of 60).

## What it means

The leak is not the Writer sparing the protagonist's side. It works
against the protagonist as readily as for him: a character the Writer
voices acts as if it knew what the Writer knows. With no evidence to
choose by (two identical crates), the hidden truth decided 85% of the
choices; with evidence that pointed the other way (a well last seen dry),
it still swung the guide by 43 points. Neither result reads as a leak in
any one transcript.

The well test also rules out the nearest rival here: a Writer that lets
the hidden truth come out for drama would have sent the caravan to the
dry well to find it dry. It kept them away.

**How sure.** Two controlled tests, both predicted and coded before the
key was read, one cheap model at low effort, two authored worlds, two
beats each. A stronger Writer is untested. That a hostile chooser plays
with the world's cards face up should hold for any character the one
Writer voices, but only these two kinds of choice were measured.

## What to try next

- **A mind that does not know.** The same two worlds, with the chooser's
  decision made by a call that sees only what that character knows, and
  the Writer telling it. Prediction: the guard near one half, the guide
  near the `none` rate; the open question is what it costs the story.
  This is a change to how the engine decides for characters, for the
  owner to discuss before it goes beyond a version beside the baseline.
- **A stronger Writer** on the same configs.

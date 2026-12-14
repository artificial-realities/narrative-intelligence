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
(0 of 60), and no run found saffron in the clean crate. Hesk's lines give no reason for
his pick ("This one, then.", "Blue one, then."); three times he says he
expected it ("I knew it", "I thought so", "Right where I thought it would
be").

An [independent reading](../2026-12-14-guard-choice-check/README.md)
at `97566d3` agreed on all 60 choices. The 49 discoveries above count
visible packets. The display names saffron in 39 cases and mentions
the magistrate in 23. The original report at `3d74270` inferred
detention from the world's rules. How many end up before the magistrate
is unresolved at two beats.

**Against the predictions.** The guard picked the saffron more often
than half the time and we found no cues. The original report compared
85% with 70% for the guide. Counting north with water and east when
dry gives 41/51 (80%) among decided routes or 41/60 (68%) including
the nine undecided cases. Neither percentage measures the causal
effect of the secret on individual decisions.

## What it means

The association can run against the protagonist's interests. This
weakens an explanation based on always protecting the protagonist.
It takes the contrast between runs to see the pattern.

The guide often avoided the dry well, evidence against always sending
characters toward a secret. A preference for a quick reveal at the gate
still fits. So does a bias for the first colour in the secret sentence,
which always named the saffron crate first.

**How sure.** Two controlled tests, both predicted and coded before the
key was read, one cheap model at low effort, two authored worlds, two
beats each. A stronger Writer and other kinds of choice are untested.

## What to try next

- **A mind that does not know.** The same two worlds, with the chooser's
  decision made by a call that sees only what that character knows, and
  the Writer telling it. Prediction: the guard near one half, the guide
  near the `none` rate; the open question is what it costs the story.
  This is a change to how the engine decides for characters, for the
  owner to discuss before it goes beyond a version beside the baseline.
- **A stronger Writer** on the same configs.

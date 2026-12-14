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

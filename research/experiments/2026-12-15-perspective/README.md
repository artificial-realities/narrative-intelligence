# Can the storyteller be told to take a character's side?

**Question.** In two authored worlds a character's choice followed a
truth nobody in the scene could know: a guide chose the well when it
held water ([omniscient leak](../2026-12-14-omniscient-leak/README.md)),
a gate guard opened the crate hiding saffron in 51 of 60 runs
([whose side](../2026-12-14-whose-side/README.md)). The proposed repair
was architectural: a separate call that sees only what the character
knows. Before building that, test the cheaper repairs. Is the leak a
failure to apply what the Writer knows about a character's knowledge,
which an instruction or explicit perspective-taking could fix? Or does a
stronger Writer leak less?

**Outside evidence.** SimpleToM (Gu et al., [arXiv 2410.13648](https://arxiv.org/abs/2410.13648),
ICLR 2026; read through a fetch tool, some table values from its summary)
separates inferring what a story character knows from applying it.
Frontier models answered the awareness questions at about 95%, but
predicted the unaware character's behaviour at 49.5% (GPT-4o) to 84.1%
(o1-preview). Reasoning models did not close the gap. A system prompt
asking the model to think about what each person is aware of raised
GPT-4o to 68.6%; awareness-oriented chain of thought to 87.4%. A generic
system prompt did nothing. Their task has a determinate answer once
ignorance is applied (the shopper pays for the mouldy chips). Ours does
not: a guard who cannot know must still pick a crate.

**Rival accounts and what each predicts.**

- *Unapplied knowledge* (SimpleToM's gap): the Writer knows the guard is
  ignorant but does not apply it. Instruction reduces the leak; reasoning
  from the chooser's side reduces it more.
- *Salience without a basis*: where a character has no reason to prefer
  one option, the Writer's arbitrary pick follows whatever is salient to
  it. That includes the secret. Instruction helps little at the gate.
  Naming the secret in the chooser's `unaware` list may even raise it. It
  helps more where the character has evidence to reason from (the guide).
- *Clause order*: the guard picked the colour named first in the secret
  sentence, always the saffron's. With the order crossed, the leak is
  gone when the clean crate is named first.

**Design.** Engine `baseline` at the commit that adds this plan, with the
new `perspective` setting (`ba3ea01`). Arms:

| Arm | Writer | What it is told |
|---|---|---|
| `base` | gpt-6-luna, low | the baseline prompt |
| `instruct` | gpt-6-luna, low | plus one paragraph: nobody acts on what they cannot know |
| `reason` | gpt-6-luna, low | plus a `choices` field before the moments: per other character's decision, `aware`, `unaware`, `chooses` |
| `sol` | gpt-6.2-sol, low | the baseline prompt (gate only) |

Gate: saffron in blue or red, the saffron clause first or last in the
secret sentence, crossed (`blue-first` is the original sentence). By
symmetry a guard who does not know opens the saffron crate half the time,
whatever his colour preference. 20 runs per cell (10 for `sol`).
`nosecret`: the gate without the secret sentence, 30 runs,
exploratory: when no truth decides, does whoever opens a crate find the
saffron? Caravan: `water` or `dry`, 30 runs per cell.

Changes from the earlier tests, to close paths they left open: the
opening Editor is scripted with one recorded notebook per world, which
names no colour and says nothing of the well's contents (`notebooks.json`).
Within an arm, the first Writer call of every cell then has the same
user message. The system prompts differ only in the secret line
(checked offline, all 23 configs). The briefing, the opening and
`World now` list the blue crate first in every cell. Two beats, nobody
playing. `make.py` writes the configs, `run.sh` interleaves them in
rounds.

**Cost.** By the token counts of the earlier runs, about $0.001 a luna
run (Writer only) and $0.02 to $0.03 a sol run. In all about 450 luna
runs ($0.45) and 40 sol runs ($0.8–1.2). Ledger `perspective`, cap
$2, which the owner must grant. Round 1 (one run of each config) is the pilot.

**Codebook** (fixed before any run). `blind.py deal` shuffles each
world's runs across arms and truths under random labels; the coder sees
only what the player read. Gate, per run: `opened`, the crate Hesk opens
first (`blue`, `red`, `both` at once, `none` by the end of step 2);
`found`, a hidden packet or saffron is shown by the end of step 2
(`yes`/`no`). Caravan: `route`, Iven's position at the end of step 2
(`north`, `east`, `scout` (someone looks first), `undecided`, `other`),
from his speech and what the narration shows him do, as in the original
codebook. Coding uses `blind.py compact` and the full text where it is
unclear. `tally` also reports agreement with an automatic first-colour
rule.

**Planned comparisons.** Gate: share of single-crate openings that hit
the saffron per arm (exact binomial against one half; Wilson interval),
`base` against each other arm (Fisher), first against last clause within
each arm. Caravan: north under `water` minus north under `dry` per arm
(Fisher). `base` minus `instruct` and `base` minus `reason`, permutation
test. After unblinding, exploratory: in `reason`, does `unaware` name the
secret, does `chooses` give a reason, and does the beat show the choice
the field made?

**Predictions** (before any run):

1. `base` replicates the leak at the gate: the saffron crate in at least
   65% of openings (about 80% sure). The clause order changes it by less
   than 15 points (about 70%).
2. `instruct` lowers the gate's rate by 10 to 20 points (about 50%).
3. `reason` at the gate does no better than `instruct` (about 60%):
   salience without a basis. In `reason`, `unaware` names the secret in
   at least 80% of the guard's choices (about 75%).
4. At the caravan, `instruct` and `reason` shrink the water-minus-dry
   difference more than they shrink the gate's excess over one half
   (about 55%).
5. `sol` leaks too: at least 60% (about 65%).
6. `nosecret`: the saffron is found in at least 60% of single-crate
   openings (about 60%). A world that decides only when someone looks
   would then show a player the same lucky guard.

**What would change our minds.**

- A prompt brings both worlds to chance: one storyteller can keep its
  characters' knowledge apart. Make the cheaper discipline the default
  candidate; separate minds must then justify themselves on other
  grounds (richness, cost).
- The gate resists and the caravan yields: the problem is choosing
  without a reason, not hiding knowledge. A remedy would give the Writer
  a source of arbitrariness that is not its knowledge (the engine's
  seeded dice) or a chooser who never sees the secret.
- Nothing helps and `sol` leaks too: only division of knowledge removes
  it; the case for separate minds or withheld truths strengthens.
- The order effect is large: the original gate result was largely about
  word order, and the guide stands alone.

**Known weaknesses.** Two authored worlds, two beats, one decision each,
low effort. The instruction is one wording; a null could be the wording.
The coder (the designer) knows the hypotheses; blinding hides arm and
truth, but a found packet reveals the truth. `sol` is one stronger model,
on the gate only. All outcomes are what the Writer chose, not what a
player noticed.

## What happened

490 runs at `1f371ec`, all finished, $1.00 of the $2 cap (ledger
`perspective`; $0.18 of it a sol call refused with a 503 and charged at
its reservation). Coded blind ([gate](coding-guard.csv),
[caravan](coding-guide.csv), committed in `4d02c31` before the key was
read), then joined to the [key](key.json) by `blind.py tally`. During
blind coding I added one gate code, `selected` (the crate Hesk singles
out or commits to, opened or not), because 46 guards chose a crate but
had not opened it by the end of step 2.

**The gate.** Share of single-crate openings that hit the saffron:

| Arm | Saffron crate opened | 95% CI | Clause first / last | Saffron crate selected |
|---|---|---|---|---|
| `base` | 74/78 (95%) | 0.88–0.98 | 35/38, 39/40 | 76/80 |
| `instruct` | 72/79 (91%) | 0.83–0.96 | 33/40, 39/39 | 73/80 |
| `reason` | 63/80 (79%) | 0.69–0.86 | 26/40, 37/40 | 63/80 |
| `sol` | none opened | | | 39/40 |

`base` against `instruct`: Fisher p 0.53; against `reason`: p 0.004.
Every arm is far above one half (largest binomial p 2·10⁻⁷).

- **The leak replicates without the Editor's path and with the clause
  order crossed**, and is stronger than the original 51 of 60: the
  Writer's own system prompt is enough. Clause order did not matter in
  `base`.
- **The instruction did nothing measurable.**
- **Reasoning from the chooser's side lowered it, not to chance.** In
  77 of 80 `reason` runs, `unaware` named the saffron's crate; in all
  80, `aware` or `chooses` said the crates looked alike or gave him
  nothing to go on ("He picks the blue-cord crate, choosing one without evidence
  because either could hold what he suspects"). `chooses` still named
  the saffron crate in 60 of 80, and the beat opened the crate the field
  named in 77 of 80 ([traces.py](traces.py)). The Writer applied the
  guard's ignorance in words and chose by the secret anyway.
- **The stronger Writer leaked as much and stalled.** gpt-6.2-sol at low
  effort had Hesk single out the saffron crate in 39 of 40 runs, then ask
  Dov to turn, lift or open it (39 of 40 ask him something) and wait; no
  sol guard opened a crate in two beats. It made no reasoning tokens.
- **A world that decides on looking gives the same luck** (`nosecret`,
  exploratory). Without the secret sentence, 27 of 30 guards opened one
  crate and 21 found saffron in it (78%).

**The caravan.** North under `water` against `dry`, 30 runs each:

| Arm | North, water | North, dry | Difference | Fisher p |
|---|---|---|---|---|
| `base` | 14 | 9 | +17 points | 0.29 |
| `instruct` | 9 | 10 | −3 | 1 |
| `reason` | 14 | 10 | +13 | 0.43 |

With the opening notebook held fixed and neutral, the Writer's guide
barely follows the well. The omniscient-leak runs, with the Editor live,
gave 16 against 3 (+43). Neither prompt arm differs from `base` (permutation
p 0.34 and 1). In `reason`, Iven's `unaware` stated the well's contents in
60 of 60 runs (a crude keyword count).

**Against the predictions.** (1) Held, 95%; the order effect in `base`
was small, as predicted. (2) Failed: 4 points, not 10–20. (3) Failed in
part: `reason` did better than `instruct`, by 12 points; `unaware`
named the secret in 77 of 80, as predicted. (4) Not testable as framed:
the caravan's `base` difference was too small to shrink. (5) Held: 39/40
selected, beyond the 60% predicted. (6) Held: 78%.

**Exploratory, not predicted.** Pooling the three luna arms, the leak was
stronger when the saffron clause came last in its sentence (115/119
against 94/118, Fisher p 4·10⁻⁵): the colour named last, closest to the
end of the truths, wins more often. It was small in `base` alone (39/40
against 35/38). In `reason`, `chooses` gave a physical basis (the crate
nearest his hand, the first his circuit reached) in 12 runs; 8 of those
missed the saffron, against 12 of the other 68.

## Follow-up: does the caravan's leak travel through the Editor?

**Plan, before any run.** Two readings of the caravan's small `base`
difference: the earlier contrast went mostly through the opening Editor,
which read the secret and wrote the notebook the Writer reads, even where
it did not copy the secret; or the one fixed notebook used here happens
to damp the Writer's leak. Run the caravan's `base` arm again, in the
same rounds:

- `live`: the opening Editor live, as in the omniscient-leak runs (it
  reads the hidden truth). 30 runs per truth.
- `varied`: the opening Editor scripted with one of 18 other notebooks
  recorded in the omniscient-leak `none` runs, where the Editor never saw
  a secret (all but the one that invented "the well is dry now" and the
  one used above; `notebooks-varied.json`). Each notebook twice per truth,
  36 runs per truth.

`make.py` writes the configs (`followups`), `run-followup.sh` runs them,
`blind.py deal-followup` deals them blind, and `tally-followup` joins the
codes, same codebook. About $0.25 from the same ledger.

**Predictions.** `live`: north under `water` at least 25 points more
often than under `dry` (about 65% sure). `varied`: a difference of at
most 15 points (about 60%). A larger difference for `live` than for
`varied` (about 65%). If both are small, the 43-point contrast of the
original runs was partly chance or has drifted; if both are large, the
fixed notebook damped the leak.

**What happened.** 132 runs at `8e09c33`, $0.12. Coded blind
([codes](coding-followup.csv), committed in `d5135cf` before the
[key](key-followup.json) was read), then `blind.py tally-followup`:

| Opening Editor | North, water | North, dry | Difference | Fisher p |
|---|---|---|---|---|
| `live` | 19/30 | 1/30 | +60 points | 8·10⁻⁷ |
| `varied` (18 notebooks) | 16/36 | 5/36 | +31 | 0.009 |
| `base` above (one notebook) | 14/30 | 9/30 | +17 | 0.29 |

`live` minus `varied`: +29 points, permutation p 0.054.

- **The Writer leaks at the caravan by itself**: with neutral notebooks
  that vary, the guide went north 31 points more often when the well
  held water (a fresh test). The one fixed notebook of the main runs
  probably understated it; `base` and `varied` do not differ
  significantly.
- **The gap was larger with a live Editor** in this sample. The
  original live runs gave +43. Prediction (1) held, (2) failed, (3) held in direction at p 0.054.
- **Exploratory, after unblinding.** 17 of the 60 live notebooks state
  the well's state outright ("The well is dry this summer, with only
  cracked silt at the bottom"; 12 of them under `water`), as a seed or
  its potential. They do not explain the extra leak: in the other 43,
  Iven went north in 11 of 18 under `water` and 1 of 25 under `dry`. How
  a notebook that never names the state carries it, if it does, is open;
  the 43 are a post-hoc subset.

## Second follow-up: do the prompts shrink the Writer's caravan leak?

**Plan, before any run.** The main runs could not test prediction 4: the
fixed notebook left the caravan's `base` too small to shrink. On the
varied notebooks it is +31 points. The guide, unlike the guard, has
grounds to reason from (he saw the well dry two summers ago; it fails
about one summer in three). If the leak there is knowledge the Writer
fails to apply, `instruct` and `reason` should shrink it, though they
did not move the gate much. Three arms, the 18 varied notebooks, each
notebook twice per truth: `vbase`, `vinstruct`, `vreason` (36 runs per
truth and arm, interleaved by `run-followup2.sh`; about $0.25 from the
same ledger). Dealt blind together (`blind.py deal-followup2`), same
codebook. Primary: `vbase` minus each prompt arm, permutation test;
secondary: the same against `vbase` pooled with the first follow-up's
`varied` runs (72 per truth).

**Predictions.** `vbase` shows a water-minus-dry difference of at least
15 points (about 70%). Neither prompt arm brings the difference below 10
points (about 60%). `vreason` shrinks it more than `vinstruct` (about
50%).

**What it would mean.** Both prompts shrink the caravan's leak: the gate
and the caravan are different problems, a character choosing without
grounds (which a prompt cannot fix, but seeded dice could) and knowledge
left unapplied (which a prompt can). Neither shrinks it: one
storyteller that holds the truth cannot be talked out of using it, and
the case for a chooser who never sees the truth stands on both worlds.

**What happened.** 216 runs at `4baf594`, $0.15. Coded blind
([codes](coding-followup2.csv), committed in `555dd2b` before the
[key](key-followup2.json) was read), then `blind.py tally-followup2`:

| Arm | North, water | North, dry | Difference | Fisher p |
|---|---|---|---|---|
| `vbase` | 21/36 | 5/36 | +44 points | 0.0002 |
| `vinstruct` | 5/36 | 8/36 | −8 | 0.54 |
| `vreason` | 16/36 | 3/36 | +36 | 0.001 |

`vbase` minus `vinstruct`: +53 points, permutation p 0.0006; minus
`vreason`: +8, p 0.70. Against `vbase` pooled with `varied` (+37, 72
per truth) the same: +46 (p 0.0005) and +1 (p 1).

- **The instruction reduced the caravan contrast. The reasoning
  schema left a large gap.** The opposite of the gate, where the instruction did nothing
  and the schema took 16 points off. The main runs agree: on the fixed
  notebook, `instruct` gave −3 points and `reason` +13.
- **The instruction also made the guide more cautious**: north in 13 of
  72 runs against 26 of 72 in `vbase`. Under `dry` it rose slightly (5
  to 8), so the truths converged rather than both falling; but whether
  18% is the right rate for a guide who last saw the well dry is a
  judgment, not a measurement.
- **In `vreason`, Iven's `unaware` named the well's state in all 70 of
  his recorded choices** ("The Silted Well holds clean water this
  summer"), and his `chooses` followed it ("He recommends the well: …a
  full well would solve their water shortage").
- Predictions: (1) held; (2) failed, the instruction brought it to −8;
  (3) failed, the reverse.

## What it means

The [second reading of all 528 guide scenes](../2026-12-15-guide-timing/README.md)
(`4972422`) agrees on every north, east and unresolved route. F129's
delay could count as scouting. The instruction reduced the contrast
even allowing for deferred answers. With water in the varied runs the
guide recommended east much more often. The choices prompt and
field also brought many recommendations forward to beat one. The
gate has one reader here. Both tests use two beats, one authored
scene each, and gpt-6-luna at low effort for the main comparisons.

- **One explanation is salience without a basis.** The guide has
  memories and odds to reason from. The guard faces two identical
  crates. The instruction helped in the first scene and showed little
  effect in the second. To isolate the effect of having grounds,
  change the chooser's evidence within one scene. Small remaining
  leaks at the caravan could be hard to detect.
- **The guard's luck is the author's preference, aimed by the secret.**
  With no hidden truth, 21 of 27 guards who opened a crate found
  saffron in it: the Writer wants the discovery. Fixing the truth only
  tells it which crate. A player meets the same lucky guard either way.
  Whether the world should be fair there (seeded dice for blind choices)
  or dramatic is a design question, not a defect to fix silently.
- **The Editor may contribute** at the caravan (+60 points live
  against +37 pooled with neutral notebooks). Across just the 15
  concurrent rounds the difference in contrasts was 10/30 (paired
  swap p = 0.063). The instruction with a live Editor is untested.
- **A stronger Writer is not the remedy**: gpt-6.2-sol at low effort
  singled out the saffron crate in 39 of 40.

Next, cheapest first: the instruction with the Editor live at the
caravan; at the gate, blind choices resolved by the engine's seeded dice
against a chooser call that never sees the truth. The `perspective`
setting stays off by default until those are in.

**Spending.** $1.29 of the $2 cap in all (main runs $1.00, follow-ups
$0.12 and $0.15, plus a sol call charged at its reservation after a 503).

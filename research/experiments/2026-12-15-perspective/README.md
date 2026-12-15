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

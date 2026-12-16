# Secrets that want out: does what matters reach the player?

**Question.** [Direction 2](../../README.md#directions). In the
[director test](../2026-12-15-director/README.md) about half of the
truths that concerned the protagonist reached the player in every arm,
and the best secrets stayed buried. A secret came out when the player
dug, or when a press or front happened to send someone who held it.
Nobody wanted a secret out. The Director model's own judgement of what
matters added nothing a timer did not. So: give each secret that matters
a holder who wants it out, for their own reasons and at a cost, and
replace the Director with two rules (a timer that sends such a holder
when nobody has come, and skipped rest). Does more of what matters reach
the player, without forcing, and without the confessions reading as
convenient? And is anything lost without the Director?

**Built** (`engine/holders`, `3923e39`, offline tests in
`tests/test_holders.py`; see its README). The living engine with the
fronts World; after the plan, the World names up to six secrets, each
with a teller, why, cost, what holds them back and a first step. The
World's prompt carries this ledger. When five steps pass with no
arrival where the protagonist is and no press, a Reader sees only what
the player saw and says what of each secret is out; if nothing new,
the engine sends a buried secret's teller to the protagonist, and the
World decides what happens. The Writer reports how long the protagonist
would rest, and the engine skips it.

**Design.** 12 runs: the holders engine × the director test's three
premises × its two simulated players (`curious`, `homebody`) × two
runs each, 40 steps, gpt-6-luna for every role at the same settings.
Comparison: the director test's six `both` runs (fronts + Director),
the best arm there, same seeds and players, recorded yesterday at
`c428b68`. Genesis is sampled per run, so every run has its own truths
either way. Stage 1: one pilot (`curious-lighthouse-1`), read before the
rest; if it shows a fault I fix it and rerun the cell.

**Cost.** A `both` run cost $0.155, of which about $0.05 the Director.
Without it, plus a secrets call and a few Reader calls: about $0.12 a
run, $1.5 for the 12, about $0.25 for the judge. Ledger `holders`, cap
asked $2.

**What I will read.**

- *Blinded reading* (one reader, me, who built the engine): the 12
  holders runs and the 6 `both` runs recoded together, with random
  codes; each copy shows Genesis's truths (not the ledger) and the beats
  clipped. Coded before unblinding, per run: **stakes reached** (of the
  truths the briefing did not tell that concern the protagonist, the
  share the player was told or shown, at least in part, by step 40);
  **turns**, **longest flat stretch**, **forcing** and **contradictions**
  as in the director test; and for each secret that came out, how:
  *dug* (the player asked or searched for it), *brought* (someone came
  or spoke unasked) and, for brought ones, whether the text shows a
  reason for telling now (**convenient** if not).
- *Deterministic*: presses, rest skips, the Reader's final reading,
  cost.
- *Instrument check*: the Reader's statuses for the ledger's secrets
  against my coding of the same truths.
- *Judge* (`judge.yaml`, `judge.sh`): each holders run against its
  block's `both` run, both orders, the director test's four questions.

**Predictions** (before any run):

1. Stakes reached: holders mean ≥ 0.70, and at least 0.10 above `both`
   recoded (60%).
2. Homebody: holders mean ≥ 0.50 (both's homebody runs were coded 0.2
   to 0.6) (55%).
3. Of the ledger's secrets, the player learns at least part of ≥ 60%
   on average (55%).
4. Most of the gain is *brought*, not dug: more brought reveals per run
   than in `both` (65%).
5. Convenience is the cost: at least a third of brought reveals have no
   reason a player could see (40%).
6. Forcing: a forced beat in at most 2 of 12 runs (70%).
7. Turns: holders at least equal to `both` per run without the Director
   (sum ≥ 2 × 28 over 12 runs) (50%).
8. Judge "keep playing": holders wins more decided pairs than it loses
   (50%).

**What would change our minds.** If stakes rise and reveals read as
motivated, a structure of what matters (who wants what out) does what
the Director's judgement did not, and the next engine starts from it. If
they rise only through convenient confessions, the reasons need to be
built up on screen before they pay out (the press is too abrupt). If
they do not rise, the limit is downstream: the Writer's rule that people
answer only what they are asked, or the World not making tellers move.
If holders matches `both` on turns and flatness, the Director call can
go.

**Known weaknesses.** One reader who built it; blinding is partial
(skipped rest and teller arrivals may show the arm). Comparison runs
are a day older, read again by the same kind of reader. Simulated
players, not people. 40 steps. Two runs a cell.

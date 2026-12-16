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

**Result** (12 runs of 40 steps against the director test's 6 `both`
runs; $1.65 with pilots and judge; one reader who built it, partly
blind; exploratory). **What matters now reaches the player, mostly by
recital.** The player learned at least part of 0.80 of the truths that
concerned the protagonist, against 0.60 for `both` read again; for the
homebody, who never goes looking, 0.79 against 0.51. The Reader put 58
of the ledger's 63 secrets at part or all. But every secret brought to
the player followed a timer press of its teller, and half of the 24 read
as convenient: the teller walks in and states their truth nearly word
for word ("I hid the charter. I saw the Vale and Rusk amendments, and I
wanted the terms discussed openly before I returned it"), unasked,
while the player is counting tins. The few that read as drama came
when the press met a moment that put the teller under pressure: an
owner asked to trust the guide's route ("There's something you should
know first. I sold the reserve cask"), a scout overdue. Without the
Director the runs had fewer turns (2.8 a run against 4.5) and longer
flat stretches (9.7 beats against 7.2); the Writer asked for a rest
skip 13 times, all for the homebody, against the Director's 36 cuts.
The judge called "keep playing" even (2–2, 8 undecided) and found the
player's choices shaped less in holders (3–7). My ranking favoured
holders (mean rank 8.1 against 12.3 of 18): its best three runs were
my top three, and two of its runs were in my bottom six.
[Details](#what-happened).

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

## Pilots

**Pilot 1** (`20261216-140522-holders-curious-lighthouse-1`, at
`e53357b`, $0.098). The mechanism ran (eight readings, two presses),
but the World picked the wrong secrets: a loose aerial, a fisher's open
worry about her catch, the postmistress's wish for contact. The
keeper's real secret, that he shuttered the beacon for lights he
mistook for a distress signal, was left out. Revised (`fa3b4b5`): the
prompt says what a secret is (hidden, not an open want or a visible
fault), takes the weightiest first, and says that the one who hides a
secret is often its teller.

**Pilot 2** (`20261216-141859-holders-curious-lighthouse-1`, at
`fa3b4b5`, $0.106). The ledger now held the keeper's distress call
(she fears it sent someone into danger), the fisher who saw no vessel,
the overheating optic motor, and the shopkeeper's wrong theory. The
player read every one of them by step 28. The keeper confessed the call
at step 3 when asked what else worried her. She added the motor unasked
at step 9 after a press, with her reason ("I need your help keeping it
going"). The fault: the fisher, sent at step 18, was still walking when
the timer sent the shopkeeper at step 23. Both told their secrets in
one beat while the protagonist held a telephone line, which reads as
convenient. Revised (`1697894`): one teller at a time, no new press
until the last one sent reaches the scene (for up to ten steps). Both
pilots stay out of the count; the cell is rerun.

## What happened

Runs `20261216-14{3308,4413,4531,4550,4727,4749,4839}-holders-*` at
`1697894`; comparison `20261215-21*-director-*-both` at `c428b68`.
Coding in [coding.md](coding.md) (blind for the holders runs as far as
their arrivals allowed; I recognised five of the six `both` runs from
the director test's coding, which I had read). Measures from
`measure.py`, judge from `tally.py` (12 pairs, both orders; a question
counts only when the orders agree).

| | holders (12) | both (6) |
|---|---|---|
| stakes reached, mean share | 0.80 (curious 0.81, homebody 0.79) | 0.60 (0.70, 0.51) |
| secrets brought unasked | 24 (12 convenient) | 5 (1) |
| turns, per run | 2.8 | 4.5 |
| longest flat stretch, mean beats | 9.7 | 7.2 |
| skips (rest / cuts) | 13 | 36 |
| story time, median hours | 9.8 | 19.3 |
| my rank, mean of 18 (1 best) | 8.1 | 12.3 |
| cost per run | $0.116 | $0.157 |

Judge, holders against `both`: keep playing 2–2 (8 undecided); the
player's choices shape what happens 3–7; things that matter happen
without the player 6–1; holds together 4–3.

**Predictions.**

1. Stakes ≥ 0.70 and 0.10 above `both`: **met** (0.80 against 0.60).
2. Homebody ≥ 0.50: **met** (0.79).
3. ≥ 60% of ledger secrets reach the player at least in part: **met** by
   the Reader (58 of 63).
4. Most of the gain is brought, not dug: **met** (24 brought reveals
   against 5).
5. A third of brought reveals convenient: **met, worse** (12 of 24).
6. Forcing in at most 2 of 12: **met** in my reading, which was mostly
   of clipped beats, so it could miss a decisive line (see the
   [refusal reading](../2026-12-16-refusal/README.md)). None seen; the homebody kept
   refusing, and a keeper's first spoken words got "thanks, we're
   counting the stores now").
7. Turns at least equal to `both`: **not met** (34 in 12 runs against
   27 in 6).
8. Judge "keep playing" favours holders: **not met** (2–2).

**Where the recitals come from.** Every brought reveal in the holders
runs came at or soon after a timer press of that teller (26 presses;
two runs had none). The pressed step tells the World that the teller
"sets out to find the protagonist meaning to tell them what they know:
*the secret*, why now, the cost". The World records it as an event and
the Writer stages the event, so the secret's sentence arrives almost
as written. The press also comes at a time set by a counter, not by
the story: in the homebody lighthouse the keeper confessed at step 5 to
a woman checking bean tins, and the timer then sent someone every nine
steps. A confession with no situation around it changed nothing: she
went on counting. The tellers' own agenda steps brought almost nothing
out on their own.

**What the Director was doing.** Dropping it cost pace. Its cuts
skipped waits and nights (36 in six runs); the Writer's `rest` field
fired only for sleep, never for a curious player's waits, so the
holders runs covered half the story time and had longer flat stretches
of watching a shaft or counting stores. Its presses, timed by the same
kind of counter, produced more turns, perhaps because it pressed
fronts and errands, not confessions.

**What it changes.** A ledger of what matters, fixed once, does what
the Director's judgement did not: the stakes reach the player, even
one who never looks. Delivery is the problem: a secret that walks in
and states itself is information, not drama. The motivated reveals all
had a situation that made keeping the secret cost something now (a
route to choose, water running out, a writ read at night). So the next
version should press situations rather than tellers: bring about the
moment in which the secret bears on a decision (the teller has to
choose, or is asked to trust, or is about to be found out), and let the
confession be what they do in it. It should also never put the
secret's sentence into the step the Writer stages. Cuts need a rule
that covers waits as well as sleep (the Director's cuts did). These are
hypotheses from 12 runs read by the reader who built the engine.

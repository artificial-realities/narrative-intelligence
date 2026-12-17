# Generative Agents, personas thinking in parallel

*Started 2026-12-17. The 25-person town was stopped on 2026-12-16 because it
took about 2 hours of wall time per daytime game hour
([previous experiment](../2026-12-16-generative-agents/README.md)). The owner
asked for a faster version, checked on the 3-person town; they will run the
25-person continuation overnight themselves. Ledger `generative-agents`
($15, $12.40 left at the start).*

## What changed

- `lab/ga/parallel.py` (switched on by `parallel: N`): within a step, all
  personas think at once (perceive, retrieve, plan, choose what to react
  to), then react and execute one at a time in their order (starting a
  conversation rewrites the other persona), then reflect at once. The module
  says what this departs from: everyone thinks before anyone reacts, so a
  conversation started this step reaches a later persona one step later.
- Their code split, behaviour unchanged (3db0af8): `plan_think` /
  `plan_react`, `Persona.think` / `react`, `ReverieServer.move_personas`.
- Found on the way (0304909): every call re-read the whole budget ledger
  four times (reserve and settle, two ledgers). At 132k lines that is
  about 0.8 s a call, growing with every call. Ledgers now read only what
  was appended.

## Plan and predictions

Two 3-person days from the same seed, started together: `n3-day-seq.yaml`
(sequential, new code) and `n3-day-par.yaml` (parallel). Compared with each
other and with the three sequential days of 2026-12-16 (seeds 0 to 2):

- Wall time: the sequential day faster than 2026-12-16's 2.5 to 4 h because
  of the ledger; the parallel day faster again, but at most 3 times (three
  personas, and conversations stay sequential).
- Behaviour within the spread of the earlier days: 4 to 6 conversations,
  the party known to all three, object states about three quarters of
  memory. A difference beyond that spread would point at the change.
- Cost about $0.30 each.

Then a 30-step smoke test of `n25-cont-par.yaml` (about 5 game minutes,
cents) to measure the speed with 25 threads and see whether the provider
limits the request rate, before the owner's overnight run.

## How to run the 25-person continuation

    python -m lab.ga.run research/experiments/2026-12-17-ga-parallel/n25-cont-par.yaml

Then interview: `python -m lab.ga.interview research/experiments/2026-12-16-generative-agents/interview.yaml RUN --party --mayor --know-each-other`.

## What we found

Runs (ledger `generative-agents`, $0.55 in all): parallel day
`20261217-130836-ga-n3-day-par` (finished, $0.29, 2.8 h); sequential day
`20261217-130836-ga-n3-day-seq`, started at the same moment (crashed at
16:47 on a parser bug of theirs, fixed in 723dc86; its memory is measured at
the 15:00 checkpoint); 30-step smokes `20261217-130637-ga-n3-day-par`,
`20261217-130845-ga-n25-cont-par` and, after the perceive change,
`20261217-133153-ga-n3-day-par`.

**Behaviour: the parallel day is within the spread of the sequential ones**
(one run, one reader). 6 conversations (sequential days 3 to 6, theirs 8);
Klaus and Maria both knew of the party by 12:10; object states 75 to 77 % of
memory (before 72 to 77 %); a sensible day for each. Thoughts repeat at the
top of the earlier range: Isabella has 42 exact repeats (before 10 and 31)
and 67 to 69 % of thoughts within cosine 0.9 of an earlier one (before 45
to 65 %). One run cannot say whether that is the change or chance.

**Speed with 3 personas: little gain from threads, as expected.** To 16:45,
the parallel day took 1.71 h and the sequential 2.49 h, but it also made
fewer calls (4,000 against 5,200: fewer, shorter conversations). Per call,
the overlap is about 1.15: with three personas a step mostly waits on one
persona's chain of calls. Calls were slower today than yesterday (1.7 s
against 1.0 to 1.3 s on average for seeds 0 and 1), so wall times across
days compare poorly.

**Speed with 25 personas (30 steps only, from the saved 11:04):** 170 s,
against about 1,340 s for 30 steps in the old run's last hour there: about
8 times faster. Mean call time fell from 2.8 s to 1.1 s (mostly the ledger:
the old run read a ledger of 90k+ lines four times a call), the calls
overlapped 1.5 times, and that window had fewer calls per step. A step
waits for the longest single persona's chain (rating each event it noticed,
one after another, was the largest share) and for conversations, which
stay sequential. The event ratings are now made at once (b042224); its
effect on speed is not measured yet.

**Estimate for the overnight 25-person run** (13,293 steps to the end of
day 2): at the smoke's 5.7 s per daytime step, about 15 to 20 hours; less
if the event-rating change helps as expected, nights are faster. Rough: 30
steps of one late morning.

**A parser bug of theirs** (task decomposition cut off after "(duration in
minutes:") ended the sequential day; their validator accepts every reply,
so the parser's error ended the simulation. Fixed by skipping that line.

## What it changes

- The parallel step works and keeps the 3-person town sensible; the gain
  comes with many personas, so the 25-person run is the real test.
- The owner prefers speed over a perfect copy (Directions), so further
  speed-ups that keep the town sensible are in scope: conversations
  between disjoint pairs could be written at once; the object-state
  ratings could be dropped or cached.
- Not done: a second parallel day to separate the thought repetition from
  chance; the 25-person run's speed after the event-rating change.

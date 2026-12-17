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

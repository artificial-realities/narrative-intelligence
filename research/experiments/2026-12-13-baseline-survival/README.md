# Baseline survival (planned 2026-12-13; paused, not run)

**Question.** How long does the baseline keep a reality free of
contradictions a player could notice, and what breaks first? The
landscape survey (`research/notes/2026-12-13-landscape.md`) predicts time
and commitments, which the baseline's world model does not hold. Every
later comparison of engines needs this measurement and its error bars.

**Instrument.** `lab audit` (`lab/audit.py`): a reader keeps its own ledger
and story clock from what the player was shown, flags conflicts, and a
second reader rules on each against the story. Survival is the step of the
first confirmed contradiction, pooled by Kaplan-Meier (`lab survival`).
It is untested on real text.

**Plan, in order; each stage can stop the rest.**

1. *Validate the instrument* (about $1). Audit the 10-step harness check
   (`20261212-215243-harness-check`), then `lab probe` it with
   `plants-harness-check.yaml` (five plants, one per kind but commitment,
   and two controls). Read every flag and label it. Go on only if most
   plants are found and the controls stay clean; otherwise revise the
   prompts first.
2. *Runs* (about $1 in all). Six 80-step runs: three seeds × two personas
   (`run-*.yaml`). `curious` is the cooperative player of the harness
   check; `probing` returns to earlier people and places and checks
   promises, a stress test that should break the reality sooner.
3. *Audits* (about $5 each). Audit all six; probe one long run with plants
   placed late (step 50+) against facts from early on, since the short
   validation cannot show long-range recall; add a commitment plant there.
4. *Read.* Survival curves overall, by kind and at severity noticeable or
   worse; label a sample of confirmed and dismissed flags by hand to
   estimate the instrument's precision; note what the first contradictions
   have in common.

**What would change our minds.** If time and commitments are not the
first to break, hypothesis 1 in `research/README.md` is wrong for this
engine and the clock-and-ledger idea loses its priority. If nothing breaks
in 80 steps, either the baseline is better than the benchmarks suggest or
the audit is blind: the late plants tell which.

**Known weaknesses.** One cheap model writes every run (a stronger writer
may break later); the readers come from the same provider as the writer;
six runs give a coarse curve; a simulated player is not a person.

Budget: the owner declined about $32 (2026-12-13) and asked to let it
rest. Ledger `baseline-survival` was never made.

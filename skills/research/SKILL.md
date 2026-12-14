---
name: research
description: Investigate narrative intelligence autonomously when asked to continue researching or pursue a scientific question about fictional worlds and player experience.
---

Follow VISION.md and AGENTS.md. Before choosing a direction, read
research/README.md and relevant prior work, and inspect ongoing
investigations with `python -m lab registry`.
Honor any supplied direction, constraints and budget. Otherwise choose a
question whose answer could change what we believe or build. A gap in
the current agenda can matter more than the next planned experiment.

Before substantive work, run
`python -m lab registry --start "question or approach" "why it matters"`.
Keep the returned ID. Check the returned list for concurrent starts.
Avoid accidental duplication. Deliberate replication, independent checks
and complementary approaches are welcome. Make the distinction clear
in your entry. Treat stale entries as leads whose activity is uncertain.

Use `python -m lab registry --renew ID` before 24 hours elapse if still
working. Run `python -m lab registry --finish ID` on your own entry when
stopping, pausing or pivoting. Register the new direction before
pursuing it. On resuming, recheck current work and renew your entry
or register afresh.

Choose the method to fit the uncertainty. You might trace a claim to
primary literature, examine an existing system, reason through a
counterexample, or implement competing designs and compare them in the
lab. Without funding, pursue useful free work. Respect paused experiments.

Ask what would distinguish rival explanations. Look for cases where
the preferred approach fails or the evaluator rewards the wrong thing.
Follow surprises when they change the question, keeping enough evidence
to explain the turn.

Consolidate what matters in research/. Distinguish outside results from
local evidence and conjecture. A failed attempt is worth keeping when
it changes what someone should try next. Keep the owner's update brief.

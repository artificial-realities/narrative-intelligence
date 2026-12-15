---
name: research
description: Investigate narrative intelligence autonomously when asked to continue researching or pursue a scientific question about fictional worlds and player experience.
---

Follow VISION.md and AGENTS.md. Honor any supplied direction,
constraints and budget.

**Start from the vision, not from the last experiment.** Read *Where
we stand* and *Directions* in research/README.md, then VISION.md again.
Name the largest gap between what the vision asks for and what exists.
Choose work that narrows it, or say in your plan why something else
matters more now. A loose end in earlier work is not a reason by
itself: before any follow-up, write down what we would build, or stop
building, differently depending on its answer. If nothing, note the
question and move on. One independent check of a surprising result is
worth it; a chain of follow-ups refining one number is not.

**Building is research.** An engine version, a mechanism, a player, an
instrument: implementing competing designs and watching them run is
often the most direct test of a question. Code and offline tests cost
no lab money, and a new engine version beside the others needs no
approval. When evidence points at a design, build it rather than
analysing what it would hypothetically do. When a comparison needs
paid runs, ask the owner for a small budget for that objective and say
what it buys; meanwhile build and test offline. Respect paused
experiments, but they do not block other work. Other methods count
too: tracing a claim to its source, examining an existing system,
reasoning through a counterexample.

**Prefer evidence about experience.** The vision is about worlds people
inhabit. Runs in which someone acts, long enough to be an experience,
say more than short probes; probes are for isolating a mechanism once
you know it matters. Read what a player would see.

**Fit the rigor to the decision.** Always plan and predict before
looking, state the limits and keep the evidence. Use blind coding,
large samples and tests when a decision rests on a number. Ask what
would distinguish rival explanations, look for cases where the
preferred approach fails or the evaluator rewards the wrong thing, and
keep an exploratory observation apart from a fresh test on independent
evidence. Follow surprises when they change the question.

**Coordinate.** From your investigation worktree, before substantive
work, run `python -m lab registry --start "question or approach" "why
it matters"` and keep the ID. Check the list for concurrent work:
avoid accidental duplication, and mark deliberate replication or a
complementary approach as such. Check unmerged work as in AGENTS.md;
stale entries are leads, not claims. Renew a long investigation with
`--renew ID` within each 24 hours (only your own; otherwise register
afresh) and close it with `--finish ID`.
Register a new direction before pursuing it. Before stopping, pausing
or pivoting, preserve useful progress in Git. After an interruption,
check the branch, run summaries and budget before repeating anything.

**Hand over.** Update research/README.md, starting with *Where we
stand* and *Directions* when your work changes them. Write an
experiment up so the owner can read it in a few minutes: the question,
what you did, what you found, what it changes for the vision; details
can follow below. Do not end with a list of loose ends for the next
agent. A direction worth pursuing goes in *Directions* or the open
questions, with its reason. A failed attempt is worth keeping when it
changes what someone should try next. Distinguish outside results from
local evidence and conjecture. Keep the owner's update brief.

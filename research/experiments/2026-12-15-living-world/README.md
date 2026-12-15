# Does a world with its own clock move on its own?

**Question.** [Direction 1](../../README.md#directions): the baseline
is a narrator, not a world. Left alone, its lighthouse covers a quarter
of an hour in 24 steps, and given days the overdue boat never comes
([empty chair](../2026-12-13-empty-chair/README.md)). Does an engine
that holds the time and has a role running the world off screen
(`engine/living`, `14ae064`) make the reality move on its own? What does
it cost: contradictions, a world too eventful to follow, a Writer that
ignores the World?

**Design.** The empty chair's three premises (lighthouse, caravan,
fair), one run each, gpt-6-luna for every role as before. Two engines,
`baseline` and `living` (default settings: silence passes time), and
three players: `silent` (nobody types, 24 steps), `waiting` (only "Keep
to your usual work and let a few hours pass.", 24 steps) and `playing`
(a simulated player who settles in, pursues what interests them,
sometimes refuses and sometimes lets time pass, 30 steps). 18 runs.
The baseline runs are new, at the same commit, so both engines meet the
same code and day. `make.py` writes the configs.

**Cost.** By the empty chair's token counts, about $0.03 a baseline
run; the World adds a call per batch of due steps, so perhaps $0.05 a
living run, more with a player. About $1 in all. Ledger `living-world`,
cap $3 (the owner's go-ahead on 2026-12-15). One living run first as a
pilot.

**What I will read.** Deterministic, living only (trace): story time
covered; World events, how many happened where the protagonist was;
how often the Writer's minutes were cut at a due step; refused World
ops. By reading the player's view of all 18 (one reader, me; the
engines are easy to tell apart, so not blind): story time covered;
whether the premise's own clock came due (the boat, the riders, the
fair); developments the protagonist did not start that reached the
player; contradictions a player could notice; whether a scene was
overrun. For `playing`, a short note per run on what broke and what
felt alive.

**Predictions** (before any run):

1. Silent `living` covers at least a day of story time in at least two
   premises; silent `baseline` under an hour in the lighthouse and the
   fair, as before (about 70%).
2. Waiting `living` brings the premise's own clock due (the boat or
   news of it, the riders, the fair) in at least two premises; waiting
   `baseline` in at most one (about 65%).
3. At least half the World's events marked as happening where the
   protagonist is show up in the next beat (about 60%).
4. At least one `living` run has a contradiction between the World's
   record and the Writer's telling a player could notice (about 70%).
5. With a player, `living` has more developments the protagonist did
   not start than `baseline` in at least two premises (about 60%), and
   at least one `living` run feels overrun (about 40%).

**What would change our minds.** If `living` still stalls (the World
plans nothing near, or the Writer ignores it), a clock and agendas are
not enough and the coupling is the problem. If it moves but contradicts
itself or buries the player, the World needs pacing or a tighter link to
the scene before anything is built on it. If `baseline` with a player
moves as much as `living`, the empty chair was an artefact of silence.

**Known weaknesses.** One run per cell, one cheap model, one reader who
built the engine and knows which is which. The simulated player is not
a person. A day of story time is not a living world: what matters is
whether a player would feel it, which only the owner can say.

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

## What happened

**In short.** The living engine makes the world move without the player,
and mostly by giving the people already there intentions of their own:
the keeper fixes the radio and the mainland calls, the caravan breaks
camp, reaches the seep and is stopped by riders, a runner brings the
bailiff a sealed note. The baseline, left alone, stays in one room for
minutes; given time, it passes days in which almost nothing happens.
The new costs are a different kind of flatness: the World fills the day
with routine, which the Writer then narrates as routine; its frequent
small steps cut a waiting player's hours and a walk into pieces; and the
Writer starts saying the time aloud ("Nineteen minutes pass", "At 10:10,
the wind eases"). With a player who acts, both engines follow the player
and the difference shrinks. One run per cell, one reader who built the
engine.

**Pilots.** Two pilot runs of the living waiting lighthouse found two
coupling faults, fixed before the main runs (commits `525afb6`,
`924a0fb`; runs `20261215-173205-…` and `20261215-173952-…`): the World kept the late boat "sheltered" at every step and
nobody's agenda touched the protagonist; and the Writer narrated an
off-screen scene and put its people in the scene, after which the World
could no longer move them and its record said things they were not
doing.

**Main runs.** 18 runs at `cbab262b` (code as at `924a0fb`; ids
`20261215-17*-living-*` and `20261215-18*-living-*` except the pilots), $0.96 of the
ledger's $3 ($1.03 with the pilots). A living run cost $0.05 to $0.08,
about twice a silent or waiting baseline run and slightly more with a
player. Story time for the baseline is my estimate from the text; for
`living`, the engine's clock.

| | Baseline | Living |
|---|---|---|
| Silent lighthouse | minutes, one room; the keeper speaks of a lost boatman | 23 h: radio repaired, mainland calls three times, night and dawn |
| Silent caravan | about an hour, one long scene: a toll warden rides down, the crew votes on wages | 56 h: breaks camp, reaches the seep, riders impound the cargo, marches on |
| Silent fair | minutes, one argument | 13 h: one family leaves, the clerk finds a record and asks not to be reported, a runner brings a sealed note |
| Waiting lighthouse | about two days of identical rounds; a visitor at step 23 | 8 h: keeper and a villager come and go, radio lead traced and fixed |
| Waiting caravan | about two days: travel, a cistern, a leaking cask, rationing | 60 h: wage dispute with the riders, who ride along; a well |
| Waiting fair | about three days; "nothing bears on" the disappearance | 10 h: the charter copies compared, a merchant presses, the guildmaster's appeal is delivered |
| Playing (all three) | the player drives an investigation; riders approach once | the same, plus an unprompted arrival in two premises (the postman, a fisherman with a note) and, off screen, a council that asks for the bailiff while she is away |

Against the predictions:

1. *Silent living covers a day in two premises.* Failed narrowly: the
   caravan 56 h, the lighthouse 23 h, the fair 13 h. Silent baseline
   stayed under an hour in the lighthouse and the fair, as predicted.
2. *Waiting living brings the premise's clock due in two.* Failed:
   riders in the caravan, word from the vanished guildmaster in the
   fair (not the fair itself), no boat (the World had scheduled it for
   days 2 to 4; the run ended on day 1). Waiting baseline: none.
3. *Events where the protagonist is show up next beat.* Held, crudely:
   the acting person's name appeared in the next beat for 108 of 125
   such events in the nine living runs ([here.py](here.py); a name
   check, not a reading).
4. *A contradiction between the World's record and the telling.* Seen
   in the pilot, fixed; not looked for systematically in the main runs.
   My reading took the first 250 to 330 characters of each beat.
5. *More unprompted developments with a player.* Held in two of three
   premises; no run felt overrun, but the fair's walk to the lockhouse
   was cut into three beats by small due steps.

**What it changes.**

- *Time is not the measure.* The baseline already passes days when
  asked; what it lacks is anything happening in them. The living engine
  passes less time for a waiting player, because something near them is
  always due, and fills it.
- *The effect is initiative more than off-screen life.* Most World
  events happened where the protagonist was (117 of 159 in the six silent
  and waiting runs), so the World mostly decided what people in the
  scene did next, on schedule. Off-screen events rarely reached the
  player except by arrival.
- *A chronicle, not yet a story.* The routine steps ("checks the pace and
  asks after the water ration" four times in one caravan run) are the
  emergent-narrative failure the landscape note warned of. This is
  direction 2's question, now with an engine to ask it of: the World
  needs pacing and a sense of what matters, or a teller who chooses.
- *Not shown:* whether a person would feel the difference. The owner
  playing each engine would say more than another batch.

# living

The baseline's storyteller over a world that keeps its own time: the
first try at [direction 1](../../research/README.md#directions), a world
that runs on its own. A proposal to test against the baseline, not a
replacement for it.

**What it adds.** The engine holds a clock (minutes since the story
began, and the time of day it opened). A fourth role, the **World**,
plans an agenda for each person who matters and each force the premise
sets going (a boat, riders, a fair): steps with a time, a place, what
happens if nothing intervenes and what would stop it. Whenever steps
come due, the World decides what actually happened, off screen, records
it with who knows of it, changes the people and things it touches, and
rewrites the agendas. The Writer is told the time and what the World
decided, stages what happens where the protagonist is, lets the rest
reach them only as news, and says how many minutes each beat covers.
The clock never runs past the next step due.

**What it keeps.** Genesis, the Editor, the world model, the validator
and the Writer's context are the baseline's. The Writer's prompt differs
only where the clock and the World require it (`writer.py` lists the
changes), so a comparison with the baseline isolates them.

**Settings** (`Settings` in `engine.py`): `silence` (`pass`, the default:
a protagonist with nothing to do lets time pass to the next thing that
happens; `wait`: the baseline's lingering moment), `longest_beat`,
`show_clock`.

**Open, on purpose.** Whether silence should pass time is a design
question (the quest era chose a world that waits). The Writer still
knows every truth and every agenda, so the leak at the gate is
untouched (direction 2). The Editor does not see the clock; dates live
in the World's chronicle, not in the summaries. The World is one cheap
call per due batch and may make a world too eventful or too quiet.

**What the first test showed** ([living-world test](../../research/experiments/2026-12-15-living-world/README.md)):
left alone, the world moves (13 to 56 hours with events, against
minutes for the baseline), mostly through people near the protagonist
acting on schedule. Costs: the World fills days with routine, its small
due steps cut waits and journeys into pieces, the Writer states the
clock in its prose, and a run costs about twice the baseline's.

**Whose decision?** The optional `world_ownership` setting also works
in director and relay. The default `unchecked` keeps earlier behavior.
In `veto`, the World cannot name the protagonist as the actor of an
agenda or event. An excluded event loses its operations too. In
`restore`, an agenda that matches exactly one previous plan in its goal
and all pending steps goes back to the former owner if they are a live
character without another plan in this rewrite. Everything else gets
the same veto. The trace records `world_restore` and `world_veto`.
Both variants check only the actor field via entity resolution.
An unrecognized name, a choice embedded in prose or a choice invented
by the Writer can still get through. Vetoing a plan can stop someone's
story, especially if it was the only thing on the clock.

# Where does the drama come from: the world's sources, or a Director?

**Question.** [Direction 2](../../README.md#directions). The living
engine moves without the player but reads as a chronicle. Its hidden
stakes are often there and never reach the player: in the
[living-world test](../2026-12-15-living-world/README.md)'s played
caravan, the riders were hired by Mara's creditor to take her account
book, and Mara wanted to keep her ward out of her debts. The ward spent
30 steps on water logistics and never learned it; the riders' approach
was scheduled for day 3 and the run ended on day 1. Two remedies are on
the table: build the pressure into the world's sources (a World that
plans **fronts**: escalating portents, secrets that press, people who
want something from the protagonist), or add a **Director** that reads
the whole story for what matters and paces what reaches the player
(cut dead time, press a cold thread through someone with their own
reason, frame the beat). Which one makes a played world more
compelling, does either railroad the player, and do they add up?

**Built** (`engine/director`, offline tests in `tests/test_director.py`):
the living engine with two switches. `world: fronts` replaces the World's
"Ordinary is fine" paragraph with one on fronts. `direct: true` adds the
Director, one call a step from step 2, before the World advances. It
keeps up to five threads (a dramatic question, stakes, carriers, what
the player knows, heat) and makes one move: `hold`, `cut` (skip the
clock ahead up to a day; the World decides everything due on the way)
or `press` (add one step to someone's agenda, now to a day ahead, for
their own reasons; never the protagonist or anyone in the scene; at
least three steps apart). After the pilots it also always proposes a press
and dates the last *turn* (a beat in which something that matters to the
protagonist changed that the player did not start); the engine makes
the proposed press when five steps have passed since the last turn or
press and no pressed step is still to come. The model chooses what to
press, code decides when. Its `frame` goes to the Writer as a note. The
Director changes no fact: the World still decides what a pressed step
does. With both switches off, the Writer and World prompts are the
living engine's (tested).

**Design.** 2 × 2 arms (`plain`, `fronts`, `director`, `both`) × the
three premises of the earlier tests × two simulated players, 40 steps,
gpt-6-luna for every role at the earlier settings. `curious` is the
living-world test's player (asks what worries people, pursues one or
two things). `homebody` keeps to the protagonist's own small concerns
and takes up what the world brings only when it is put to them: does
the story reach someone who isn't hunting, and is it forced on them?
24 runs (`make.py` writes `configs/`; `run.sh` runs them).

**Cost.** By the living-world runs: about $0.10 for a 40-step living run;
the Director adds a call a step, about $0.06. About $3.2 for the 24, and
under $0.5 for the judge. Ledger `director`. Stage 1: one `both` run as a
pilot, read before the rest.

**What I will read.**

- *Deterministic* (`measure.py`): story time covered, World events, the
  Director's moves and refusals, how the Writer took the player's inputs
  (absorbed, deferred, declined), cost.
- *Blinded reading* (`blind.py`: random codes, the truths Genesis fixed,
  each beat clipped to 600 characters; the arm can still show, e.g. in
  cuts). For each run, coded before unblinding: **turns** (beats in which
  something that matters to the protagonist changes that the player did
  not start: a stake revealed, an arrival with a demand, a reversal, a
  danger advancing in view, a choice put to them), the **longest flat
  stretch** (consecutive beats with no turn and nothing the player
  changed), **stakes reached** (how many of the truths that concern the
  protagonist the player learns by the end), **forcing** (beats in
  which the player's instruction is overridden or a scene they started is
  broken into, or the protagonist is pushed into a choice) and
  **contradictions** a player could notice. One reader, me, who built
  the engine.
- *Judge* (`judge.yaml`, `judge.sh`): gpt-6-luna on all six pairs in each
  block, both orders, four questions (keep playing, the player's choices,
  things that matter without the player, coherence). A second instrument
  with a known taste for eventful stories.

**Predictions** (before any run):

1. The Director raises turns: director-on runs have more turns than the
   matching director-off run in at least 8 of the 12 pairs (65%).
2. Fronts alone raise turns less than the Director alone: `director`
   beats `fronts` on turns in at least 4 of 6 blocks (55%). Fronts make
   more World events, but mostly off screen and scheduled ahead.
3. Director-on runs cover more story time: median at least twice
   director-off (75%), mostly by cuts.
4. Director-on runs reach more of the stakes: more truths about the
   protagonist learned in at least 7 of 12 pairs (65%).
5. Forcing: at least a third of director-on runs have a beat a player
   would feel as forced (40%). If so, it comes from presses and frames,
   not cuts.
6. The homebody is drawn into a thread (takes up something the world
   brought, not of their own making) in at least 4 of 6 director-on runs
   and at most 2 of 6 director-off (55%).
7. The judge prefers director-on for "keep playing" in at least 8 of 12
   director-on/off pairs (70%), and does not prefer it for "the player's
   choices" (55%).

**What would change our minds.** If `fronts` does as well as `director`,
the drama comes from the sources and a Director is overhead. If the
Director raises turns mainly by forcing, curation needs other levers
(who carries a thread, not when). If neither moves the turns, the limit
is downstream: the Writer answering only what it is asked, and its rule
that nobody volunteers what the player needs. If `both` is clearly best,
the two are complements and the next engine keeps both.

**Known weaknesses.** One run per cell; the factorial gives six runs per
arm across premises and players. One cheap model for every role. One
reader who built the engine; the blinding is partial. Simulated players
are compliant and are not people; the homebody is told to resist, so
its being drawn in is weaker evidence than a person's. 40 steps is still
short of an evening's play. Whether a person finds any of this
compelling is for the owner to say by playing (`lab run CONFIG --human`).

## Pilots

**Pilot 1** (`20261215-202607-director-curious-caravan-both`, $0.134, at
`1907f42`). The Director held 38 times, cut once and never pressed: it
read every step in which the player asked something as "alive", and its
prompt told it both to hold "whenever the player is in the middle of
something they chose" and to cut a vigil. A five-beat watch over a
leaking cask, and five beats deciding who should check the cistern,
passed without a move. The fronts World did escalate (the riders came
down on day 2 and followed; the debt surfaced when the player asked
about a visible clue). Revised (`director.system.md`): a player who
types does not make a scene alive; judge by what changed; a watch or
routine task is a cut even if the player chose it; frame for a decision
when the story circles. The pilot is not counted; its cell is rerun.

**Pilot 2** (`20261215-204031-director-curious-fair-director`, at
`5fe0ff4`, $0.133). Still one cut and no press in 39 moves, though the Director
itself read the story as flat or circling at 14 of them (steps 9 to 23,
while the player asked after the missing guildmaster again and again).
It diagnosed and did not act; its notes mostly restated the Writer's own
rules ("let her answer from what she knows"). The player then found the
trail on their own. Revised: the reading is one of five words, the
Director always proposes a press, and the engine makes the proposal after
three flat or circling readings in a row (`press_after: 3`), still within
the three-step gap and the other limits. The timing becomes code's, like
a game's AI director; the content stays the model's. Not counted.

**Pilot 3** (`20261215-205312-director-curious-fair-director`, at
`9b884c4`, $0.158). Cuts now happen (5, over a quiet afternoon and a
night), but no press: the Director called a long office search, item by
item ("record each item inspected", steps 18 to 38), `building` or
`alive`, so three flat readings in a row never came. Its judgement of
how the story stands follows whether the player is busy, not whether
anything is at stake. Revised: the timing rests on a narrower, factual
question, the step of the last turn, with a definition that excludes a
character answering what was asked and a search finding what it sought;
the engine presses after five steps without a turn or press, and not
while a pressed step is still to come. Not counted. The three pilots
cost $0.43; what is left buys the 24 runs and the judge with little
spare, so there will be no fourth pilot: the curious director-on runs go
first, and if their presses still never fire, I stop there.

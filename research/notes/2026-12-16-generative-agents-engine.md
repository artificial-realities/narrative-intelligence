# How Generative Agents works, and what to take from it

*2026-12-16. From reading their code (`engine/generative_agents/reverie`,
imported unchanged at commit 6d2ca28, our changes after it), the paper
(Park et al. 2023, arXiv 2304.03442, read in its HTML version), their
saved one-day run of the 3-person town, and our runs
([experiment](../experiments/2026-12-16-generative-agents/README.md)).
Where code and paper disagree, both are given.*

*Changed since in our copy, 2026-12-19
([why and what it did](../experiments/2026-12-19-small-town/README.md)):
recency favours the latest memory; memories are recalled with their date;
conversations know the hour; an event still going on is stored once an hour;
each day gets its own list of plans; the notes after a conversation know where
it was held; independent calls run at once. The text below describes theirs.*

## In one paragraph

Each character is a loop that runs every 10 game seconds: look at what
is near, write what is new into a memory stream, plan the day and the
next few minutes, sometimes reflect, then take one step on a tile map.
Everything a character knows is a list of one-sentence memories, each
with a time, an importance score (a model rates it 1 to 10) and an
embedding. Whenever the character needs context, it retrieves the
memories that score highest on importance, relevance and recency. There
is no story layer, no director and no shared narrator: what happens
between people comes from where their plans put them and from who
decides to talk to whom.

## The parts

**The step.** `reverie.py` advances the world by 10 seconds per step.
For each character in turn, `Persona.move` runs perceive, retrieve,
plan, reflect and execute, and returns the next tile. A day is 8,640
steps. Characters are handled one after another, each seeing the
others' state as it was left by the previous one; all model calls are
sequential. The browser only moved the sprites: their saved run shows
that the tile it reported back was always the one the server asked for.

**The world.** A 140 x 100 tile map with four levels of address (world,
sector such as *Hobbs Cafe*, arena such as *cafe*, object such as
*counter*), made in the Tiled editor and stored as CSVs. Objects have a
state (*bed is being slept in*), set when someone uses them and reset to
idle when they leave. Characters never see tiles: they choose a sector,
then an arena, then an object from the lists their spatial memory holds,
and a path finder walks them there. This is why tiles can be swapped for
something else without touching how they think.

**Perception.** Each step a character sees the events within 8 tiles in
the same arena (a person's action, an object's state), the 8 nearest.
An event not among its 8 latest memories is stored as new, with an
embedding and an importance score. Object states count as events, and
every one but *idle* gets a model call for its importance.

**Retrieval.** Planning and reactions use the memories most similar to
the current event (by keyword strength, `retrieve`). Reflection,
conversation and the new-day summary use `new_retrieve`: a weighted sum
of recency, importance and relevance, each min-max normalised.
The paper says all weights are 1 and recency decays by 0.995 per game
hour since a memory was last retrieved (4.1). The code weights them
0.5, 2 and 3 (recency, importance, relevance), and decays by rank, not
hours: it sorts memories oldest first and gives the first the highest
recency. So the least recently used memory scores as the most recent.
Relevance and importance dominate, so the effect is muted, but recency
as the paper describes it is not what runs.

**Reflection.** When the importance of new memories sums past 150, the
character asks itself 3 questions about its latest memories, retrieves
for each, and writes 5 insights per question (15 thoughts), each with
its evidence. Nothing checks whether a thought already exists. The paper
says agents reflected "roughly two or three times a day" (4.2); in their
saved day Isabella reflected about nine times, because object states
feed the 150 as much as anything else. After a conversation each side
also writes a note for planning and a memo.

**Planning.** At the start of a day: a wake-up hour, a plan in broad
strokes, an hourly schedule, each from the character's description
(name, age, traits, *learned*, *currently*, lifestyle). The current
hour, and the next, are broken into 5-to-15-minute tasks. For each task
the model picks the sector, arena and object, an emoji, and a
subject-predicate-object triple for the action and for the object's new
state: about eight calls per task. On later days, a new-day step
summarises the previous day into a new *currently* and daily
requirements.

**Reactions and conversation.** When a character perceives another
person, it may talk to them, wait for them, or carry on. Talking needs
both to be awake, not already talking, not 11 pm, a cooldown since their
last talk (800 steps, about 2 h 15 min) and a model's yes. The model's
yes is never given: the prompt asks for step-by-step reasoning in 20
tokens, and the check looks for the words `Answer in yes or no:`, which
the template spells `Answer in "yes" or "no":`. Every reply fails five
times and the fail-safe, *yes*, decides. In our day all 5 conversations
began this way, including one where the model's reasoning had started
"there is no indication that she [would]". The same holds for their
code with any model, so who talks to whom is decided by who is near
whom and the cooldown, not by judgement. Waiting or reacting has the
same flaw with the opposite fail-safe (carry on). Once begun, the whole
conversation is written within the one step, line by line, each line by
the speaker from their own retrieved memories, up to 8 exchanges, and
both schedules are rewritten around a conversation lasting as long as it
takes to say.

**Where model calls go.** Of the 7,384 calls in our 3-person day, 42 %
(39 % of the cost) rate the importance of a newly seen event, mostly an
object changing state (*desk is being used*). Choosing a place, an
object, an emoji and the triples for each 5-to-15-minute task is about a
third; reflection (questions, insights) 15 % of the cost; the daily
and hourly plans 9 %; conversation, including the summaries and notes
after it, 5 %. Calls are sequential and take about a second, so a
3-person day takes 2.5 hours and cost $0.28 with gpt-6-luna.

## What the reference run and ours show

Details and numbers in the [experiment](../experiments/2026-12-16-generative-agents/README.md).
In short: routines are sensible and cheap; news spreads only as far as
characters happen to meet; who talks is decided by a bug; reflections
mostly restate; most of memory and of the calls are object states; an
invitation reaches the party only if its time and place were said
(one run each way).

## Keep, change, drop

*For our engines, with the vision (a world that lives without the
player) and the cornerstone idea (a core backstory per character) in
mind. Preliminary: from one 3-person town, a few days of runs and
reading their code.*

**Keep.**

- *One agent per character, with a memory stream of dated sentences*
  and retrieval by relevance, importance and recency. Simple, readable,
  and enough for a character to recall who told them what.
- *Places, not tiles.* Characters choose among named places
  (sector, room, object) and a path finder walks them. The world can
  be swapped without touching how they think.
- *The day as the unit of planning:* wake time, a broad plan, an
  hourly schedule, tasks decomposed as the hour comes. Routines read as
  sensible in every run, and the plans cost under a cent per character
  per day (a whole character-day, about 10 cents).
- *The identity fields and their nightly revision.* `innate` (traits),
  `learned` (backstory), `currently` (rewritten each night from the
  day's memories), `lifestyle`. `learned` is the natural place for a
  cornerstone; `currently` is where a day changes a person. Their code
  never revises `learned`, and that is right for a cornerstone.
- *Forking a saved town* and changing one character before running on
  (`fork_run` in our runner): this is the owner's "change characters
  and watch" experiment, and it already works.
- *The interview* as an instrument: ask each character what they know.

**Change.**

- *Encounters need a reason.* Who talks to whom is now proximity and a
  cooldown (their check always falls back to yes); when the model
  decides, it says no almost always because the prompt holds no
  motive. Give characters things they want to tell or ask (Isabella's
  invitations, Klaus's search for interviews), and let an encounter be
  the chance to act on one.
- *Agreements must become plans.* An invitation accepted in
  conversation reaches tomorrow's schedule only through a one-line
  "planning thought" and the nightly rewrite of `currently`; Klaus knew
  of the party and still had no time or place, Maria helped set up and
  went home. Make an agreement (who, what, when, where) a first-class
  thing that the next plan must honour or explicitly drop.
- *Perceive what matters.* Object states (*desk is being used*) are
  three quarters of memory, 42 % of calls, and 77 to 84 % of the
  importance that triggers reflection (45 to 59 % in their saved day,
  whose model rated them lower). Store people's actions and changes that matter; let
  objects be world state, not memories.
- *Reflection should check what it already believes* (half to two
  thirds of thoughts restate earlier ones) and could check new beliefs
  against the cornerstone: their saved run drifted Isabella from owner
  to "regular" and "employee" by such restating.
- *Respect ownership in place choice.* Maria spent the party evening in
  Isabella's apartment: one bad pick, then "stay in the current area"
  kept her there. Homes and rooms need owners the chooser can see.
- *Fewer, structured calls, run in parallel.* About eight calls choose
  place, object, emoji and triples for every task; one structured call
  would do. Characters are stepped one after another, so 25 characters
  take a day and more of wall time per game day.
- *Fail loudly.* Silent fail-safes decided every conversation start;
  our harness counts them (`events.jsonl`), their code does not.

**Drop.** Emoji and the object-state triples (presentation), embedding
every perceived state, and the 20-token "think step by step" decisions.

**Open.** Whether separate agents are worth their cost against one
mind voicing a whole town (25 characters: about $2.5 and, stepped one
after another, over a day of wall time per game day here) is not settled by this; neither is whether a
player would notice the difference.

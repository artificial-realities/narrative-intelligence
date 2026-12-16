# director

The living engine with two switches, built to ask
[direction 2](../../research/README.md#directions): where does the
drama come from? A proposal to test, not a replacement.

**`direct: true` (default): a Director.** Before the World advances
each step (from step 2), a fifth role reads everything, hidden parts
included: the truths, the agendas, what happened off screen, the recent
beats, the player's inputs. It keeps up to five threads (a dramatic
question, its stakes for the protagonist, who carries it, how much the
player knows, how close it is to a head) and makes one move:

- `hold`: let the scene play (the default);
- `cut`: skip the clock ahead, at most `longest_cut` minutes; the World
  decides everything that came due on the way and the Writer opens the
  beat after the cut;
- `press`: add one step to someone's agenda, from now to a day ahead,
  for that person's own reasons; never the protagonist or anyone in the
  scene, and at least `press_gap` steps after the last press. The World
  still decides what happens when it comes due.

The Director always proposes a press and dates the last *turn* (a beat
in which something that mattered to the protagonist changed that the
player did not start). When `press_after` steps (5) have passed since
the last turn or press and no pressed step is still to come, the engine
makes the proposed press although the move was `hold` (a "rhythm
press"). The model chooses who and what, code chooses when.

Its `frame`, a note on what the beat could turn on, reaches the Writer
at the end of *Where the story stands*; the Writer's system prompt gains
a short section on the Director (`prompts/writer.director.md`). Every
move, refusal and thread is traced (`director` events) and kept in the
state.

**`world: fronts`: pressure in the sources.** The World's prompt
replaces "Ordinary is fine" with fronts: dangers and ambitions as
escalating portents, secrets that press on whoever holds them, people
who want something from the protagonist (`prompts/world.fronts.md`).

**Off and plain** (`direct: false, world: plain`) is the living engine:
same prompts, the `director` role unused.

**Known limits.** The world model's presence flags are loose: someone
seen far off (riders on a ridge) can count as in the scene, so the
Director cannot press them by name, only the force's agenda. The
Director reads about as much as the World and costs about as much a
step. It sees every secret; whether it leaks them as the Writer does
is open.

**What the test found** ([director test](../../research/experiments/2026-12-15-director/README.md),
24 runs, one reader, exploratory). Fronts and Director together read
best and plain living worst. A [later reading](../../research/experiments/2026-12-16-refusal/README.md)
found the Writer made a decision for the player in one fronts play.
The optional [living setting](../living/README.md) `world_ownership`
tests two ways to keep the World from assigning the player an agenda.
The Director model never chose a press itself: every press was a rhythm press, and
its readings followed how busy the player was, not what was at stake.
What helped was mechanical: the timer and cuts over sleep and waits.
It cost coherence, and twice the Writer echoed the cut note in the
prose ("After the 27-minute cut").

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

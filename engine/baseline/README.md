# baseline

The engine of the quest era, without the quest and without video: a
starting point to measure against, not a proposal.

**Roles.** `genesis` turns the seed (a free-text premise) into a typed
world: places, people, things, truths, an opening scene. `writer` writes
each step's beat: a ruling on what the protagonist attempts and whether it
works, then one to four moments, with the world changes they make.
`editor` keeps memory every few steps, in line: summaries, checkpoints, a
notebook (portraits, what is alive, seeds, the world's next moves), an
understanding of the player and the marks they left.

**One step** (`engine.py`): the player's inputs go into player memory;
the Writer writes the beat; the validator applies it moment by moment
(only validated changes reach the world); the Editor runs when due. The
step returns the beat as prose.

**Inherited assumptions, all open to question.** One protagonist whom the
player guides; progression as discrete beats of a few moments; one
location in focus at a time; memory as rolling summaries plus checkpoints,
with a past record recalled when an entity comes back; the world's
canon fixed at genesis; no story clock.

**Known weaknesses from the quest era** (seen in play, not measured):
characters hand out unasked hints, stall at a decision or repeat a line;
journeys take the wrong time when places lack distances; long runs were
never tested.

Settings: `Settings` in `engine.py`.

# Inherited from the quest era

What earlier work leaves us, as observations from play, not measurements.
Treat each as a hypothesis to test, not a fact. The code it comes from is
at tag `quests-final` (Nov-Dec 2026) and, further back, at
`research-archive` (Freedom from Finality).

## The baseline's design, and why it was that way

- **The model proposes, code validates and applies.** Only the validator
  changes the world model. This kept the world consistent through long
  films, but it also means the world holds only what the Writer remembered
  to write as an op.
- **The player guides one protagonist** and never narrates the world
  (owner's choice, 2026-11-28: "a pretty lady shows up" was refused; side
  trips were allowed by a "generous world" instruction).
- **Player memory keeps facts apart from interpretations**: what was typed
  and what the story did with it, then readings that must cite the inputs
  they rest on.
- **Memory is layered**: recent beats word for word, summaries of the last
  Editor runs, the story since the last checkpoint, the story so far, and
  a past summary brought back when someone from it is in play again.
- **Models then**: one fast model for both roles (Writer at low reasoning
  effort, Editor at none), chosen for latency during live video. Without
  video, latency matters less; this choice should be revisited.

## Observed in play, never measured

- Characters volunteer hints nobody asked for, which flattens any secret.
- Characters stall at a decision ("are you sure?") or repeat a line.
- Journeys take the wrong time when a place's distance is not written down.
- Scoring counted promises and plain talk as deeds (scoring is now gone).
- Two instructions together fixed interruptions: "one thing at a time" in a
  scene, and a question waits for the player (ask, ask again once, give up).
  After that, text films showed no interruptions.
- Long films and pacing were never examined; no run longer than about a
  hundred clips (some ten minutes) was read closely.

## Video, for when presentation comes back

Clip-by-clip video (LTX-2.5, continuing from the last frames) shaped much
of the old engine: cuts, framing, a static camera, short dialogue. It also
showed that the picture repaints characters when the prompt and the frames
disagree. None of that is in the engine now, by design: the engine should
not be built around a presentation format.

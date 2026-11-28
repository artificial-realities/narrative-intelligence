# Blueprint

The agreed plan for turning this repository (a copy of Freedom from Finality)
into the new project. It is written group by group, one aspect of the project
per section, and each section is only filled in once the owner and Claude
have agreed on it. Every group is now **agreed**: this file is the guide for
transforming the codebase, and group 8 holds the order of work.

An earlier proposal, `docs/quest-architecture.md`, was written before any of
this was agreed; stage 1 deleted it (it is in the git history).

## How to read a section

- **Status:** `not started` · `in discussion` · `agreed`
- **Decisions:** what we settled on, and why.
- **Open questions:** what is still undecided.

## Progress

| # | Group | Status |
|---|-------|--------|
| 1 | The experience | agreed |
| 2 | What a story is made of | agreed |
| 3 | The storytelling engine | agreed |
| 4 | Player interaction | agreed |
| 5 | Picture and sound | agreed |
| 6 | The product around the film | agreed |
| 7 | Business and delivery | agreed |
| 8 | Transforming the repo | agreed |

---

## 1. The experience

What a viewer actually gets and why it's fun: what a story is, how long it
lasts, whether and how it ends, and who the viewer is in it. Every other
group depends on this one.

**Status:** agreed

**Decisions:**

- **A catalog of short, game-like quests** built on FFF's technology
  (live-generated film steered by typing). The goal is fixed, the method is
  open. FFF's endless film is what this project changes: here the story has a
  goal and it ends.
- **Starting a quest:** the player picks one from the catalog. Pre-rendered
  intro clips show the world, the goal and the stakes, then live play begins
  with no loading in between.
- **The player guides the protagonist on screen** and tells them what to do; in
  effect the player becomes the protagonist.
- **The player can try anything**, except what the content policy rules out.
  The world reacts honestly: a wild plan can work but usually won't, and a
  sensible plan can fail. The story must be able to say no. This is the
  central shift from FFF, where the Writer is built to say yes to the viewer.
- **The film runs continuously.** When the protagonist has nothing to do, they don't
  stop the film: they linger in the moment and wait for the player.
- **Every quest ends** in a win or a loss, and winning should be hard.
- **Objectives on the way:** a quest can have objectives that lead to the win
  (the knight needs the magic sword before facing the dragon), and some can
  be hidden.
- **Each quest has its own pressure:** days ticking down to a deadline, or
  another mechanism that suits the story.
- **Length varies by quest:** some short and simple, others longer.
- **Very varied quests eventually, but one first.** The first version is one
  quest, built until the whole game loop works (play, win, lose). More quests
  come after.
- **The protagonist always tries what the player says**, in their own manner (a
  knight does it knightly), and the world decides whether it works. The protagonist
  is the player's hands; the world is the opponent. A quest may give the protagonist
  a quirk (slow, clumsy, hungover) but never a veto, so a loss is the
  player's, not the protagonist's.
- **The story clock moves with what happens on screen**, so a lingering protagonist
  costs little story time. A quest can choose that the world doesn't wait
  (the dragon draws closer, the guard comes back): the protagonist waits, the world
  may not.
- **Each objective is either a hard requirement or the intended path**,
  chosen by the quest's author. A hard requirement is backed by a world rule
  ("only the sword can pierce its scales"); for the rest, any method that
  achieves the same thing counts.
- **Hidden objectives are always discoverable**: the story drops hints a
  careful player can find (a villager mentions the sword, a scorched shield
  lies in the road). A rushed player can miss them, and a loss teaches
  something for the next try.

- **Each quest has its own score**, themed to it (knightliness for the knight
  quest). It makes how you play count, not just whether you win, and is a
  reason to replay. Winning is worth the most; good deeds along the way add
  points and bad ones take them away. **A loss keeps its points**: a hard
  quest that few complete still gives everyone a score. The score is in the
  first quest from the start.

**Later, not in the first version:** a shared leaderboard per quest (needs
hosting and accounts), and speed as part of the score (speedruns).

---

## 2. What a story is made of

What is authored ahead of time and what is generated live: the per-story
definition, world rules, tone, the opening, how much variety a replay has.

**Status:** agreed

**Decisions:**

- **What decides the win or loss is fixed by the quest's author**: the goal,
  the objectives and where they are, the world rules, the deadline, and how
  you lose. Everything else is invented live: side characters,
  conversations, events, jokes. The fixed parts are the rules of the board
  game; the live parts are the play.
- **The owner writes every quest**, with Claude's help, never just
  generated. Quality is the point: nobody plays a boring quest. A quest is
  one file, and the first one also becomes the template.
- **The intro is made with the engine itself**: scripted, rendered once and
  saved. Every playthrough continues live from the intro's last frames, so
  the image the intro ends on is where the protagonist stands when the player takes
  over.
- **Every playthrough starts the same**: the fixed parts are identical, so
  players can learn from a loss and compare with each other. Randomised
  details (weather, side characters) can come later.
- **The first quest is the knight and the dragon**, kept fun and not too
  serious.

- **The author describes the world's truths, not the solutions.** The quest
  says what is true about what stands in the way (the dragon's scales turn
  any blade but the magic sword; its belly is soft; it is terrified of mice),
  and any plan that uses those truths can work, planned or not: a bazooka at
  the belly works, because an explosion is not a blade. This is systemic
  design, as in Breath of the Wild or immersive sims.
- **A wild plan is paid for within the world.** The world's rules decide what
  exists and what it costs to get: in a silly quest a confused wizard might
  summon a bazooka, at a price. Every shortcut becomes its own small quest,
  so winning stays hard. The truths, rules and hints are where the author's
  creativity goes.

---

## 3. The storytelling engine

The LLM roles, what each one knows, how the story keeps its shape, and how
the work is split between code and LLMs.

**Status:** agreed

FFF's engine carries over: the Writer writes each beat live, the Editor keeps
memory and the notebook off the critical path, and code validates and applies
what they propose. What changes is that the story now has rules and a
scoreboard.

**Decisions:**

- **The Writer rules before it narrates.** One Writer call, as in FFF, but
  its output first states what the protagonist attempts, whether it works, and which
  of the world's truths decide that; only then the clips. Its brief changes
  from a storyteller serving the viewer to a fair game master: the world is
  honest, not kind. Leniency is tested with text films, and a separate judge
  is added only if the Writer proves too generous. Research behind this: AI
  game masters are known to accept story-breaking actions (ChatRPG v3,
  CEUR-WS Vol-4097 paper 7); a separate AI judge is biased toward agreeing
  too (Farzi et al. 2026); and a judge call before the Writer would add
  latency to every input.
- **Code owns the quest's scoreboard**: which objectives are done, the story
  clock and the deadline, and the outcome (ongoing, won, lost). The Writer
  claims progress with the evidence on screen; code checks the mechanics (no
  win while a hard requirement is unmet, the deadline ends the quest by
  itself, a finished quest stays finished). Code never judges story quality.
- **Secrets come out only through the world.** The Writer sees the truths,
  the hidden objectives and the hints, marked secret: a villager can mention
  the sword, but the narration never says "you need the sword".
- **The story follows the protagonist** and the camera stays with them; FFF's "no
  protagonist" rule goes. Other characters still want things and act on
  their own, because the world is the opponent.
- **The Editor gains two quest duties**, off the critical path: the world's
  own moves in quests where the world doesn't wait, and tracking which hints
  the player has seen or missed, so a missed hint can return naturally.
- **Deeds are judged by the LLM against the author's scoring guide**, the
  same idea as truths over solutions. The quest describes what earns and
  costs points and how much (small, large and huge good deeds, and bad ones,
  with examples); it does not list every deed. The Writer claims a deed with
  its evidence and picks its tier, never a number; code turns tiers into
  fixed points and applies the limits that keep it fair (the same deed counts
  once; repetition is not new merit). Every scored deed goes into a **deed
  log** in the quest's state, owned by code: the deed, its tier and points,
  and the clip it happened in. The Writer sees the log at every beat, so a
  deed already done earns nothing the second time, and the log is what the
  end card and a future leaderboard show. Typing "give me points" does nothing:
  input instructs the protagonist, not the game. Every deed and its points are shown
  to the player, so the score is never a mystery.

---

## 4. Player interaction

When and how the viewer steers, how their input is interpreted, what happens
when they try something that doesn't fit the world, and how they know how
they're doing.

**Status:** agreed

**Decisions:**

- **Two kinds of input, in plain words:** actions for the protagonist ("climb the
  tree") and lines for the protagonist to say, in their own voice. Input aimed at
  the game rather than the protagonist ("give me points", "you're an AI") gets a
  puzzled, in-character reaction and changes nothing.
- **The protagonist carries out an instruction until it is done, or until a moment
  that needs a decision** (a fork, a danger, someone speaking to them), then
  lingers and waits. The protagonist never makes a big choice alone. Travel can be
  a cut, so nobody watches a long walk.
- **The player can interrupt at any time**, as in FFF: the protagonist switches to
  the newest instruction, which reaches the screen about two clips later.
- **The clock (if the quest has one) and the score are always on screen**,
  with a short pop-up per deed ("+ Saved the chicken"). Objectives are not
  listed: remembering what you've learned is part of the game. The end card
  shows won or lost, the final score with every deed from the deed log, and
  the story time taken.

---

## 5. Picture and sound

The video pipeline, the clip shape, character consistency, pre-rendered
parts, and what changes from FFF.

**Status:** agreed

**Decisions:**

- **FFF's video pipeline carries over unchanged**: LTX-2.5, 6-second clips
  at 512×288, each clip continuing from the last 9 frames of the one before,
  and all sound (voices included) rendered by the video model.
- **The intro is curated**: several takes of each clip, the best one kept,
  rendered with exactly the live settings so the switch to live play has no
  seam. It is the player's first impression, so it gets the most care.
- **The knight quest is live action**, played straight while ridiculous
  things happen. Its style lives in the looks, as in FFF (a style paragraph
  caused problems there); it is checked on the GPU when the intro is made.
- **Few recurring characters, carefully written looks.** FFF still saw small
  drift (a hat or hair change) in 7–9% of clips with short looks restated on
  every clip. Per-character reference images are a later GPU experiment,
  only if drift spoils the quest.
- **The overlay and end card are drawn by the page**, on top of the film,
  never rendered into it; a deed pop-up may have a small chime from the
  page. The epilogue after a win or loss is rendered live like the rest.

---

## 6. The product around the film

Catalog, replay and checkpoints, saving progress, and the page itself.

**Status:** agreed

**Decisions:**

- **The front door is a catalog page**: one card per quest (title, still, a
  one-line premise, the player's best score). Built as a catalog from the
  start, even with one quest, so a new quest is just a new file.
- **A playthrough can be stopped and continued**, saved after every clip as
  in FFF, with the clock and score where they were. Starting over is a
  separate Restart.
- **No checkpoints or rewinding.** A loss means starting over: rewinding
  every mistake would empty both the loss and the score. A practice mode
  with checkpoints and no scoring could come later.
- **Play again after the end card**, and the intro can be skipped once seen.
- **Each playthrough starts fresh.** Nothing carries over between
  playthroughs except the player's score history (each past playthrough's
  outcome, score and deed log). FFF's lasting memory of the viewer goes;
  within a playthrough the Editor can still notice how the player plays.

---

## 7. Business and delivery

Free and paid, cost per playthrough, and hosting for many viewers (FFF runs
on one machine, localhost only).

**Status:** agreed

The product side waits until the game is very cool and properly working.
These are the facts and constraints to carry until then.

**Decisions:**

- **The first version runs like FFF**: the page on the owner's computer, a
  GPU rented only while playing. The goal is to prove the game loop (win,
  lose, score), not to serve strangers; real hosting is the step after.
- **An idle player pauses the film.** After about 2 minutes of the protagonist
  lingering with no input, the film pauses itself ("Paused, type to
  continue"). The one exception to "always continuous", purely a cost guard.
- **Hosting for many players is decided later**, but the first version must
  not block it (no assumption that there is only ever one player).
- **Pricing is decided later**, once the game is fun and hosting costs are
  known. Every playthrough costs real money, so "buy once, replay forever"
  fits poorly; credits, a subscription with a play allowance, or pay per play
  fit better.

**Facts (FFF, October 2026):** a rented 80 GB GPU costs about $2.50–3 an
hour from rental to shutdown, and startup (5–20 minutes) is billed; OpenAI
costs about $0.50 per hour of film; one video server holds one session, so
one player per GPU today, though an H200 renders a 6-second clip in 2.8 s
(about two players' worth); a 15-minute quest costs roughly $0.75–0.90 on a
dedicated GPU, plus idle time. The model is about 72 GB and takes minutes to
prepare, so a GPU cannot be started when a player clicks: hosting needs warm
GPUs, a queue, set play times, or several players per GPU.

---

## 8. Transforming the repo

What to keep, delete and rewrite, which conventions in AGENTS.md change, and
the order of the work. This group turns the decisions above into steps.

**Status:** agreed

**Decisions:**

- **The code is changed in place, not rewritten.** The engine, the video
  pipeline, saving and the page work; most of this blueprint is added (a
  quest file, the scoreboard, rulings, endings) or a changed brief (the
  prompts). A rewrite would throw away measured fixes.
- **The project is called "Artificial Realities"** (renamed from "working title" by the owner, November 2026).
- **Realities hold quests** (the owner, November 2026): a reality is a world (places, cast, things, truths, rules, tone); each quest in it picks its protagonist from the cast and adds what is its own. Quests are independent (nothing carries over between them), all open, and the front page lists realities, then a reality's quests.
- **Cleanup:**
  - Delete `docs/quest-architecture.md` (this blueprint replaces it) and
    `frame_zero.json` / `frame_zero.png` (a quest folder replaces them).
  - Rewrite `README.md`, `AGENTS.md` and `docs/ARCHITECTURE.md` for the new
    project; "viewer" becomes "player".
  - Keep `SETUP.md` (the guide to renting the GPU), reframed later.
  - Keep `docs/decisions.md`: its evidence (drift, cuts, model choice,
    costs) still grounds the design. A note says the early entries are
    FFF's; new decisions go below them.
  - The `story-map` branch is deleted (no checkpoints).
- **Conventions in AGENTS.md that change:** every quest ends in a win or a
  loss (not "the story never ends"); the story follows the protagonist (not
  "nobody is"); input is an instruction to the protagonist, judged honestly by the
  world (not a suggestion to the storyteller); the quest folder holds
  everything specific to a story (not Frame Zero); playthroughs and score
  history (not one lasting story per viewer). Unchanged: the LLM proposes and
  code applies, no code judges story quality, localhost by default, the
  rules on paid calls and GPUs, no test suite.

**Order of work.** Free steps first, paid text films next, the GPU last. Each
stage ends with `ruff check .` and its docs updated.

| Stage | What | Cost | Done |
|---|---|---|---|
| 1 | **Reframe the docs**: AGENTS.md, ARCHITECTURE.md, README for the new project; viewer becomes player; the conventions above; the cleanup above | free | yes |
| 2 | **The quest file format, and the owner writes the knight quest** with Claude's help: truths, world rules, objectives (required or not, visible or hidden), hints, scoring guide, clock, protagonist, cast and their looks | free | yes |
| 3 | **The scoreboard in code**: clock, objectives, outcome, deed log and points (tiers to fixed points, once per deed); the Writer's new output (ruling, claims, deeds with tier, time passing); the validator's checks | free | yes |
| 4 | **The prompts**: the Writer as a fair game master (ruling first, the protagonist at the centre, input as instruction, lingering, secrets out only through the world, hints); the Editor's quest duties (the world's own moves, hints seen and missed) | free | yes |
| 5 | **Endings, the idle pause, and playthrough saves**: a win or loss leads to a live epilogue and the end card; saves per quest with score history, replacing FFF's single lasting story and the viewer's lasting memory | free | yes |
| 6 | **The page**: catalog, overlay (clock, score, deed pop-ups), end card, Stop and Continue, Restart, Play again | free | yes |
| 7 | **Text films of the knight quest**: does the honest world hold, do win, loss and deadline work, is scoring consistent; tune the prompts; record what decides the design in decisions.md | paid, small, owner's OK for each run | two rounds |
| 8 | **The intro**: script it, render takes on the GPU, keep the best; live play continues from its last frames; skip once seen | GPU, owner's OK | yes |
| 9 | **Full video playthroughs** of the knight quest | GPU, owner's OK | first two |

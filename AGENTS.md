# AGENTS.md: working on Artificial Realities

Project facts and rules for coding agents (and humans): what this is, how it works, the repository map, the commands, the rules on paid calls and rented GPUs, and the conventions. Why it is built this way, with the numbers, is in [docs/decisions.md](docs/decisions.md). The code's module docstrings say the rest.

**Someone wants to set it up and play?** Walk them through [README.md](README.md#setup), with two rules: they paste their keys into `.env` themselves (never read, print or copy that file; `check` says whether a key works without showing it), and money needs a yes (tell them the price `server/vast_run.sh check` prints and wait for a clear yes before `up` or a film, every time). Keep it short and friendly; you run the commands, they do the sign-ups and the keys.

## What this is

**Artificial Realities** is a catalog of realities, worlds each with its own places, people and rules, and in each reality short, game-like quests, each a film made live while the player watches. Quests in one reality share its world and are otherwise independent: each starts from the reality as written, and nothing carries over between them. The player guides the protagonist on screen by typing (what to do, what to say), the protagonist tries it in their own manner, and the world decides honestly whether it works: a wild plan can work but usually won't, and a sensible one can fail. Every quest ends in a win or a loss, has its own pressure (a deadline, or something else that suits it) and its own score. The first reality is Bramblemoor, a little medieval kingdom in live action, and its first quest is a knight and a dragon.

It is built on the engine of Freedom from Finality (FFF), an endless film steered by typing. Two LLM roles carry over: **Writer** (the creative voice and, here, the fair game master: one beat per call on the critical path) and **Editor** (memory and intuition, off the critical path on a slow clock). They write the story over a typed world model; a deterministic engine validates and applies what they write; LTX-2.5 renders each 6-second clip, with its sound, just in time on a GPU server. The orchestration is one mechanism under exploration, not the definition of the project: treat it as replaceable.

**Where the work stands.** The quest layer on FFF's engine is built and has played: the scoreboard, rulings, endings, saves, the page, prompts tuned in text films (Writer at `low` reasoning), the knight's intro rendered on a GPU, and two video playthroughs. What is still open is at the end of docs/decisions.md. Bramblemoor and its dragon quest are drafts for the owner to rewrite; re-render the intro (`main.py intro`) after.

`configs/video.yaml` is how it is played (it needs the LTX-2.5 server on an 80 GB NVIDIA GPU, best with the client on the same machine). `configs/text.yaml` is a testing tool, never for players: the story as text, no GPU, only an OpenAI key, played in its own test folder under `logs/`, never the player's.

## Repository map

```
main.py                    # check | play (the page: the catalog, a quest, Begin or Continue) | adopt | intro
                           # (status, show, render, keep); --config, --saves, --realities, --quest, --clips, --log-dir,
                           # --host, --port
src/
  app.py                   # the session: the open quest, Begin or Continue, Stop, Restart, the idle pause, the end
                           # card, a stop with no page open
  saves.py                 # the player's saves: each quest's score history and current playthrough, the lock, adopt
  playthrough.py           # one playthrough on disk: begin, resume, commit as of each aired clip, crash recovery,
                           # its score record when it finishes
  runner.py                # run_live: the film loop (the intro first, just-in-time render, the player's
                           # interrupts, commit on air, the ending and the idle pause)
  intro.py                 # a quest's intro: its prompts, rendering takes and keeping the best, playing it
  engine.py                # Engine: plan a beat, emit its clips, roll back, the epilogue, the Editor clock
  agents/                  # writer.py (BeatPlan per beat), editor.py (EditorUpdate)
  prompts/                 # writer.*.md, editor.*.md, policy.md (the content policy, the same in every quest)
  story/                   # typed world model, the quest's scoreboard, the player's memory (player_memory.py), schemas,
                           # validator (per clip, scoreboard included), context assembler, prompt compiler
  models/                  # config (Config, every field commented), quest (Quest: the quest file, checked)
  i2v/                     # the renderer boundary, the LTX-2.5 HTTP client, the clip shape
  llm/                     # the OpenAI backend
  playback/screen.py       # Playable + Screen: the loop's boundary to the page
  web/                     # WebScreen (aiohttp: SSE, catalog, open/play/restart/stop, /input, /skip, stills, clips) +
                           # page.html (the catalog, the film, the clock and score, deed pop-ups, the end card)
  preflight.py             # setup checks (`main.py check`)
  util/                    # durable writes, media probe, prompt loader, transcript, timing log
configs/                   # text.yaml · video.yaml
realities/<id>/            # a reality: reality.yaml (its places, cast, things, truths, rules, tone) and quests/
realities/<id>/quests/<q>/ # a quest in it: quest.yaml (goal, protagonist, start, clock, objectives, hints, scoring,
                           # the intro's script, and what it adds to the reality), its images, its rendered intro
                           # (intro/); bramblemoor/ and its dragon quest are drafts to be rewritten
docs/decisions.md          # why it is built this way, with the numbers (FFF's first, then this project's)
server/                    # the LTX-2.5 server for the GPU box, and vast_run.sh to rent one (below)
saves/                     # the player's saves (git-ignored, personal): see src/saves.py
logs/                      # technical run output (git-ignored): films/<id>/, test-saves/
```

## Commands

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt                    # runtime + ruff
ruff check .                                           # lint (rules in pyproject.toml)
python main.py check                                   # the setup, the quests and the saves, no paid calls;
                                                       # probes the LTX-2.5 server's /health (free); exit 1
                                                       # names what is missing
python main.py check --config configs/text.yaml        # the same without a server (text, for testing)
python main.py intro show --quest realities/bramblemoor/quests/dragon   # the intro's prompts (free); `status`

# Paid once a film starts: these call OpenAI (see the rules below)
python main.py play                                    # the page at http://127.0.0.1:8765/; a film (video)
                                                       # starts when Begin or Continue is pressed
python main.py play --config configs/text.yaml         # testing: the quests as text, in logs/test-saves

# Needs the LTX-2.5 server (a rented GPU: see the rules below)
python main.py intro render --clip 1 --takes 3         # takes of an intro clip, each with a strip of its frames
python main.py intro keep --clip 1 --take 2            # keep one; the next clip's takes continue from it
```

`--clips N` bounds each film; Stop ends one (as do the quest's epilogue, the idle pause and a minute with no page open), Ctrl+C the session. Python 3.11+. There is no formatter or type checker; don't reformat files you aren't changing.

## Secrets and configuration

- Secrets are environment variables, from the shell or from `.env` in the repo root (`.env.example` is the template). `.env` is git-ignored. `OPENAI_API_KEY` is required for every config; `HF_TOKEN` is for the GPU machine (the gated weights); `VAST_API_KEY` only for `server/vast_run.sh`; `LTXV_SERVER_URL` overrides the config's server address.
- **Never print, log, commit, echo or paste a key or the contents of `.env`.** `python main.py check` reports only whether a key is set. If one is missing, tell the human where to create it and to put it in `.env` themselves.
- Everything else is in the config YAML (`Config` in `src/models/config.py`; an unknown key is an error) and the quest file (`Quest` in `src/models/quest.py`; an unknown key is an error too). Both roles are `gpt-5.6-luna`, Writer at `low` reasoning and Editor at none; don't switch models without the owner's agreement and a real test.

## How it works

**The design.** A reality is a world; its quests are independent stories in it. Each quest has a fixed goal and an open method: the author fixes the goal, the objectives and where they are, the world's truths and rules, the deadline and the ways to lose, and how deeds score; everything else (side characters, conversations, events, jokes) is invented live. The player guides the protagonist, who always tries what they say, in their own manner, and never makes a big choice alone; the world is the opponent and answers honestly, so the story can say no. Every playthrough starts the same, so what a player learns from a loss counts, and only the score history carries over. A loss keeps its points; winning is worth the most.

**A beat, then its clips.** Writer is called once per beat (1-4 clips of 6 s): a cached system prompt (its craft, the content policy, the quest as written with its secrets marked, the output contract) and a user prompt (the quest now: clock, objectives, deed log, hints' standing; Editor's notebook; the world as it is now; the player's inputs and how the story took them; the story's past; the recent clips; where the picture is). It returns a `BeatPlan`: first its `ruling` (what the protagonist attempts, whether it works, which truths and rules decide it, whether they then wait for the player), then the clips, each with its world changes (ops) and its claims (time skipped, objectives done with evidence, deeds with kind and size, an ending with a way to lose). `src/story/validator.py` checks the beat (one re-ask on a hard violation) and applies it clip by clip as each is emitted; `src/story/compiler.py` turns each clip into the video model's prompt. The player's input cuts the beat in progress short, and Writer writes the next beat from it at once (it reaches the screen about two clips later); a beat that answers an input is kept to two clips, and the next one is told what it carries on.

**Code owns the scoreboard** (`src/story/scoreboard.py`, in the world model, so a clip that never airs takes its claims back): the story clock (each clip adds its length, a cut to later adds the minutes Writer claims, at most a day), objectives done, the deed log (the Writer picks a tier against the quest's scoring guide; code turns it into fixed points and counts each deed once), and the outcome. Code checks only the mechanics: no win while a required objective is not done, a loss must name one of the quest's ways to lose, the deadline ends the quest by itself (at the deadline's time), and a finished quest stays finished. After a win or loss, one epilogue beat closes the story, then the end card.

**Editor** runs off the critical path, every ten clips and soon after the player types, and never holds the picture. It summarises the story (summaries, checkpoints, the story so far), keeps the notebook (character portraits, what is alive, seeds, intentions, and the world's own moves when the quest says the world does not wait), tracks which hints the player has seen or missed, and keeps an understanding of the player and their marks, within the playthrough only.

**The world model** (`src/story/world.py`) is the system of record: entities (characters, props, locations) with ids, looks, one line of `state` prose, presence and place; the scoreboard; the open inputs; the notebook; the recent clips. Only the validator mutates it.

**The film loop** (`src/runner.py`): a producer plans and renders just in time (each render fired its estimated time plus a buffer before its clip is due) and a consumer hands clips to the page, whose server holds each for its length: the server is the clock. A playthrough's first film plays the quest's intro while the producer builds its lead. The film pauses itself when the protagonist has waited about two minutes with nobody typing, stops a minute after the last page closed, and every aired clip is committed to the saves (`src/playthrough.py`), so a film stopped anywhere resumes from the last clip the player saw.

**Picture and sound.** LTX-2.5 renders each clip with all its sound, voices included. Every clip is conditioned on the last 9 frames of the one before (a playthrough's first on the intro's last frames, or the quest's first picture), so the film is one continuous picture; the saves keep only those frames. A cut repaints the picture (and can repaint faces), so the Writer cuts only to change place or reveal. Style lives in the looks: "real" and "photorealistic live action" keep a live-action reality from turning into a cartoon. The page draws the clock, score, deed pop-ups and end card over the film, never into it.

**The intro** (`src/intro.py`) is a script of clips in the quest file, compiled like live clips, rendered once on the GPU (`main.py intro`: takes per clip, the best kept, each continuing from the last kept), and kept in the quest's `intro/` folder. It is used only while every clip's prompt still matches the script; its first clip can render from words alone.

**The GPU server** (`server/ltx2_server.py`) holds the distilled LTX-2.5 (8 steps, unguided, fp8, compiled; the full recipe made figures drift) resident on an 80 GB card, at 512×288 and 24 fps, and keeps the sliding window: a session starts from the reference image, from the client's saved frames, or from the prompt alone (`text_only`, for an intro). It downloads only the weights it loads (about 72 GB of a 165 GB repository; some rented boxes give 100 GB of disk whatever is asked). Under fp8 every frame count compiles for minutes, so a run has one clip shape (`src/i2v/shape.py`), the server warms it at startup (`/health` lists `warm_frames`), and the client refuses a server that has not. It listens on `127.0.0.1` with no authentication. `server/vast_run.sh` rents a box (`check`, `up`, `run`, `pull`, `restart`, `status`, `down`): it runs the film on the box next to the server (`run` sends the tracked working tree and the OpenAI key, copies the saves there and brings them home every minute), and tunnels the page back to `localhost:8765`. Never edit `vast_run.sh` while it runs.

## Paid calls and rented GPUs: rules

- **Never start a film (from the page or a script) without the human's explicit permission for that run.** Serving the page costs nothing; a film does. Each beat is a Writer call and each player input another, about $0.50 per hour of film.
- **Never run `server/vast_run.sh up` (or anything that rents, starts or restarts a GPU) without explicit approval.** A rented GPU bills by the hour until `server/vast_run.sh down`; after any GPU work, confirm with `server/vast_run.sh status` that nothing is left running.
- CI and `check` stay offline and free.

## Verifying changes

1. `ruff check .` passes.
2. Engine, prompt, schema or compiler changes: nothing in the repository runs the loop offline, so they are seen working only in a paid run: say so. Never test against the player's saves; a test run uses its own folder.
3. Server changes: `python -m py_compile server/*.py` and `bash -n server/*.sh`; anything beyond that needs a GPU, so report it as unverified.

## Conventions

- **Every quest ends, in a win or a loss.** The goal, the objectives and where they are, the world rules, the deadline and how you lose are fixed by the quest's author; everything else (side characters, conversations, events, jokes) is invented live. Code owns the scoreboard (objectives done, the story clock and deadline, the outcome, the deed log and points); the Writer claims progress with the evidence on screen, and code checks the mechanics (no win while a required objective is not done, the deadline ends the quest by itself, a finished quest stays finished).
- **The story follows the protagonist.** The camera stays with them; other characters still want things and act on their own, because the world is the opponent.
- **Input is an instruction to the protagonist, judged honestly by the world.** The protagonist always tries what the player says, in their own manner, and never makes a big choice alone; the world decides whether it works, and the story must be able to say no. Input aimed at the game rather than the protagonist ("give me points") gets a puzzled, in-character reaction and changes nothing.
- **The author describes the world's truths, not the solutions.** Any plan that uses the truths can work, planned or not; a wild plan is paid for within the world. Secrets (truths, hidden objectives) come out only through the world, never in the narration.
- **A reality holds its world, a quest what is its own.** The reality's folder holds what is true in every quest set in it (places, cast, things, truths, rules, tone); each quest's folder holds its quest file, its images and its rendered intro. Quests in one reality are independent. Prompts, schemas, compiler and engine are story-agnostic; what holds in every quest is the content policy (`src/prompts/policy.md`).
- **Playthroughs and score history.** Each playthrough starts fresh and can be stopped and continued; nothing carries over between playthroughs except the player's score history (each past playthrough's outcome, score and deed log). No checkpoints or rewinding.
- **State & responses**: Pydantic v2 `BaseModel`, not `TypedDict` or raw dicts. The world model (`src/story/world.py`) is the system of record for the story. Structure lives in fields (ids, kind, presence, place, gone); an entity's pose and condition are one line of prose by decision (decisions.md, "One line of prose per entity"), which code never parses.
- **Agents** are async functions, not classes. They read prompt sections from `src/story/context.py` and return schema instances; only `src/story/validator.py` mutates the world.
- **Workflow, not agent system**: no tool use, no LLM-directed control flow. The engine decides order and triggers; the LLM proposes, code validates and applies.
- **Facts, not thresholds, for story quality.** No code judges pacing, loops, whether the film is moving or whether a deed was good; give the roles what they need to judge it. Code applies only mechanics (tiers to fixed points, a deed counts once, the clock).
- **Rendering is opt-out, content is not.** Writer writes the same beats, lines and world changes whether or not anything renders. Never gate content generation on `video_enabled`.
- **The video model's dialect lives in one place**: `src/story/compiler.py`. Schemas do not change when the model does.
- **Structured outputs are strict**: keep `BeatPlan` and `EditorUpdate` inside OpenAI's strict subset (no free-form dicts); enforce structure in the validator.
- **No test suite, by choice.** The project changes too fast for tests to pay their upkeep; `ruff check .` is the gate. Don't add tests or test-only code paths unless the owner asks.
- **A product, not a research harness.** Experiments, benchmarks and evaluation tooling stay out of the repository; what one decides goes into `docs/decisions.md` in a few lines with its numbers. Comments say why in plain words, without tracker IDs or dates.
- **Safe by default.** The page and the LTX-2.5 server listen on `127.0.0.1` and have no login; never change that default or document public hosting as safe. The app writes only under `--log-dir` and the saves folder, and prunes only `logs/films/` (the newest 20 films are kept); a value from a request never becomes a path. No telemetry or third-party calls.
- **Many players later, one now.** The first version runs like FFF, on the owner's computer with a GPU rented while playing; don't build hosting yet, but don't assume there is only ever one player either.
- **One clip shape, one continuous picture.** `clip_seconds` becomes the run's one shape (`src/i2v/shape.py`), which every consumer reads and the server must have warmed. Only a playthrough's first clip is seeded from an image, or continues the quest's rendered intro; a resume continues from the frames saved with the last clip; never re-seed mid-film (it resets costume, props and position).
- **Saves belong to the player.** They hold the story as of the last clip the player saw, never the rendered video (clips are deleted once played; only the frames the next clip continues from are kept). Only the saves code and the player's memory write to them, durably (`src/util/durable.py`); keep them portable (relative paths, JSON, JSON lines, a format number).

## Definition of done

- A focused diff, with no unrelated reformatting.
- `ruff check .` passes.
- No secrets in code, logs, test fixtures or commit messages, and no paid calls or GPU rentals unless the human authorised them.
- Docs updated when behaviour, configuration or setup changes: README.md (for people), this file (for agents), docs/decisions.md (why, with numbers) and `.env.example`.
- State plainly what was verified and what wasn't (for example "ruff and check pass; not run on a GPU; no paid film").

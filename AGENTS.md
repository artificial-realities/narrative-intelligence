# AGENTS.md: working on Quests

Rules and orientation for coding agents. The code's module docstrings say how each part works.

**Someone wants to set it up and play?** Walk them through [README.md](README.md#setup). They paste their keys into `.env` themselves (never read, print or copy that file; `check` says whether a key works without showing it). Money needs a yes: tell them the price `server/vast_run.sh check` prints and wait for a clear yes before `./play`, `up` or a film, every time (`./play` shows the price and asks too).

## What this is

**Quests** (a working name) is a catalog of short, game-like quests, each with its own world. A quest is a film made live while the player watches. The player guides the protagonist by typing; the protagonist tries it in their own manner, and the world decides honestly whether it works. Every quest ends in a win or a loss, with its own pressure and score. The first quest is a knight and a dragon (medieval, live action).

It is built on the engine of Freedom from Finality (FFF). Two LLM roles, **Writer** (one beat per call, on the critical path; the fair game master) and **Editor** (memory, off the critical path), write over a typed world model; code validates and applies; LTX-2.5 renders each 6 s clip with sound, just in time, on a GPU server. Treat the orchestration as replaceable.

**Where the work stands.** The quest layer is built and has played: text films, the knight's intro rendered on a GPU, two video playthroughs. Still open: scoring sometimes counts a promise, plain talk or an unasked act; characters sometimes hand out unasked hints, stall at a decision or repeat a line; travel times go wrong when a quest does not give the time between places; pacing, win rate and long-film picture quality are unmeasured. Clips render at 800x448 on a B200 since 2026-11-30 (`LTX2_SIZE`; `vast_run.sh` rents B200s). A 6 s clip costs a B200 3.0 s at 672x384, 4.1 s at 800x448, 4.9 s at 864x480 and 6.1 s at 960x544 (render, conversion and encoding; too slow at 960x544). An H100 or H200 is about 1.4x slower and half the price, so it needs 672x384 (3.9 s); sharpness rises visibly at each step. Not yet seen in a playthrough at 800x448. The knight quest is kept small to test against (one required step: Dawnbrand, won by answering Mortimer's riddle) and is a draft for the owner to rewrite; re-render the intro (`main.py intro`) after, and after any change of render size (the client scales the intro's frames to the server's size without a word).

`configs/video.yaml` is how it is played. `configs/text.yaml` is a testing tool only (text, no GPU), played in its own folder under `logs/`, never the player's saves.

## Repository map

```
play                 # one command: price, rent, start with a progress bar, page; Ctrl+C: saves home, box gone
main.py              # check | play | adopt | intro (status, show, render, keep)
src/
  app.py             # the session: open quest, Begin/Continue, Stop, idle pause, end card
  runner.py          # the film loop: intro, just-in-time render, interrupts, commit on air
  engine.py          # plan a beat, emit its clips, roll back, epilogue, Editor clock
  intro.py           # a quest's intro: prompts, takes, keeping the best, playing it
  saves.py           # the player's saves; playthrough.py: one playthrough on disk
  agents/            # writer.py (BeatPlan), editor.py (EditorUpdate)
  prompts/           # writer.*.md, editor.*.md, policy.md (content policy, every quest)
  story/             # world model, scoreboard, schemas, validator, context assembler, compiler
  models/            # Config and Quest (both reject unknown keys)
  i2v/               # renderer boundary, LTX-2.5 client, clip shape
  llm/ web/ playback/ util/ preflight.py
configs/             # text.yaml, video.yaml
quests/<id>/         # quest.yaml (its world and its quest), images, rendered intro/
server/              # the LTX-2.5 server and vast_run.sh (rents a GPU)
saves/ logs/         # git-ignored: the player's saves; run output
```

## Commands

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check .                                           # the only gate
python main.py check [--config configs/text.yaml]      # setup, quests, saves; free
python main.py intro show --quest quests/knight   # free

# Paid once a film starts (OpenAI)
python main.py play [--config configs/text.yaml]       # the page at http://127.0.0.1:8765/

# Needs the GPU server
python main.py intro render --clip 1 --takes 3
python main.py intro keep --clip 1 --take 2
```

Python 3.11+. No formatter or type checker; don't reformat files you aren't changing.

## Secrets

- Keys are environment variables, from the shell or a git-ignored `.env` (template `.env.example`): `OPENAI_API_KEY` always; `HF_TOKEN` on the GPU box; `VAST_API_KEY` for `vast_run.sh`.
- **Never print, log, commit or paste a key or the contents of `.env`.** If one is missing, tell the human where to get it and to put it in `.env` themselves.
- Both roles are `gpt-5.6-luna` (Writer at `low` reasoning, Editor at none). Don't switch models without the owner's agreement and a real test.

## How it fits together

- **Writer** returns a `BeatPlan` per beat (1-4 clips): a `ruling` on what the protagonist attempts and whether it works, then clips with world changes and claims. The validator checks and applies it clip by clip; the compiler turns each clip into the video prompt. Player input cuts the beat short.
- **Editor** runs every ten clips and after input, never blocking: summaries, the notebook, hints seen, an understanding of the player.
- **Code owns the scoreboard** (`src/story/scoreboard.py`): clock, objectives, deeds (Writer picks a tier, code gives fixed points), outcome. It checks only mechanics.
- **Picture:** each clip continues from the last 9 frames of the one before, so the film is one picture. A cut repaints faces, so Writer cuts only to change place or reveal. When a prompt names someone the frames don't show, the model repaints whoever is there into them: so Writer says where each character ends in the frame (`in_frame`), the compiler names them by place and says who is left, and the camera goes with the protagonist by a cut. The camera is static unless a moment needs a move: moves add up from clip to clip. A look's first phrase (14 words at most) is restated on every clip; `check` warns past that. Style lives in the looks: a live-action quest needs "real" and "photorealistic live action" in them or it turns cartoon.
- **GPU server** (`server/ltx2_server.py`, `server/vast_run.sh`, and `./play`, which drives vast_run.sh's steps): see their docstrings. Never edit `vast_run.sh` while it runs.

## Rules

**Money**
- **Never start a film without the human's explicit permission for that run.** A film costs about $0.50 per hour; serving the page is free.
- **Never rent, start or restart a GPU without explicit approval.** After GPU work, confirm with `server/vast_run.sh status` that nothing is left running.

**Design**
- The player's input is an instruction the protagonist always tries, in their own manner. The world is honest about what the author fixed (it can say no there) and generous with everything else: what a world like this would have is there when looked for. The player guides the protagonist only; they do not narrate the world. Input aimed at the game ("give me points") gets a puzzled in-character reaction.
- One thing happens at a time: nothing breaks into a scene under way. A question put to the protagonist waits for the player's answer: the one who asked waits, asks again once, grows impatient, and only then gives up.
- The author fixes the goal, objectives, truths, rules, deadline and ways to lose; everything else is invented live. Secrets come out only through the world.
- Prompts, schemas, compiler and engine are story-agnostic. What holds in every quest is `src/prompts/policy.md`.
- The LLM proposes, code validates and applies. No tool use, no LLM-directed control flow. Only the validator mutates the world.
- No code judges story quality (pacing, loops, whether a deed was good). Give the roles better facts instead.
- Each playthrough starts fresh; only the score history carries over. No checkpoints or rewinding.

**Code**
- Pydantic v2 models, not dicts. An entity's pose and condition are one line of prose that code never parses.
- Agents are async functions. Structured outputs stay in OpenAI's strict subset.
- The video model's dialect lives only in `src/story/compiler.py`.
- Writer writes the same content whether or not video renders. Never gate content on `video_enabled`.
- One clip shape per run (`src/i2v/shape.py`). Never re-seed mid-film: it resets costume, props and position.
- Saves hold the story as of the last aired clip, never video. Only the saves code writes them, durably and portably.
- Page and server listen on `127.0.0.1` with no login; keep it so. No telemetry. A request value never becomes a path.
- No test suite, by choice. Experiments stay out of the repository; a decision that matters is a short code comment saying why.

**Working here**
- **Plan first** for non-trivial work (3+ steps or an architectural decision): share the plan and check in before implementing, unless told to go ahead.
- **Revise, don't patch.** When a prompt or code misbehaves, find what caused it and change that; don't add a sentence or special case naming the failure. A good fix often leaves things no longer.
- **Report briefly**, about 80% of the way to ASD-STE100: the outcome first, then only what the owner needs to know or decide.

## Done means

- A focused diff; `ruff check .` passes. Server changes also: `python -m py_compile server/*.py` and `bash -n server/*.sh`.
- Prompt, engine, schema or compiler changes are only seen working in a paid run: say so. Never test against the player's saves.
- Docs updated when behaviour or setup changes (README.md for people, this file for agents).
- State what was verified and what wasn't.

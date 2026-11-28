# Artificial Realities

Worlds made while you play. Each reality is a world of its own, with its places, its people and its rules, and in it are short, game-like quests, each one a film made while you play. You guide the protagonist on screen by typing: what to do, what to say. The protagonist tries it in their own manner, and the world decides whether it works. A wild plan can work, but usually won't. A sensible one can fail. Every quest ends in a win or a loss, and winning is hard.

The first reality is Bramblemoor, a little medieval kingdom in live action, and its first quest is a knight and a dragon: played straight while ridiculous things happen.

## How it plays

- **Pick a reality, then a quest** in it. An intro shows the world, the goal and the stakes, then you take over with no loading in between.
- **Tell the protagonist what to do.** "Climb the tree." "Ask the innkeeper about the dragon." The protagonist carries it out until it's done or something needs a decision, then waits for you. You can interrupt at any time.
- **Try anything.** The quest's author wrote down the world's truths (the dragon's scales turn every blade but one; its belly is soft; it is terrified of mice), not the solutions. Any plan that uses them can work, planned or not. Shortcuts cost something in the world.
- **Watch the clock and the score.** Each quest has its own pressure, like a deadline at dawn, and its own score, like knightliness for the knight. Good deeds add points, bad ones take them away, and a loss keeps its points.
- **It ends.** A win or a loss, an epilogue, and an end card with your score and every deed that earned it. Then play again: every playthrough starts the same, so what you learned counts.

## How it works

```
you type an instruction for the protagonist (or don't)
  → Writer (LLM) rules on it: what the protagonist attempts, whether it works, which of the world's truths decide that
  → then writes the next beat: 1-4 clips of action, dialogue and world changes, and any progress, deeds or ending
  → code checks it against the world model and the quest's scoreboard, and turns each clip into a video prompt
  → LTX-2.5 renders each 6 s clip with sound, starting from the last frames of the one before
  → the browser plays the clips back to back, with the clock and the score on top
meanwhile Editor (LLM) keeps the story's memory, off the critical path
```

- **The LLMs propose, code decides.** The world (characters, props, places, who has what) is a typed model that only code changes, and so is the scoreboard: objectives done, the story clock, the outcome, the deed log. No tool calls, no agent loop.
- **Honest, not kind.** The Writer is a fair game master. The protagonist is your hands; the world is the opponent.
- **Two clocks.** Writer lives in the moment, one call per beat, about 6 s. Editor runs every ten clips or so and never holds up the picture. It summarises, keeps notes on the characters, tracks which hints you've seen, and moves the world on its own when the quest says the world doesn't wait.
- **One continuous shot.** Every clip is conditioned on the last 9 frames of the one before, so the picture never jumps back to a fresh start. All the sound, voices included, comes from the video model.
- **Just in time.** Each render starts a few seconds before its clip is due, and a 6 s clip renders in 3-4 s on an H100. What you type cuts the current beat short and is on screen about two clips later.

It's built on [Freedom from Finality](https://github.com/artificial-realities/freedom-from-finality), an endless film steered by typing, whose engine carries over.

## Run it

Easiest: open the repo in your coding agent (Claude Code, Codex, Cursor...) and ask it to set things up. It follows [SETUP.md](SETUP.md): the keys, renting a GPU, and what it costs (about $2.50-8 for a 30-minute session, mostly the GPU).

By hand, with Python 3.11+ and keys for OpenAI, Hugging Face and [Vast.ai](https://vast.ai):

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt vastai
cp .env.example .env         # add your keys
server/vast_run.sh check     # keys ready? what does renting cost right now?
server/vast_run.sh up        # rent an H100 and start the video server (5-20 min)
server/vast_run.sh run       # open http://127.0.0.1:8765/
server/vast_run.sh down      # bring your saves home and stop paying
```

Have an 80 GB NVIDIA GPU of your own (H100 or newer)? Skip Vast: see [SETUP.md](SETUP.md#your-own-gpu).

## What leaves your computer

While a film plays, Writer and Editor call OpenAI with your key, sending the story as they need it and what you typed. The video renders on the GPU server you run. Nothing else goes anywhere, and there's no telemetry. What you type is kept with your saves on your computer and in the technical logs of the last 20 films. The page has no login and listens on `127.0.0.1` only, since everything typed into it is billed to your key.

## More

- [docs/BLUEPRINT.md](docs/BLUEPRINT.md): the agreed plan, and the order of work.
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): how it works, in full.
- [docs/decisions.md](docs/decisions.md): why it's built this way, with the numbers.
- [src/prompts/policy.md](src/prompts/policy.md): what a quest will never show.
- [AGENTS.md](AGENTS.md): working on the code. `ruff check .` is the only gate; there's no test suite, on purpose.

## License

The code is [MIT](LICENSE). An [Artificial Realities](https://github.com/artificial-realities) project by Simen Bihaug-Frøyland ([@sbfroy](https://github.com/sbfroy)).

The LTX-2.5 weights by [Lightricks](https://huggingface.co/Lightricks) aren't part of this repo. They download from Hugging Face under the LTX-2 Community License, which has its own terms.

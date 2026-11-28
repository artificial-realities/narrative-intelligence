# Artificial Realities

Worlds made while you play. Each reality is a world of its own, with its places, its people and its rules, and in it are short, game-like quests, each one a film made while you play. You guide the protagonist on screen by typing: what to do, what to say. The protagonist tries it in their own manner, and the world decides whether it works. A wild plan can work, but usually won't. A sensible one can fail. Every quest ends in a win or a loss, and winning is hard.

The first reality is Bramblemoor, a little medieval kingdom in live action, and its first quest is a knight and a dragon: played straight while ridiculous things happen.

## How it plays

- **Pick a reality, then a quest** in it. An intro shows the world, the goal and the stakes, then you take over with no loading in between. Once you've watched an intro, you can skip it.
- **Tell the protagonist what to do.** "Climb the tree." "Ask the innkeeper about the dragon." The protagonist carries it out until it's done or something needs a decision, then waits for you. You can interrupt at any time.
- **Try anything.** The author wrote down the world's truths (the dragon's scales turn every blade but one; its belly is soft; it is terrified of mice), not the solutions. Any plan that uses them can work, planned or not. Shortcuts cost something in the world.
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

The LLMs propose and code decides: the world and the scoreboard are typed models only code changes. It's built on [Freedom from Finality](https://github.com/artificial-realities/freedom-from-finality), an endless film steered by typing, whose engine carries over.

## Setup

The easiest way: open the repo in a coding agent (Claude Code, Codex, Cursor...) and ask it to set you up. It follows this section.

**1. Install.** Linux or macOS (on Windows, WSL), Python 3.11+, git, ssh and rsync:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt vastai
cp .env.example .env
```

**2. Keys.** Three accounts; each key goes on its own line in `.env`, which only you edit.

| Key | Where | What it pays for |
|---|---|---|
| `OPENAI_API_KEY` | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) (add a few dollars of credit) | the writing |
| `HF_TOKEN` | First click **Agree and access repository** on [the model page](https://huggingface.co/Lightricks/LTX-2.5-Diffusers), then make a **Read** token at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) | unlocks the video model |
| `VAST_API_KEY` | [cloud.vast.ai/manage-keys](https://cloud.vast.ai/manage-keys/) (add credit; $20 is plenty to start) | renting the GPU |

Vast also needs your ssh public key under **SSH Keys** on the same page (`ssh-keygen -t ed25519` makes one; `cat ~/.ssh/id_ed25519.pub` shows it).

**3. Check.** `server/vast_run.sh check` tries the keys, reads your Vast credit, looks for the ssh key and prints what renting costs right now. It rents nothing.

**4. What it costs.** The video needs an NVIDIA GPU with 80 GB of memory, rented on [Vast.ai](https://vast.ai) for the session:

- **The box:** about $2.50-3.50 an hour, from `up` until `down`; startup (5-20 min) counts.
- **The download:** a fresh box pulls about 95 GB; some hosts charge for it, once per box. `check` shows it.
- **OpenAI:** about $0.50 an hour of film.

Thirty minutes of play is about $2.50-4 all in. The expensive mistake is forgetting `down`: the box bills every hour it exists.

**5. Play.**

```bash
server/vast_run.sh up        # rent an H100 and start the video server (5-20 min)
server/vast_run.sh run       # open http://127.0.0.1:8765/ (Ctrl+C ends it and brings your saves home)
server/vast_run.sh down      # always: brings your saves home, then destroys the box
server/vast_run.sh status    # should say "no instance recorded"
```

On the page: pick a reality and a quest, then **Begin**. **Stop** saves the film; **Continue** picks it up, no new rental needed. **Restart** starts the quest over. If nobody types for a couple of minutes the film pauses itself to save money; typing continues it.

**If something breaks.** "no offers match": no H100 is free, try later. Stuck at "waiting for boot" or ssh fails: some networks block Vast's ports; try another network, then `down` and `up`. The server never gets ready: the script says where its logs are; `down` if it's stuck. `down` says the saves couldn't come home: `server/vast_run.sh pull`, then `down`.

### Your own GPU

An NVIDIA GPU with 80 GB, Hopper or newer (H100 and H200 are tested; an A100 runs too slowly). No Vast key needed:

```bash
pip install -r server/requirements.txt                 # torch 2.9.1 + CUDA 12.8 already installed
set -a; . ./.env; set +a                               # HF_TOKEN
LTX2_WARMUP_FRAMES=$(python -m src.i2v.shape configs/video.yaml) python server/ltx2_server.py   # 127.0.0.1:8000
# then, in a second shell on the same machine:
python main.py check
python main.py play                                    # http://127.0.0.1:8765/
```

The server and the page listen on `127.0.0.1` with no login; reach them through ssh (`ssh -N -L 8765:localhost:8765 <user>@<gpu-host>`). A server on another machine: set `LTXV_SERVER_URL` in `.env` (clips then cross the network and can stutter).

### Without a GPU

`python main.py play --config configs/text.yaml` plays the quests as text, with only an OpenAI key. It's a testing tool for authors and developers, kept in its own test saves.

## Making a reality

A reality is a folder: `realities/<id>/reality.yaml` holds its world (places, people, things, truths, rules, tone), and each quest is `realities/<id>/quests/<quest>/quest.yaml` (its goal, protagonist, clock, objectives, hints, scoring and intro script). Bramblemoor and its dragon quest are commented templates: copy them. `python main.py check --config configs/text.yaml` catches typos; play it as text first.

The video model draws everything from its look, so each look says "real" and each place "photorealistic live action" if the reality is live action; otherwise it can come out as a cartoon. Once a quest's script is settled, render its intro with the GPU running (`up`):

```bash
python main.py intro show --quest realities/<id>/quests/<quest>                       # the prompts (free)
python main.py intro render --quest realities/<id>/quests/<quest> --clip 1 --takes 3  # takes, each with a strip of frames
python main.py intro keep --quest realities/<id>/quests/<quest> --clip 1 --take 2     # keep the best; then the next clip
```

Commit the kept intro with the quest (`run` sends only what git tracks).

## What leaves your computer

While a film plays, Writer and Editor call OpenAI with your key, sending the story as they need it and what you typed. The video renders on the GPU server you run. Nothing else goes anywhere, and there's no telemetry. What you type is kept with your saves on your computer and in the technical logs of the last 20 films. The page has no login and listens on `127.0.0.1` only, since everything typed into it is billed to your key.

## More

- [AGENTS.md](AGENTS.md): working on the code: how it works, the rules, the conventions. `ruff check .` is the only gate; there's no test suite, on purpose.
- [docs/decisions.md](docs/decisions.md): why it's built this way, with the numbers.
- [src/prompts/policy.md](src/prompts/policy.md): what a quest will never show.

## License

The code is [MIT](LICENSE). An [Artificial Realities](https://github.com/artificial-realities) project by Simen Bihaug-Frøyland ([@sbfroy](https://github.com/sbfroy)).

The LTX-2.5 weights by [Lightricks](https://huggingface.co/Lightricks) aren't part of this repo. They download from Hugging Face under the LTX-2 Community License, which has its own terms.

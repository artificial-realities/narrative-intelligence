# narrative-intelligence

A long-term research project in **narrative intelligence**: how an AI can
create, sustain and evolve coherent, compelling fictional realities that
people can freely inhabit and influence. See [VISION.md](VISION.md).

There is no product here yet: there is an engine to study and a lab to
study it with.

- `engine/` holds versions of the narrative engine side by side. The first,
  `baseline`, comes from an earlier interactive-film game: a Genesis role
  begins a world from a premise, a Writer writes what happens step by step
  and rules on what the player's protagonist attempts, and an Editor keeps
  the story's memory.
- `lab/` runs an engine headless, with a scripted, simulated or human
  player, records everything (every prompt and reply, state, cost, code
  revision), replays runs, and compares them.
- `research/` holds what has been learned, and the evidence for it.

Research agents (Claude Code, Codex) work here too: [AGENTS.md](AGENTS.md)
is for them.

## Setup

Python 3.11 or newer.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env        # then put your OpenAI API key in .env
python -m lab doctor --online
```

## Running an experiment

Copy `lab/run.example.yaml`, choose the models and their prices from
OpenAI's current documentation, set a budget, and run it:

```bash
python -m lab run my-run.yaml             # paid; capped by budget_usd
python -m lab run my-run.yaml --human     # play it yourself at the terminal
python -m lab list
python -m lab show <run>                  # the transcript; --call N, --state N
python -m lab replay <run>                # the same replies, the current code: free
```

Runs are written to `runs/` and stay on your machine.

## History

Earlier work is kept at git tags: `quests-final` (the quest game, with
video rendered live on a GPU) and `research-archive` (notes from Freedom
from Finality, where the engine began).

## License

MIT. See [LICENSE](LICENSE).

# Narrative Intelligence

A long-term research project in **narrative intelligence**: how an AI can
create, sustain and evolve coherent, compelling fictional realities that
people can freely inhabit and influence. See [VISION.md](VISION.md).

The focus is the intelligence behind these realities, independent of how
they are experienced.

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

## Research sessions

Open a fresh session at the repository root. Each command works on its own.

| Purpose | Codex | Claude Code |
| --- | --- | --- |
| Pursue a scientific question independently | `$research` | `/research` |
| Debate findings and priorities together | `$research-review` | `/research-review` |
| Improve research methods and tools independently | `$research-improvement` | `/research-improvement` |

Append a focus, constraint or budget in plain language, for example
`$research explore character motives, offline only` or
`/research investigate player agency, spend at most USD 3 total`.
Without an authorized budget for the objective, work stays free.

You can also say “continue researching” or ask an agent to follow the
corresponding [skill](skills/) directly. Edit workflows in `skills/`.
Both `.agents/skills/` and `.claude/skills/` use relative symlinks, so
native discovery requires a checkout that preserves them.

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

The quest game this began as, with video rendered live on a GPU, is kept
at the git tag `quests-final`.

## License

MIT. See [LICENSE](LICENSE).

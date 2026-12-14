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

## License

MIT. See [LICENSE](LICENSE).

# The landscape, read critically (2026-12-13)

A first survey of what others have built and shown that bears on narrative
intelligence. It is not a catalogue: it keeps what changes what we should
try. No runs, no engine changes; everything here is someone else's evidence.

**How deeply each source was read.** [R] results sections read this session
(through a fetch tool; long pages were partly summarised by it, so a number
marked [R] can still be wrong in detail). [S] abstract or search summary
only. [K] known from before, not re-read today. Weigh claims accordingly.

## The lineages, in one paragraph each

**Drama and experience management** (Façade, PaSSAGE, declarative
optimisation-based drama management; survey: Riedl & Bulitko 2013) [K]. A
manager watches the player and chooses among authored content to steer
towards an author's goals. It is the clearest formulation of our
"freedom vs. pull" question, and its lasting lesson is the authoring
bottleneck: Façade's one-act drama took years of authoring, and every
manager is bounded by what was written for it.

**Emergent narrative and story sifting** (Tale-Spin, Dwarf Fortress, Prom
Week/Comme il Faut, Versu, Talk of the Town; Ryan's *curationist* thesis
2018; Felt, Winnow) [K]. Simulate characters and let stories happen; the
known failure is that a simulation produces chronicles, not stories (the
"narrative paradox"). Ryan's answer is to *sift*: search the event log for
patterns that make a story and bring them forward. Sifting patterns are
still hand-written ([Felt](https://mkremins.github.io/publications/Felt_SimpleStorySifter),
[Authoring for Story Sifters](https://mkremins.github.io/publications/AuthoringSifters_TAP.pdf));
I found no published work that sifts with a language model [S].

**Narrative planning** (IPOCL, Glaive, [Sabre](https://ojs.aaai.org/index.php/AIIDE/article/view/18896))
[K]. Stories as plans in which every character action must be explained by
that character's own goal and beliefs. Formal, checkable, slow, and dependent
on hand-built domains. Recent hybrids use an LLM to guide or judge the
planner's search ([Farrell & Ware 2024](https://www.cs.uky.edu/~sgware/reading/papers/farrell2024large.pdf);
"Halberd", Senanayake & Ware, reported no significant reader preference
over pure Sabre [S, PDF unreadable here]).

**LLM agent societies** ([Generative Agents](https://arxiv.org/abs/2304.03442),
[Concordia](https://github.com/google-deepmind/concordia), [Project Sid](https://arxiv.org/abs/2411.00114),
[BookWorld](https://arxiv.org/abs/2504.14538), [Zoooo-WM](https://arxiv.org/abs/2611.35062)).
Characters as agents with memory and plans; a world or game-master agent
resolves what they attempt.

**LLM interactive drama and game masters** ([Open-Theatre](https://arxiv.org/abs/2509.16713),
[Immersion and Agency](https://arxiv.org/abs/2502.17878), [Static vs. Agentic GM](https://arxiv.org/abs/2502.19519),
[Drama Llama](https://arxiv.org/abs/2501.09099), [Dramamancer](https://arxiv.org/abs/2601.18785)).
Mostly one script or a few, a director with actors or one model for all,
storylets as steering.

**Adjacent fields worth stealing from.** Game AI directors (Left 4 Dead's
intensity cycle of build-up, peak and relief; RimWorld's storytellers
budgeting threats) [K]. Tabletop game-mastering craft: Apocalypse World's
*fronts* (threats with a written agenda and "grim portents" that advance when
the players look away) and Blades in the Dark's *clocks* (visible progress
counters for off-screen processes) [K]. Cognitive science: event
segmentation (people cut experience into events at prediction errors;
[EM-LLM](https://arxiv.org/abs/2407.09450) uses model surprise the same way
for memory) and situation models (readers track time, space, causality,
intention and protagonist). Video world models ([Genie 3](https://deepmind.google/discover/blog/genie-3-a-new-frontier-for-world-models/)).

## What is actually demonstrated

**Language models are unreliable world simulators.** Predicting how a
text-game state changes after an action: at most 59.9% accuracy on
non-trivial transitions, across conditions ([Wang et al., ACL 2024](https://arxiv.org/abs/2406.06485)) [S].
Errors compound over a run.

**Long-horizon consistency fails early, and is now measured.** Two 2026
benchmarks are the closest thing to our setting:

- *Stick to the Script* ([2608.08160](https://arxiv.org/abs/2608.08160), ICML 2026) [R]:
  narrators run 100-turn stories against a ledger of facts and
  *commitments* (orderings, invariants, things promised). The best narrator
  (GPT-5.2) survives 20 turns without a conflict 42% of the time; fact
  conflicts appear in 40–68% of interactions across models; 3.5% of runs
  reach 100 turns clean. A memory architecture (HiAgent) cut commitment
  conflicts (26→4) but raised conflicts with the player's input (13→38).
  Audited by LLMs (human check: 4 of 100 verdicts disputed).
- *WSE-bench* ([2608.15654](https://arxiv.org/abs/2608.15654)) [R]: 6,048
  trajectories of 20 steps, 12 models, three architectures crossed with
  memory and planning modules. One agent per character, compared with the
  narrator deciding everything, raised richness (+14.6 points, CI 13.3–16.0)
  for a small consistency cost (−2.7). Adding a memory module did not give a
  stable consistency gain and lowered generation coverage. **Temporal
  conflicts are the most common first contradiction.** A 10-step evaluation
  misses 37% (Qwen) to 56% (frontier models) of the contradictions visible
  by step 20. LLM judges only, validated on 120 trajectories (85.7%).

**Finding the inconsistency is as hard as avoiding it.** On
[FlawedFictions](https://arxiv.org/abs/2504.11900) [S], frontier models
detect injected plot holes in 1,200–4,000-word stories near chance, and more
reasoning did not help. A model asked "is this run consistent?" is a weak
instrument.

**Language models plan causes well and motives badly.** Against formal
checks ([Wang & Kreminski 2025](https://arxiv.org/abs/2506.10161)) [R]:
causal soundness is solved at small scale (o1 and Claude 3.7 30/30);
*character intentionality* is the failure (most models 0/30, the best
15/30), failing plans contain "actions driven by motivations never
established"; dramatic conflict is gamed (20/30 at best). Step-by-step
feedback from a symbolic checker raised causal success sharply (GPT-4o
13/30 → 29/30).

**The model's defaults pull against drama.** LLM stories are positive,
low in suspense and alike: [Tian et al. 2024](https://arxiv.org/abs/2407.13248)
(asking for an arc and turning points helped) and
[Xu et al., PNAS 2025](https://arxiv.org/abs/2501.00273) (the same plot
combinations recur across generations) [S]. Characters drift back to the
model's default voice over 100+ rounds ([Persistent Personas](https://arxiv.org/abs/2512.12775))
[S]. Role-play fidelity falls as characters get less moral (3.21 for
paragons, 2.62 for villains; malice becomes "superficial aggression"; more
reasoning does not help: [Too Good to be Bad](https://arxiv.org/abs/2511.04962))
[R, LLM-judged]. Characters flatter whom they like
([ACL 2026](https://aclanthology.org/2026.acl-long.1421/)) [S]. The
baseline's habit of characters handing out unasked hints is plausibly the
same pull.

**Separating character minds helps a little, at a price.** Generative
Agents' ablation: memory, planning and reflection each added believability,
in human rankings of agents' interview answers over two simulated days [S].
Open-Theatre: director-with-actors vs. one model for all differ by tenths of
a point on one GPT-4o judge's 1–5 scale, without error bars, at 2–3× the
calls [R]. WSE-bench's per-character gain above is the strongest evidence,
and it is judge-measured. Concordia's design (the game master's *event
resolution* turns a character's stated intent into an outcome; agents keep
associative memory; sequential or simultaneous engines) is the most mature
open implementation of this split, with no narrative evaluation [R, docs].

**Our instruments have known biases.** Best off-the-shelf LLM judge agrees
with (Reddit) human story preferences 73% of the time; trained reward
models 78% ([LitBench](https://arxiv.org/abs/2507.00769)) [S]. LLM-simulated
users are too cooperative and too uniform: the best simulator scores 76 on a
realism index where humans score 92.9 ([2603.11245](https://arxiv.org/abs/2603.11245))
[S]. Our persona player is likely an easy mode.

**Memory engineering is not solved and is hard to compare.** Temporal
knowledge graphs with validity intervals ([Zep/Graphiti](https://arxiv.org/abs/2501.13956))
report gains, self-measured; temporal questions remain the weakest category
on every long-memory benchmark [S]. Long fiction comprehension degrades for
most models somewhere past 16–64k tokens ([Fiction.LiveBench](https://epoch.ai/benchmarks/fictionlivebench),
secondary reports) [S].

**Video world models hold a world for minutes.** Genie 3: "a few minutes"
of consistency, about a minute of visual memory (self-reported) [S]. The
one system that joins a social simulation to video (Zoooo-WM) keeps
explicit state, curates stories from the event log after the fact, compiles
them to scene code and renders that; it shows demos only, no measurement
[R].

## What nobody has shown

- A free, open-ended reality that stays coherent and interesting for hours.
  The longest measured horizon is 100 turns, and almost nothing survives it.
- A validated measure of *pull*: whether a reality draws a free player in.
  Interactive-drama evaluations are one or three scripts, ten-odd players,
  or one judge.
- A drama manager for content nobody authored. Closest: "plot-based
  reflection" (rewrite the remaining plot every few moments from the
  player's intent; [2502.17878](https://arxiv.org/abs/2502.17878), one
  script, 20 players).
- Whether a world's off-screen life is noticed or valued by a player.
- Story sifting by a language model over a simulation's log.

## What this means for our assumptions

- **Explicit state, model proposes and code validates** (baseline): supported
  by everything above. Keep it. But the failures that dominate elsewhere,
  *commitments* and *time*, are what the baseline's world model does not
  hold: it has no story clock, and promises live only in prose.
- **One Writer voicing everyone**: challenged, not refuted. Per-character
  minds bought richness in the one large study; centralised planning is
  where motives break. Worth a direct comparison, not a rewrite.
- **Rolling summaries as memory**: neither benchmark found memory modules
  reliably raise consistency; one traded one error type for another.
  Retrieval vs. summaries is less urgent than *what* is kept as fact.
- **Evaluation by short runs, an LLM judge and a persona player**: each of
  the three is shown to be biased in a known direction. Short runs hide most
  contradictions; judges miss plot holes; simulated players are compliant.
- **The step as unit**: nothing settles it. Concordia offers sequential and
  simultaneous engines; event segmentation suggests steps of variable size,
  cut where something changes.

## Ideas worth trying

1. **A fact and commitment ledger** that the engine keeps and a
   deterministic check reads: what is true, what was promised, what must
   precede what. Measure *survival* (steps to first contradiction, censored)
   instead of averages, over 50–100 steps.
2. **A story clock and off-screen fronts**: explicit time, and a few
   threats or ambitions with agendas and progress that advance whether or
   not the player looks. Craft knowledge, never evaluated in the literature;
   it targets both the dominant error (time) and the vision's world that
   lives without the player.
3. **Motives as structure**: a character acts only for a goal already
   established (an intention frame, as in narrative planning), checked by
   the validator. Targets the documented weak spot and our "characters have
   reasons" aim, without a planner.
4. **Separate character minds**, compared against the one Writer on the
   same seeds, measured on survival, richness and cost.
5. **Sifting for pull**: an LLM reads the event log for emerging threads and
   chooses what to bring into the player's view. Emergent simulation plus
   Ryan's curation, done live: the unexplored combination.
6. **Opposition by design**: characters whose goals cross the player's, and
   a check on how often they yield. Adversarial and indifferent player
   personas alongside cooperative ones.

## Where to go next, and why

1. **Measurement first.** Long runs (50–100 steps), a ledger-grounded
   contradiction check, survival curves, a less compliant persona. Every
   later comparison depends on it, the literature shows the cheap
   alternatives mislead, and it needs no engine change.
2. **A world that moves on its own** (ideas 2 and 5). This is the heart of
   the vision and the least studied part of the field; it also attacks the
   most common error.
3. **Who holds the motives** (ideas 3 and 4): one storyteller with motive
   checks against separate character minds. The literature leans towards
   separation but with weak, judge-only evidence; a clean comparison here
   would be a contribution of its own.

The first is the precondition; the second is where this project could see
something new.

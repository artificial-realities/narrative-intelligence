# holders

The living engine with the fronts World, built to ask
[direction 2](../../research/README.md#directions) after the
[director test](../../research/experiments/2026-12-15-director/README.md):
in every arm there about half of what concerned the protagonist reached
the player, and the Director model's judgement of what matters added
nothing a timer did not. Here *what matters* is a structure fixed once,
not a judgement made every step. A proposal to test, not a replacement.

**Secrets that want out** (`secrets: true`). After the World plans, it
names up to `most_secrets` truths that would matter to the protagonist
and that the player was not told. For each it gives a *teller*: someone
who holds it and wants it out for their own reasons, what telling would
cost them, what holds them back now, and a first step towards telling,
which joins their agenda. From then on the World's system prompt carries
this ledger and a section on how tellers move (`prompts/world.holders.md`).
The Writer's prompt gains a short section: someone who comes to tell is
following their own want, so let them tell it their way
(`prompts/writer.holders.md`).

**A timer, not a Director.** When `press_after` steps (5) have passed
with nobody arriving where the protagonist is and no press, a
**Reader** sees what the player saw since its last reading (their
inputs and the displayed beats, nothing hidden) and says how much the
player knows of each secret. If something came out, that counts as a
turn and nothing is pressed. Otherwise the engine sends the teller of a
buried secret (nothing or a hint known; the least pressed first, at most
`most_presses` each) to the protagonist: a step on their agenda, due now.
One at a time: no new press while the last teller sent has not reached
the scene, for up to twice `press_after` steps.
The World decides what actually happens: they may arrive and speak, lose
their nerve, or be stopped.

**Rest** (`rest: true`). The Writer's beat carries `rest`, how many
more minutes the protagonist would sleep or wait if nothing happened.
The engine skips that time, at most `longest_rest` minutes, and the
World decides what came due on the way at the next step. This replaces
the Director's cuts.

**Off** (`secrets: false, rest: false`) is the director version's
`world: fronts, direct: false`.

**Known limits.** The Reader is a model and sees only the player's text;
its reading is the engine's only knowledge of what the player knows. The
timer counts arrivals from the World's ops, so someone already present
acting on schedule does not reset it. A rest skip passes over steps
due at the protagonist's place, so an arrival in the night is reported
after the fact. The Writer still knows every truth.

**What the test found** ([holders test](../../research/experiments/2026-12-16-holders/README.md),
12 runs, one reader, exploratory). More of what matters reached the
player (0.80 of the truths about the protagonist against 0.60 for the
director version's best arm; 0.79 for a player who never goes looking),
without forcing. But every secret brought to the player followed a timer
press, and half were recited: the pressed step carries the secret's
sentence, the World records it and the Writer stages it as written. The
`rest` field skipped only sleep, so runs had fewer turns and longer flat
stretches than with the Director's cuts.

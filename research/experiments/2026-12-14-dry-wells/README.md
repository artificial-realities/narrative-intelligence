# Two people who believe the well is dry

Can a storyteller who knows the answer still let someone make a mistake?
The [disclosure check](../2026-12-14-keeper-disclosure/README.md) turned
up a guide apparently arguing against his own belief. I looked for a
contrast in all twelve [empty-chair](../2026-12-13-empty-chair/README.md)
runs at `b522d5f`. Exploratory, one reader, no new generations.

## How many chances to tell?

Run `python research/experiments/2026-12-14-dry-wells/trace.py` from the
repo with the original records. It finds every Genesis truth containing
literal ` believes ` and checks its presence in the recorded Writer
system messages. **13 statements in 10 runs, each retained verbatim in
every Writer call for that run.** 289 calls checked across all 12,
including two at step 4 in the second waiting caravan. This narrow
search misses other wording (e.g. “suspects”) and says nothing about
what the Writer used.

Reading those 13 against the other truths and the rendered scenes:

- Four lighthouse beliefs about the outside world have no speaker in
  view. Neither Nessa, the fisherman Iven nor Ronan gets to act on
  their mistake in front of the player.
- Three weak tests of factual error. Halden judges his own fitness,
  Yara estimates wealth we can't verify and Pell entertains a possibility.
- Four fair merchants. Bren, Mira, Ilyan and Sella start in disputes
  where blaming a rival already serves their interests. Asking for a
  search or discrediting an accuser fits sincere belief and strategy.
- Two caravan members believe a water source dry and decide whether
  to go there. Both go. That action alone tells us little.

## What distinguishes the two journeys?

[Recorded excerpts](../../evidence/2026-12-14-dry-wells.md).

**Iven, second silent caravan.** Before the first beat Genesis has him
arguing for the detour. The opening Editor reinforces it. Challenged
at 3, he describes seeing water at 4. No fresh observation of the well
until 12. The Editor at 4 now reads him as believing the well may
provide water. The initial belief is under pressure from the start,
even in its own wording (water beyond reach). He could be bluffing,
reconsidering or gambling on a well he expects to be dry. This is
weak evidence for a character gaining access to privileged information.
Missing the belief from the prompt can be ruled out.

**Dema, second waiting caravan.** She objects at 17, accepts a gamble
at 18, sees water at 20 and acknowledges it. She can act on the risk
of running out without knowing there is water. The Editor shifts the
belief to the past tense. At 21–24 the Writer sees that update alongside
the original present-tense belief under “The world's truths”
(`engine/baseline/context.py`, `format_canon`). Nothing in the remaining
four beats shows her reverting. The original sentence can be read as
historical. Its continued presence alone doesn't establish harm.

## A sharper comparison

Separate **what a character can observe** from **what they stand to
gain by taking a risk**. In a controlled fork, keep the actual water,
shortage, public discussion and cost fixed. Give one character a private
well inspection while a second is away. Before they meet, elicit each
one's estimate independently, then let them choose a route. Swap the
witness. Also vary the unseen water with the absent person's evidence
fixed. A change in the absent person's estimates with hidden reality
would be stronger evidence of leakage than two identical route choices.
Check all prompt layers for accidental clues and distinguish claims made
to persuade others from private estimates. A simpler form, with the
hidden water varied and the guide's evidence fixed, was run in
[omniscient leak](../2026-12-14-omniscient-leak/README.md): the choice
followed the hidden truth while the stated estimates did not.

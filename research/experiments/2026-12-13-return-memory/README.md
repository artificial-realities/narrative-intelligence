# Does a passing mention hide a past choice?

## Plan before running

The [boat probe](../2026-12-13-mark-recall/README.md) showed that a
choice can fall out of both player sections. Is it still available
elsewhere? Test the baseline at `375476d` offline with scripted role
replies through the normal step loop. No model calls.

Jo opens a radio show with one of two songs for the ship Meridian.
Keep the title in the original input, rendered beat, standing mark and
first summary. Compress it out of current state and rolling prose. After
ten other dedications, ask Jo to announce the first title for Meridian.
Compare the complete messages sent to each role across the two histories.
Give the Writer the same neutral continuation so the next Editor call
can't learn the answer from it. If the messages match exactly, that
call has no way to distinguish which answer is right. If they differ,
check whether the difference is the title itself.

Vary one intervening background line. Does naming Meridian once, even
when the Editor leaves it out of the corresponding summary text, block
recovery? Sweep the number of newer summaries from zero through nine.
Repeat with the title also in a checkpoint and, as a positive control,
in rolling prose. Hold default settings fixed for the main comparison.

**Predictions from code inspection.** Without the mention the first
summary should resurface. A mention should redirect retrieval to the
later summary, which lacks the answer. An old checkpoint may rescue
the title only once the mention is outside the recent summaries. In
that case a longer recent window could hide the answer. Test this by
changing only the window for the final calls.

This tests which evidence reaches a call conditional on specific edits
and choices. Neither the likelihood of those edits nor a model's use of
the evidence can be inferred.

## Results

Run `PYTHONPATH=. python research/experiments/2026-12-13-return-memory/probe.py`
from the checkout root. The script supplies validated replies to the
unmodified baseline, including Genesis. Jo plays *Snowglass* or *Rosewater*
for Meridian in step 2, then a different selection every two steps through
step 22. At step 24 the player types "Announce the title of the first song
I played for Meridian." Jo waits for the green light, deferring the request.
We compare the Writer messages before that response and the Editor
messages after it.

Each cell says which roles get the title. For every other role **both
the system and user messages are identical across the two histories**.
When the messages differ, substituting the title makes them identical.
The first script assumed a single occurrence. The no-mention control can
return two copies (e.g. checkpoint plus summary), so we check for one or
more and compare the complete messages after substitution.

| Extra copy of title | No later mention | 0–2 newer summaries | 3–5 newer | 6–9 newer |
|---|---|---|---|---|
| Neither | Both | Neither | Neither | Neither |
| Opening checkpoint | Both | Neither | Writer | Both |
| Story so far | Both | Both | Both | Both |

Every history has the same checkpoint boundary after step 2. Columns
count completed summaries **after** the one covering the passing mention.
In that one interval we change "a tug" to "Meridian" in a background
radio call. The player makes the same ten later decisions. All later
summary texts, marks and rolling prose are unchanged by the mention.

### Why the title disappears

- The first mark and original input are still on file. Jo is in every
  scene, so the newer decisions fill the player sections as in the boat
  probe. The opening beat has also left recent context.
- Without a later mention, naming Meridian retrieves the opening summary.
  With one, `validator.involved` tags the later summary from the covered
  beats even though the summary itself says nothing about Meridian.
- `context.coming_back` treats a tag in recent summaries as evidence
  that a role already sees the relevant past. It skips **both** archive
  lookups. Once that tag ages out, `_past` retrieves the latest tagged
  summary (about a different dedication) and the opening checkpoint.
  Only the latter can still supply the title in these histories.

With three newer summaries, the Writer sees the checkpoint because its
window holds three summaries. The Editor sees six and misses it. Swapping
only the two window sizes for the final calls reverses the outcome. A
longer window can remove evidence when it also determines what gets
retrieved. The rolling copy survives every condition.

This is a counterexample to guaranteed recovery, conditional on the
script. A live Editor might preserve the title after hearing the passing
mention. Other checkpoints, entity state or a notebook could carry it.
Test whether the retrieved text answers the question before treating
a recent appearance as sufficient evidence.

## Check in a recorded run

The follow-up plan (commit `bd006e9`) used the first completed silent lighthouse
run, `20261213-202852-empty-chair-silent-lighthouse` at `b522d5fd` (same
engine). It has no player choices. It can test whether alternative
sources preserve old details when the archive cannot help.

Before reading the final Writer call I picked one detail from each older
summary. What did Rusk take as he turned away? What sound came from
above before the beam passed? In the state after step 23, all six entity
IDs across summaries 1–4 and 5–8 also occur in summaries 9–20. None can
trigger a return. There is no checkpoint. Yet the rolling paragraph in
step 24 (call 31) still gives both the damp lantern and the metal clink.
It compresses the timing of the pickup and the direction of the sound.

A caution about scoring by detail alone emerged while checking this.
[The wording of the beam's return](../../evidence/2026-12-13-lighthouse-beam.md)
also changed. Check the relation between events as well as the presence
of each detail. This reading of one call is provisional.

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

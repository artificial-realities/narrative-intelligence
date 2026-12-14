# Whose shift did I agree to cover?

## Plan

The [attribution check](../2026-12-14-player-attribution/README.md)
found that the Editor's description of what a player had just seen
includes only actions. Elsewhere the Editor saw the spoken question.
Does that other route always work? Even a short reply can create a
lasting obligation. To record it, the engine may need the exact offer
that preceded the reply.

### Paired scenes

Run the baseline at `19a1438` offline with scripted, validated replies.
Two people ask Jo to cover a shift. Swap who spoke about dawn, who
whispered, or who raised a hand. In each pair Jo's player gives the
same instruction to accept the shift of the person identified by that
cue. Keep the response neutral about the name. Compare both whole
messages for the Writer answering the input and the first Editor
handling it. The correct person has to differ within each pair.

- Put the offer at step 3 or 4 with default settings. A summary at 4
  can separate an offer from its answer. In this condition keep the
  summary neutral. For a control retain the name and cue. Also move the
  summary one step later while holding the scene fixed.
- Prediction from `engine/baseline/engine.py` and `context.py`. The
  action survives for both roles. The words survive for the Writer but
  can vanish for the Editor across the summary. Delivery can vanish
  immediately for both. Test the state just after the offer as well as
  what reaches each role. An identical prompt rules out distinguishing
  the two cases from that prompt. A difference alone needn't give the
  right answer.
- Try two changes in the experiment only. Keep delivery with each
  spoken line. Pass the previous speech alongside a new input when a
  summary separates the two. Check the changes separately and together.
  Test an adverse case where the earlier summary or the Writer already
  supplies the answer. Count duplication.

### Recorded opportunities

Check the six waiting histories at `b522d5fd` for each rendered speech
followed by an input. Look for the words verbatim in the next Writer
and first Editor handling that input. Separate cases where a summary
intervened. Check exact speaker and delivery too. Read selected misses
for other ways to tell what was said. These are known stories and a
script that never refers back. They can test exposure to loss of detail,
not whether it mattered. Check separately the original eight-step
`20261212-214945-harness-check`, unseen for this study, if it has a
comparable player and any eligible lines. Do not pool its replay or fork.

For the changes, hold replies and inputs fixed in memory. Verify the
baseline reconstruction against recorded output and state. Measure
coverage and additional prompt text, not model quality or price.

### Extension after the immediate test

The two changes together distinguished all immediate pairs. In the
first waiting caravan the Editor saw input #3 again when a later beat
marked it delivered. It had originally been typed after a speech
*inside* the interval the Editor read. The second time around, the
speech was outside it. A repair just for the nearest Editor might be
too narrow.

Keep the same scenes and the same neutral summaries. Have a grinder
drown out Jo. Ask whether the Writer finally delivering the promise
and the Editor processing its resolution still have the cue. Vary
delay past the default four recent beats and the eight stored beats.
Compare saving the previous public output with **every** input and
showing it to the Writer for current and owed instructions. Expect
this to help with delayed fulfillment at the cost of copying. Challenge
it by letting a beat go by *before* the player speaks. This extension
uses the same examples to test the mechanism, not independent evidence.

### Challenge after the delay test

Saving the last display with the input lost the cue if the player
waited through a single quiet beat. Compare recording the most recent
exchange with speech and recording every exchange with speech in the
Writer's recent window. Include the associated actions and step numbers.
Keep the immediate actions either way. Use delivery in the recent
beats, and show the saved context to the Writer again while owed.
Test an intervening remark, the edge of the four-beat window, and a
gap combined with a deferral. Expect the most recent exchange to be
cheaper but vulnerable to an unrelated remark.

### Cost of repeated context

The four-beat version added 94,672 characters on the six fixed scripts,
more than copying the most recent output. Try the same evidence once
per missing step per call, labeled with the inputs it preceded. Count
extra copies of a distinctive delivered line in the same prompt. Check
the same pairs including the distracting remark and the failure beyond
the window. These are engineering comparisons on the same examples.

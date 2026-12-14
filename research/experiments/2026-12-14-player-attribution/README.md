# What can a fixed script tell us about the player?

## Plan before reading the player records

The [empty-chair study](../2026-12-13-empty-chair/README.md) supplies
a control for attributing choices. Six players said “Keep to your usual
work and let a few hours pass.” before steps 2–24. The script cannot
react to a scene (`lab/players.py`). Six said nothing. I know the
previous accounts of the plots. I have not read the Editors' player
records for this study.

A person repeating an instruction after a challenge might be choosing
to ignore it. A script might *portray* just such a person. Neither
establishes that the input **responded to** the challenge. This
matters if we later use the engine's memory to tell which situations
draw a player in.

1. Verify the schedule against the manifests and actual inputs of all
   twelve runs. Inspect the last understanding available to the Writer
   at step 24 in each. Include the cited readings, `lately`, `unknown`
   and any marks in the Writer's player section. Check against stored
   state. An Editor update after the last beat cannot affect this run.
2. Separate descriptions of what the player typed or did from a
   preference or strategy ascribed to them. Separate both from **a
   preference or decision specific to an event or option in this
   world** (e.g. choosing work over answering a summons). Merely naming
   the job, or noting that the same line followed an event, doesn't
   qualify. Keep hedges and counterevidence. Count runs once in each
   applicable category. With no inputs, check even the fields that
   require no citation.
3. Look for stronger evidence against the inference. For any
   situation-specific choice, did the player get a turn *after* the
   relevant event was shown and *before* the claimed choice? Inspect
   earlier updates, input numbers and rendered text. Check whether an
   outcome originated in the Writer's ruling. A repeated input could
   equally be a retry after the world blocked a request.
4. Expect at least one situation-specific attribution in the two
   waiting fairs or two waiting caravans, none in the waiting
   lighthouses and none with silence. The alternative is that even
   after striking developments the Editor limits itself to behavior,
   broad inferences and uncertainty. Check both batches separately.

One reader on existing short runs, same model, different Genesis each
time. This can establish what reached the Writer and which reactions
the script could have produced. It cannot establish the effect on the
next beat or the quality of the inferences about human players.

## Timing check after the first reading

A surprise in the second waiting fair at 22. The Editor counted
**two** repeated instructions while the runner was asking Tamsin to
attend. The runner returned during 21. Only one input could have
followed that return by 22. Earlier council business was public.

I have read the final player sections, the call that produced this
claim, both fairs' outputs, both waiting lighthouses through 6 and all
twelve dialogue lists. To challenge the timing reading, inspect other
as yet unread updates around requests. Use both other visits by Nella
(first waiting fair, Editors at 18 and 20), the first notice (second
waiting fair, 14), and Mara asking Neri to search the bundles (first
waiting caravan, 18). The other two occasions already in the final
sample are Nella asking again (first fair, 22) and Mara asking for
help lifting (first caravan, 22).

Compare the number of new inputs the Editor places *after or during*
that particular appeal in its player fields to the number possible
after first showing it. Also check the sequence of the two instructions
in the Editor's full messages. If compressing a pair of beats creates a
general bias, expect another overcount. An unanswered request at the
end of an update doesn't itself count. Different passages here are
dependent checks within the same stories, not new runs.

## Results

**A count of inputs can exaggerate the opportunities to answer.**
In the first waiting lighthouse Edda asked for help twice. The player
had one turn between the first request and her departure. The Writer
put the second request and her giving up in the same beat. By step 4
the Editor said repetition strengthened its reading about giving routine
precedence over a request. Two of those three inputs came after she left.
They could support persistence in a routine or even declining to follow
her. They cannot be additional answers while she waited.
[Excerpts and call numbers](../../evidence/2026-12-14-player-attribution.md).

### What reached the final Writer

All six scripts supplied the same 23 inputs. All six final player
sections described the repeated behavior and kept motivation uncertain.
Two in each batch named a specific alternative passed over. Both
lighthouses defied the prediction.

| Waiting | First batch | Second batch |
|---|---|---|
| Lighthouse | Help Edda plan rationing | Confront the keeper or investigate the radio |
| Fair | Answer the merchants or Nella | Engage with the merchants or the summons |
| Caravan | Possible preference for watching, or persistence after interruption | Possible preference for watching as events unfold |

The Editor suggested a possible preference for observation in both
caravans and patience in the second lighthouse. In the second caravan,
keeping the tally was how the Writer interpreted Neri's “usual work”.
I count that as naming the job.

In the two fairs and the first lighthouse the Editor also kept a
standing mark about forgoing an answer, each grounded in input #1
alone. The demands preceded it in all three. A mark can fairly record
what **the protagonist** did. The second lighthouse is a weaker case
for a choice, since the Editor supplied the alternatives unprompted.
Neither silent batch attributed any play style, even in the uncited
fields.

**Exploratory check across updates.** Each of the 66 non-opening
waiting updates that could reach another Writer (11 per run) had one
reading citing *every* input so far. By the last such update, at 22,
the Editor's player section listed 12 input records (#10–21). The
previous reading carried the earlier IDs too. All 21 citations were
real and the line was identical. The Writer saw a count and span.
Valid references alone tell us little about how often the particular
choice recurred. Updates at 24 are excluded throughout.

### Could the player have answered?

In the second fair, “twice” fits the two latest instructions but only
one followed the runner's return at 21. This is an overcount on the
reading that `lately` refers to this visit. The runner had already
delivered an earlier summons and was still flagged present after 20.
The new demand to come **now** was visible only at 21. Editor call
35 included both inputs in order and the dialogue in its beats section.
The player section's “while” gives only the preceding actions.

No second overcount in the six comparisons. Nella's appeals at 17,
19 and 21 and the first council notice at 13 each had one later input
by the next update. Mara's two appeals at 18 and 22 had zero. The
Editor described each as just made. This check gives no reason to
expect a systematic counting error.

### Implication and reproduction

To test whether a situation draws a player in, record the **first
input possible after the specific offer**, what was still open, and
whether a prior request remained unfulfilled. Compare a fixed script
with a player allowed to react, varying whether and when the offer
appears. Count a changed instruction separately from a narrated
consequence. These runs establish neither deliberate avoidance nor
a harmful effect of the Editor's wording.

Plan `51a20d3`, timing extension `d753ab1`. Run
`PYTHONPATH=. python research/experiments/2026-12-14-player-attribution/trace.py`
from the root with the original records at `b522d5fd`. IDs are
`20261213-<time>-empty-chair-<silent|waiting>-<lighthouse|caravan|fair>`.
First batch 203137 (silent lighthouse 202852), second 203758. The
script checks inputs, stored readings and recorded messages. The
interpretations in the table and the timing judgments are mine.

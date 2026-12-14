# Whose shift did I agree to cover?

**A player can respond to a difference the engine has already lost.**
Jo can promise to take the shift of the person who whispered. Swap
the whisper between Ari and Bea. The displayed scene changes. The
baseline's saved state and the complete Writer and Editor messages
when handling the reply stay identical. Both answers cannot be
reliably recovered from those messages.

This follows the [fixed-script control](../2026-12-14-player-attribution/README.md).
That study asked when the player could answer. Here the question is
whether the engine can identify what they were answering.

## Paired test

At step 3 or 4, two baristas ask Jo to cover a shift. Swap one cue.
The player's instruction targets whoever gave that cue. Jo nods to
one of them and promises to take the shift. Keep the recipient's
name out of the response, state changes and summaries. Compare both
system and user messages across each pair, checking any difference for
the actual association with the right person. All replies are scripted,
including Genesis, through the baseline step loop. No model was tested.

| Cue | Writer answering the player | First Editor handling the input |
|---|---|---|
| Who raised a hand, in the action | Identifiable | Identifiable |
| Who asked about dawn, in dialogue | Identifiable | Only if the offer and answer reach the same update |
| Who whispered, in delivery | Identical messages | Identical messages |

These are the baseline results under neutral compression. With default
settings the step 3 offer and step 4 answer reach the Editor together.
For an offer at 4, the Editor summarizes it before the player can
reply and next runs at 6. Changing only `editor_every` to 5 restores
the spoken cue at review. So does keeping the speaker and their line
in the earlier summary, or naming the recipient in Jo's response. A
different response could rescue many real exchanges.

The paths are separate in `engine/baseline`. The Writer sees recent
beats. The Editor sees beats since the last summary. For a new input
its “while” field includes the preceding actions alone. Both roles'
beat records carry dialogue without delivery. The player reads delivery
in `Baseline._render`. The lab trace retains it too.

## Do the omissions occur in recordings?

Count each spoken line followed by a player input. Look for the speaker
and words together in the first Writer handling that input and the first
Editor reviewing it. Split at summaries between speech and input.

| History | Intervening summary | Writer | Editor |
|---|---|---:|---:|
| Six waiting scripts | No | 49/49 | 49/49 |
| Six waiting scripts | Yes | 36/36 | 0/36 |
| Simulated player | No | 6/6 | 6/6 |
| Simulated player | Yes | 5/5 | 0/5 |

No full speaker–delivery–line combination survived in either role.
The 36 missing lines preceded 21 of 138 scripted inputs. Those players
never referred back. The separate eight-step simulated player did.
Three of its five lines crossed the summary verbatim as earlier player
instructions. Harlan's replies survived in paraphrase. Mira's warning
in a waiting fair survived in her portrait.
[Examples with calls](../../evidence/2026-12-14-spoken-reply.md).
A missing quote alone is weak evidence of lost meaning.

## When the moment of reply matters

First, keep delivery in the beat records and copy the preceding speech
into the input when a summary separates them (`both`). This preserved
all immediate cues, at the cost of sometimes quoting a request twice
when the summary already included it.

Then delay **fulfillment**. A grinder drowns Jo out, leaving the
instruction owed. Check the Writer delivering it and the Editor
reviewing the resolution. A single intervening beat can lose the
words for the Editor if the initial offer and input were summarized
together. After four, even the Writer can no longer see the offer.
Attaching the preceding display to each input and showing it when owed
(`linked`) worked through eight beats of interruption.

Delay **the player** by one beat instead. Now that saved display is
too late. Keeping the most recent spoken exchange (`latest`) helps
until Ari adds “There's still coffee.” Keeping all beats with speech
from the Writer's four recent beats **at input time** (`window`)
still works after this remark, even with a further eight-beat delay
before fulfillment. Three intervening beats before input worked. Four
hid the cue from both roles. These limits depend on the neutral
summaries. Live error rates are unknown.

### How much extra material?

The `shared` variant keeps the same exchanges once by step. Each role
gets only missing steps, labeled with the relevant input IDs. It had
the same results as `window` on the pairs. Both variants passed a check
for every expected utterance across the recent windows of active
instructions, including the deferred ones. That was 526 appearances
in the waiting runs and 52 in the simulated run, counting a source
line once per call. Repeated uses in one run are dependent.

| Variant | Extra characters, six scripts | Extra characters, simulated | Copies repeated within calls, scripts / simulated |
|---|---:|---:|---:|
| Both immediate changes | 10,472 | 1,245 | 0 / 0 |
| Preceding display | 66,990 | 4,599 | 0 / 0 |
| Latest exchange | 32,966 | 1,849 | 68 / 6 |
| Four beats per input | 94,672 | 6,347 | 182 / 18 |
| Four beats shared | 57,920 | 3,899 | 0 / 0 |

Extra text across Writer and Editor messages is relative to baseline
(8,586,205 and 445,556 characters). Repeats count exact extra copies
of an otherwise unique line with speaker and delivery. Paraphrases
and copies without delivery do not count. Fixed replies isolate prompt
construction. The shared version retains speech in state and can
increase storage. Adding delivery to beat text could also change name
matching. No changes to history tags here.

**Next test.** Compare whether the right person later expects Jo to
show up, varying interruption before and after the input. Give the
other barista an independent reason to expect cover in some cases,
and let Jo decline in others. A prompt with the right evidence still
leaves the model to decide what Jo promised. The experiment leaves
the baseline unchanged.

## Reproduce

From the checkout root with dependencies installed, run
`PYTHONPATH=. python research/experiments/2026-12-14-spoken-reply/pair.py`.
Run `recorded.py` the same way with local records.
Plans and code before each comparison are in `3780122` (pairs),
`ed1a1fe` (recordings), `1aa8cf9` (deferral), `77932a3` (new remark)
and `0368685` (shared copy). Use the current scripts. Two initial
assertions caught a period stripped from an action and a multiline
match for a speaker. The checks now allow the stripped period and
parse one rendered line at a time against the applied beat.

The six records at `b522d5fd` are
`20261213-<203137|203758>-empty-chair-waiting-<lighthouse|caravan|fair>`.
The separate `20261212-214945-harness-check` ran at `4eaa8944` with
local changes, excluding the engine in the saved diff. All saved
baseline outputs and states reproduced. In 57 of 222 waiting calls,
only [archive label order](../2026-12-13-archive-coverage/README.md#did-departures-cause-the-repeated-returns)
differed from the originals. Counts agreed. All 13 Writer and Editor
calls in the separate run matched. Replays used recorded inputs and
replies throughout, without replaying the player role.

# Can naming an old boat bring back the player's choice?

Exploratory offline counterexample, baseline `a43df7f`. From the checkout root run
`PYTHONPATH=. python research/experiments/2026-12-13-mark-recall/probe.py`.
No lab run or model calls.

Jo names boat0 Kestrel, then names up to twelve other boats on separate
visits. Each time Jo is in the preceding scene and in the moment that
answers the input. Each choice gets its own standing mark (the Editor's
record of a player contribution). Only Jo is present when the player asks
"What did I call boat0?"

We construct only the records needed by the player sections, using
`PlayerMemory.hear`, `land` with synthetic Editor updates and both real
formatters. We vary the number of newer choices and remove Jo from
selected historical entity lists **after** recording, holding the query
and scene fixed. The last two rows instead ask "What did I call that boat?"
with no identifying cue. Each cell gives all tested counts of newer
choices where the original record appears.

| Remove Jo from | Writer mark | Editor mark | Editor original input |
|---|---|---|---|
| Neither | 0–4 | 0–9 | 0–9 |
| Marks | 0–12 | 0–9 | 0–9 |
| Inputs | 0–4 | 0–9 | 0–12 |
| Both | 0–12 | 0–12 | 0–12 |
| Neither, no cue | 0–4 | 0–9 | 0–9 |
| Both, no cue | 0–1 | 0–3 | 0–3 |

## Why an exact match buys nothing here

In `engine/baseline/context.py`, `_marks` takes the newest eligible
standing marks. Any overlap with `in_play` qualifies. Once every mark
includes Jo and Jo is present, every mark qualifies. Naming boat0 adds
no priority. The limits count records in insertion order, not elapsed steps.

The Editor has a second path. `format_player_editor` selects up to ten
earlier inputs, then also qualifies marks citing those inputs. With Jo
on every input, the ten latest inputs can fill all ten mark slots even
after Jo is stripped from marks. Removing Jo only from inputs brings the
original instruction back, but leaves out the mark ID the Editor is
asked to supply to replace a choice.

## What to test next

Dropping Jo outright loses incidental coverage when the cue is absent.
That control measures availability only. Nothing singles out boat0 as the
right referent of "that boat". Try prioritizing explicit references in
both lists and filling remaining slots by recency. Test against cases
where the player names a bystander but means the most recent boat.

This isolates selection given successful recording. It says nothing about
how often these tags co-occur in play, or whether the model would answer
correctly. Names could also survive in entity state, summaries or other
parts of the prompt. The probe omits those channels.

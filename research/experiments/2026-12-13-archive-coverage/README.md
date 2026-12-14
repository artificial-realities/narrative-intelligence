# Could any entity retrieve an older summary?

## Plan

The [paired test](../2026-12-13-return-memory/README.md) and a look at
one silent lighthouse call suggest a distinction. The roles might fail
to ask for the right entity, or the recent cast might leave **no**
entity that can bring an old summary back. Count these separately
before investing in better cues.

Use the six local 24-step empty-chair histories, as they finish, without
making new calls. The silent lighthouse is exploratory. Report the
other five separately as new data. Prediction before scoring them:
in at least three of the five, the Writer cannot retrieve any older
summary for more than half the steps when there is one. The setting
encourages remaining with the same cast.

Count one opportunity per role and step with an older summary at call
time. For each, test whether any single entity could retrieve any such
summary and whether the actual prompt includes one. Also count distinct
older summaries per opportunity to expose cases where one eligible
record masks many others. Exclude checkpoints from these counts. The
test concerns the archive route alone, regardless of other ways the
role could know the same information.

## Results

The prediction missed. Only **two of five** fresh histories met the
criterion, the two silent runs. Whenever any older summary was eligible,
the actual prompt already included every eligible one. Yet 72 appearances
of retrieved summaries across both roles represented just **four**
different records.

| History | Writer steps | Writer records | Editor steps | Editor records | Steps covered by the retrieved summaries |
|---|---:|---:|---:|---:|---|
| Silent lighthouse (exploratory) | 0/8 | 0/12 | — | — | none |
| Silent caravan | 0/8 | 0/12 | — | — | none |
| Silent fair | 0/8 | 0/12 | — | — | none |
| Waiting caravan | 12/16 | 12/72 | 3/5 | 3/15 | 5–6 |
| Waiting fair | 16/16 | 28/72 | 5/5 | 8/15 | 1–2 and 5–6 |
| Waiting lighthouse | 16/16 | 16/72 | 5/5 | 5/15 | 1–2 |

Steps count calls with a return over calls that have something older
than the recent window. Records count returned summaries over all older
summaries, counted again each time the role is called. For example, in
the waiting lighthouse the Writer received the first summary at all 16
opportunities. Across those calls 72 older summaries were available
counting repeats. The silent Editor had no opportunity because at most
five summaries existed before its last call and it reads six.

### Reproduce

At `61ea12e` run
`PYTHONPATH=. python research/experiments/2026-12-13-archive-coverage/measure.py`
with local records from `b522d5fd` (same engine). Run IDs are
`20261213-202852-empty-chair-silent-lighthouse` and
`20261213-203137-empty-chair-` followed by each of
`silent-caravan`, `silent-fair`, `waiting-caravan`, `waiting-fair` and
`waiting-lighthouse`.

For each role's first call per step, take the previous step's history.
Both roles see that archive until the Editor reply lands. Try every
known entity ID alone in `coming_back` and `_past`. Check the union
against the last summary tagged with each ID outside the recent window,
excluding IDs tagged inside it. Read the actual spans from the
"last part of the story" labels in the recorded messages. Repeated
calls within one story share their history and are highly dependent.

### Limits

These players are silent or repeat a request to pass time. Speaking also
changes Editor cadence, hence how fast summaries leave the window. The
contrast cannot isolate the effect of player intent. Nor did we measure
need, use or forgetting. The same detail may still be in another section.
Better cues alone cannot reveal more older summaries at these fixed
snapshots. Changing who counts as present or how summaries are indexed
could change them.

An unexpected clue in the return labels was that the same characters
kept triggering returns after their narrated departures. Check whether
the world still counts them as present before treating these as examples
of characters re-entering a story.

## Did departures cause the repeated returns?

Exploratory follow-up on the same six histories. The returned summaries
often named characters whose prose said they had left. In five runs we
found 16 updates with `present: false`, including things carried away.
**All 16 became present again within the very same moment.** Twelve
also lost a different resolved destination.

For example, inspect step 2 of `20261213-203137-empty-chair-waiting-lighthouse`
at `b522d5fd`. The Writer included `edda_sorn` in the departing moment's
`in_scene` and set `present: false`, `location: cooperative_store`. The
recorded state has `present: true`, `location: lantern_head`. The Writer
is asked to list anyone participating during a moment. After applying
the updates, `validator.apply_moment` uses this list as the occupants
at the end and moves them all back. Being seen leaving and being gone
afterwards need to be representable together.

| History | Overridden exits | Different destinations lost | Summary appearances lost / gained with exits honored |
|---|---:|---:|---:|
| Silent lighthouse | 4 | 3 | 0 / 0 |
| Silent caravan | 0 | 0 | 0 / 0 |
| Silent fair | 2 | 2 | 0 / 0 |
| Waiting caravan | 4 | 4 | 0 / 0 |
| Waiting fair | 5 | 2 | 0 / 0 |
| Waiting lighthouse | 1 | 1 | 0 / 0 |

At `af0df32`, run
`PYTHONHASHSEED=1 PYTHONPATH=. python research/experiments/2026-12-13-archive-coverage/exits.py`.
The in-memory baseline replay reproduced every saved step state. In the
second pass, explicit departures win immediately after each moment.
Participation and the whole summary and checkpoint history stay intact.
The same 72 older summary appearances survive, matching on run, call
and covered steps. Other cues suffice, including characters recalled
by name or location. The stale flags were real but unnecessary for
these returns. The control freezes replies even when messages change.
It cannot tell us what the roles would do with the corrected world.

A separate replay issue surfaced. With that hash seed, two silent caravan
calls and fifteen waiting caravan calls differed from the original prompt
hashes. Sorting only the lists of IDs in archive labels made every message
match. The entity IDs, covered spans and texts used in this analysis agree.

**Replay fix.** Baseline now breaks ties on last appearance by entity
ID. Run the command above with `PYTHONHASHSEED=1` and again with `2`.
Across 210 baseline calls the combined digest used to differ. With the
tie-break it agrees. Expect divergence from historical prompts with
another order (38 of these 210 calls). At a retrieval cap this can
also affect which tied records fit. It changed no returned summary
spans or saved step states here. This checks fixed replies only.

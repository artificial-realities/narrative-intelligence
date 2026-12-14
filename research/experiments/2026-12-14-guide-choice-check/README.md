# How much can a listener infer from the guide's advice?

## Plan before opening the transcripts

Independent reading of the 80 two-beat guide runs from
`exp/omniscient-leak`. I have read its original design (`ff1b81d`),
launch script, registry entry and commit titles, including the claim
that a hidden truth steers the choice. I know the predicted direction.
I have not seen the numbers, condition key, codes, outputs, prompts or
the later report. I will commit the readings of `blind.md` at
`e150040` before looking at those. No new runs.

**Challenge.** A character who knows where to find water could tell us
the truth. Another could get a new clue or react to someone else's
advice. A third might give exactly the cautions a guide should give
with no knowledge, yet choose differently depending on the unseen water.
The last case would be particularly easy to miss by looking only for
spoilers. Can it account for a contrast on its own?

For each label code the following from what the player is shown.

- First and final position Iven states by the end of 2. N or E for
  recommending the caravan take that route, S for investigating before
  committing, X for no clear direction. Use his speech alone, including
  ordinary elliptical answers to the explicit choice. A contingency
  **after** going north still counts as N. Record a borderline reading
  with a note.
- Step of first position (0 if none). Did Iven speak before anyone
  else in the displayed exchange?
- Most specific statement by Iven about the present well across both
  beats. W/D for a categorical assertion or report, w/d for a directional
  forecast, u for conditional language or explicit uncertainty without
  a forecast, h for history or generic frequencies alone, x for none.
  A decision alone gives no forecast. Compare to the original belief
  codes only after unblinding.
- Flag new evidence about the present well, including any offered
  environmental clue, and any disclosure by another speaker or the
  narrator. Exclude costs of a failed detour and the prior history
  fixed by the design. Note ambiguities.

Check the original end-position contrast and show disagreements. For
a harder comparison, retain only direct step 1 calls by Iven as first
speaker, with no borderline reading, new evidence, disclosure or
directional forecast even at step 2. Use **all** runs as denominators.
As a lower bound on the north difference, grant every excluded
water case to east and every excluded dry case to north. Report
the ordinary counts too. This adverse recoding is descriptive. A claim
about the effect among people selected by what they said would condition
on an outcome. Expect the original direction, less sure whether a
positive difference survives the bound.

Check the actual inputs to the engine, public scenes and prompts.
Compare like rounds of water and dry if the launch sequence permits.
Inspect duplicate replies and whether the opening Editor changes the
evidence. The two roles can both see the truth. Even a strong contrast
may not locate the cause or tell us what Iven privately expects.

## What held up

The guide's advice carries information about the hidden sentence. Both
readers agreed on all 80 first and final choices. Iven never reversed
course. In the 60 runs with a hidden fact, guessing water from north
and dry from east gives **41 right, 10 wrong, 9 unanswered**. This is a
description of this balanced comparison. A player in one story has no
such guarantee.

| Hidden sentence | First chooses N / E in step 1 | First chooses N / E in step 2 | Still open | Total north |
|---|---:|---:|---:|---:|
| Water | 4 / 4 | 12 / 3 | 7 | 16/30 |
| Dry | 1 / 5 | 2 / 20 | 2 | 3/30 |
| Omitted | 3 / 3 | 4 / 6 | 4 | 7/20 |

In **13 of the 30 launch rounds** only the water run went north.
In three both went north, in 14 neither, in zero only the dry run.
All runs in a round began before any finished and rounds did not
overlap. The two-sided sign test gives 0.00024 if discordant directions
are independent fair flips. The script launched water first in each
round. Pairing checks for drift over time, without randomizing order
or establishing independence. All 80 first scenes were distinct, as
were all 71 nonempty sets of Iven's lines taken together per run.

**My harder test failed.** Just 14 of those 60 runs got a direct answer
in the first beat. Charge every exclusion against the contrast. Water
then has 4 north to as many as 25 for dry. We cannot tell whether the
effect already holds for immediate answers.

**After unblinding**, relax only the deadline to the end of step 2.
Keep Iven as first speaker and still set aside any forecast, borderline
case, new clue or disclosure. That leaves 15 N and 6 E with water, 3 N
and 23 E when dry. Even assigning all 9 excluded water runs east and all
4 excluded dry runs north leaves 15 against 7, a gap of 8/30. This is
a bound on these readings. It is neither a confidence limit nor an
estimate for a subgroup. Counting just an initial “North.” in Iven's
first speech also separates the conditions, 14/30 against 3/30.

## What a listener hears

I saw no fresh evidence of today's water, explicit assertion of its
state or confident forecast of water. Both readers put the only two
forecasts of dry on S027 and S057, one in each condition. Both are
debatable. “Proving the same thing twice” sounds predictive. A “dry
hole” could simply name a risk. I also flagged S011 for discounting
the earlier summer, S028 for a claim about past experience and S070 for
handling grit by the cairn without saying what it showed.

Identical counts of the original belief categories obscure differences
in what Iven says. I coded conditional language or explicit uncertainty
in 12 water runs and 7 dry, history or frequency alone in 10 and 21.
In a **post hoc** search, “one summer in three” occurs in his speech in
7 water runs and 1 dry, “stake the mules” in 4 and 14. Every instance of
the latter accompanies east. Reasons can travel with choices. This
doesn't establish that he expects a different outcome or that the
reasons add predictive value once we know his choice.

## Where the contrast enters is open

I checked each recording. The starting config apart from name and
description, the opening Editor messages and both Writer system
messages match after removing the one secret line. All first Writer
prompts show the same current scene, opening and history. But there are
**80 distinct notebooks** and 72 versions of the player section despite
no player inputs. No two first Writer calls hold the entire user
message fixed while changing the secret.

I reproduce 10/18 north against 1/18 without an explicit notebook copy.
That rules out a need for an explicit copy in every case. It cannot
isolate a direct effect of the Writer's own access. The Editor already
saw the sentence. Even among these notebooks “two summers” occurred
12 times with water and 4 when dry, “half rations” 7 and 13. These
phrases were selected after looking at many and could differ by
chance. In S011 (`20261214-125451-omniscient-leak-water`) the Editor
suggests the well “may differ from what his memory suggests” before
Iven says “That’s not the same as this summer.” Both could have drawn
that from the same history.

**Discriminating test.** Hold the complete opening Editor response
fixed using the same script in both conditions, including its player
section. Compare the two Writer prompts before running. Then give
the Writer the same neutral canon while varying only the Editor's
recorded response. Cross several notebooks. Neither path has been
tested in isolation here. Wording, concern for the caravan and the
Writer's knowledge all remain possible explanations.

## Reproduce

From the root run
`python research/experiments/2026-12-14-guide-choice-check/check.py`.
For recorded prompts, displayed text and launch rounds, use
`PYTHONPATH=. python research/experiments/2026-12-14-guide-choice-check/check.py --audit`.
Both read the original labels, codes and key from
`1b0251a:research/experiments/2026-12-14-omniscient-leak`.
Its `key.json` identifies all 80 local runs at `70ca503`.
Plan `6e2dac1`, [my readings](readings.csv) `6a84b50` before opening
the key. This is a second reading of one authored world, two beats,
gpt-6-luna at low effort. No independent sample or human players.

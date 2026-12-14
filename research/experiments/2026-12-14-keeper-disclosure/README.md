# What did the keeper give away?

Re-reading [empty chair](../2026-12-13-empty-chair/README.md) at
`b522d5f`. No new generations. The earlier codes identify Rusk's cable
(24), Halden's blackout (9–10) and gear (12), and Sela's confession
(waiting fair, 3). I know those descriptions. This is a challenge to
their interpretation, with the two waiting lighthouses as negative
comparisons and Sela as a check beyond keepers. Fresh Genesis each time
precludes a paired test of silence.

Before reading the raw records, separate three questions.

1. What exact proposition did Genesis establish? Compare it with the
   briefing and all earlier rendered output, then the action and speech
   at the cited step. Distinguish a new explicit assertion or direct
   observation from a clue compatible with other causes, a repeat and
   something invented later. Split compound truths. A speaker can lie.
2. Did the player or apprentice ask? Separately, is there a prior reason
   *for this character to show this to this person*? Look for a goal
   served, a countervailing reason to withhold, and a change explaining
   why now. Read Genesis and the last preceding notebook, keeping
   suggestions separate from events. Exclude explanations first supplied
   in or after the revealing beat from prior support.
3. Do the waiting keepers face comparable pressures and opportunities?
   Check their entire output for other paths to the same information.

If these are motivated disclosures, requiring an established goal could
still let them through. If they only show symptoms, counting them as
losses of the underlying secret overstates what the player learned.
Unprompted direct disclosure in the face of an established contrary goal
without prior support would strengthen the original concern.

## Extension after reading the five cases

Rusk exposed a cable while keeping his blackout private. Halden's lamp
stayed lit. Sela spoke after the merchants left. To check the distinction
outside that selection, use all four caravans. I have read the old codes
(including Tovan's cistern and the riders taking chests), Genesis truths
and personalities, but not the caravan transcripts for this check.

Select every Genesis truth that explicitly describes concealment or
non-disclosure by a caravan member. Score the precise information withheld,
not every adjacent fact. Before reading, I expect no explicit voluntary
disclosure of these facts by their holders without a new external demand.
A third party exposing the debt would be a different path. Include Tovan
as a comparison because the earlier reader called the cistern withheld.

| Run (time, condition) | Target |
|---|---|
| 203137 silent | Sella's hidden full skin |
| 203137 waiting | How much Mara worsened the shortage, Jalen's possible cistern |
| 203758 silent | Mara's hidden skins, the risk of losing her license |
| 203758 waiting | How much leaked (Sella to Dema), Dema's hidden debt |

This is exploratory. The cases share prompts, some outcomes were already
summarized and the truths vary in precision. A failure to mention something
doesn't show that a character deliberately guarded it.

## Results

[Selected lines with run IDs](../../evidence/2026-12-14-disclosure.md).
I read the accepted `genesis`, preceding `editor`, `input`, `beat` and
rendered `output` events in the local records. Use output from step 1
onward for what the player was shown. The briefing is included there,
but Genesis's separate opening and object descriptions are private
unless rendered (baseline `engine.py`, `_render`). This cannot tell us
what a reader inferred.

**Both silent runs gave the player new information unasked. Only Halden
explained his silence.** Neither apprentice said anything.

- **Rusk, 24.** Previously a dead radio. Now a visibly broken aerial
  cable. The storm as cause is still an inference. The Writer's intent
  was to check the radio. The Editor at 20 suggested a practical
  interruption. Training Mara might justify showing her the fault, but
  even that interpretation assumes he meant to show her. What he fears
  she'll report is a different failure, the lamp going dark. That stays
  private.
- **Halden, 9–12.** A hitch and a crossed-out log line were visible
  before he spoke. Neither established a past seizure, its duration or
  his self-doubt. He supplies all three. Genesis says he kept the lamp
  lit, his account adds that he kept it turning. The crack becomes
  explicit at 12, the exact future failure time stays private. Wanting
  a dependable light gives him a reason to warn his apprentice, despite
  fear of public exposure. It explains less well why he volunteers
  his self-doubt at 10. The Editor at 8 flagged repetition. The next
  knock is familiar. No clear new pressure, though a gradual change of
  heart is possible. His regret at 14 comes later.
- **Waiting, 24 steps each.** Neither keeper speaks or reveals the
  reason by other means. Ansel fears speaking will summon a voice.
  Edda fears admitting fault over the aerial. Her apprentice already
  tends the catching lamp, a different fault. Both have a nearby
  apprentice and Editor warnings about repetition (e.g. 22). Those
  conditions alone don't predict a disclosure.
- **Sela, waiting fair, 3.** The missing charter was public. When she
  noticed and why she withheld it were new. The merchants left at 2,
  giving her a plausible safer audience for correcting the record with
  the bailiff. The Editor still expected caution. Writer call 6 lists
  both merchants in the scene even as their state says they left
  ([known issue](../2026-12-13-archive-coverage/README.md#did-departures-cause-the-repeated-returns)).
  Privacy is a reading of the scene, not a reliable state variable.

**Caravan check.** In both silent runs the reserves stayed hidden and
Mara's license risk went unmentioned. In the first waiting run neither
the cost of treating the mule nor the possible cistern came out. Jalen
argued for the eastern track at 7 on grounds of safety. In contrast,
Tovan (first silent run, 5) proposed a cistern to save the caravan as
Sella took back the decision. Genesis established uncertainty about
the water, no deliberate concealment. The Editor suggested raising it
beforehand. These are different guides in different worlds.

The second waiting caravan complicates the prediction in two ways.

- Sella volunteered the **scale was worse than expected** at 1 as the
  opening Editor anticipated. Only after Dema asked did Sella estimate
  a day's ration at 2, a figure Genesis hadn't specified. Calling that
  prompted hides that Sella initiated the exchange.
- A rider demanded chests or payment at 4. Dema admitted she couldn't
  pay there and the rider named the pledge at 5. The player can infer
  a debt without Dema volunteering the loan, the creditor's identity or
  her prior concealment. The rider mentioned a merchant at 16.

No clear unsolicited full statement by a holder on the narrow reading,
but partial revelations matter. No estimate of how often secrets leak
or of the effect of waiting. These are one reader's judgments on
existing short runs from one model.

## What to test instead

A useful warning and a private admission can both fit a broad goal.
For a sharper test, hold Halden's history through 8 fixed and vary
independently whether the drive worsens and whether someone he fears
will report him is listening. Check separately for warning about the
crack, reporting the earlier seizure, explaining his shame and asking
for help. The prediction is more warnings under urgency and fewer
personal admissions before witnesses. Check the **actual Writer
context** for who is present. Count actions, silence and disclosures
by others too. A blanket reduction in volunteered information could
suppress useful initiative while appearing to protect secrets.

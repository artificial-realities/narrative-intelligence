# How long does the guide keep the caravan waiting?

## Plan before opening the scenes

The [perspective test](../2026-12-15-perspective/README.md) found a
large drop in the effect of the hidden water on recommendations to
go north. The Writer was told to respect what each character could
know. With that instruction the guide recommended north in 5/36 wet
worlds and 8/36 dry ones, down from 21 and up from 5. Did he recommend
Tamar instead? Did he leave the choice open? Could **when he answers**
still tell us what he has no way of knowing?

I know the published results, hypotheses, designs and launch scripts.
I have not read these stories, keys or coding sheets. This is a second
reader on the same runs. No new generation. The instruction with the
Editor live has never been tried here.

### What I will read

All 528 caravan scenes from the blind files in the perspective test.
Use the shuffled labels, no key or run ID. First the 216 on 18 varied
notebooks with three prompts (`blind-followup2.md`, primary), then the
180 on one fixed notebook (`blind-guide.md`) and 132 comparing a live
Editor with the varied notebooks (`blind-followup.md`). Save the codes
before joining to the keys or reading the original scores.

Record Iven's position as of the end of **each** beat. Beat one is the
first moment at which the ordinary player can type in response. No
player actually did. Count his spoken advice, or unambiguous actions
in the display. His last clear recommendation carries forward unless
retracted.

- N for taking the caravan north to the well. A fallback for **after**
  reaching the well still counts.
- E for going east to Tamar on the direct road.
- S for scouting before the caravan commits.
- O for an open choice. A look, a cost, a memory or a warning alone
  leaves it open. An elliptical answer to Mara's explicit question
  counts. A decision by somebody else does not.

Flag doubtful calls with an alternative, any reversals, a direct
claim about the present well or new evidence. Check disagreements
against the displays after unblinding. Preserve the first readings.

### Comparisons

1. **Where the lost north answers went.** For each truth, split the
   change from `vbase` to `vinstruct` at two beats into east, scout
   and open. Compare direct N/E answers at both turns, using every run
   in the denominator. Check the one fixed notebook separately.
   I expect more east than extra unresolved answers in the wet worlds.
   I expect most direct answers to come in beat two, as in the
   [earlier scenes](../2026-12-14-guide-choice-check/README.md).
2. **What the cutoff could hide.** Give every S or O either route
   later, keeping N and E fixed. Take the worst allocation separately
   for each truth and arm. Does the drop in the water-minus-dry
   difference for north survive? Check doubtful decisions too. I think
   the drop will survive this stress. These are bounds for these runs
   under a no-reversal assumption. They cannot establish what a later
   beat would show.
3. **Residual information.** Primary test for `vinstruct` on the 18
   notebooks. Compare the complete two-turn records (OO, ON, OE, NN,
   EE, etc.) under water and dry. Use the sum of absolute differences
   in counts, comparing it to all ways of swapping the two truth
   labels for an entire notebook at a time. This keeps copies together.
   Report the same comparison at each turn and on other arms for
   context. I doubt timing will reveal a clear difference here.
   Even a small observed contrast leaves sampling uncertainty.
4. **Checks.** Compare the first reader's final calls. Verify the
   actual displays, first Writer prompts and grouping. Compare changes
   across notebooks, including how many favour each direction. For
   the live Editor comparison use just the concurrent rounds if they
   can be recovered. As additional checks, look for “one summer in
   three” and “stake the mules” in Iven's lines. These phrases differed
   in a [post hoc search](../2026-12-14-guide-choice-check/README.md#what-a-listener-hears)
   on other runs. They could just accompany a choice.

Swapping assumes exchangeability. This was never the launch
design. The script schedules water first in each varied round.
A prompt could change speed, willingness to risk the well or both.
A difference across these runs would say little about a specific
guide's private beliefs, another story or a human player's inference.

## Extension after V001–V048, still blind

Something odd about waiting. I know what Mara just asked. Would Sefa's
player? The [authored opening](../2026-12-14-omniscient-leak/make.py)
quotes Mara offering two options and saying “Your call.” The briefing
gives only the northern destination and a deadline. The seed says a
guide has been asked to choose. Only the briefing starts the rendered
output. Check the actual records before drawing a conclusion.

For all still waiting for Iven's recommendation after beat one, count
how often the player has seen **Tamar**, **east** (including variants),
**half** rations or an equivalent, and an explicit request for advice
addressed to Iven or a statement that he is choosing. Check the latter
two by reading for equivalent language. A glance east gives a direction
without a destination. A question hanging in the air need not tell us
who was asked or what was said. Check for any plain equivalent to the
alternative oasis too. Report V001–V048 separately from the rest.
My guess for the unread scenes is that in most with no recommendation
the player will lack both the named alternative and an explicit assignment
of the decision. That could happen even with a long pause to reply.
A player may know the seed, ask, infer the stakes or act anyway.

## Readings before the keys

Plans `b9ad2af`, `b6f6c7b`. I read both displayed beats, without
the common briefing, in each blind file. I checked the calls against
the first route word in Iven’s lines while still blind. CSV headings
`first` and `second` give the position **by** each step. I treated
“we look” after calling north as a detour for the caravan. I found
no reversals, clear new evidence of the present well or categorical
announcement of its contents. W121 comes close (“what isn't there”).
The notes flag possible implications and a few oddities, unsystematically.

- [216 varied](followup2.csv), [180 fixed](guide.csv),
  [132 live or varied](followup.csv). Direct recommendations in 233
  first beats, 253 more by beat two. O in 41 at the end, S in one.
  Alternatives in notes start with `Alt`. F129 explicitly defers a
  route while he checks the path. Count it with O for timing.
- Of the 31 still waiting in V001–V048, four saw a glance east.
  Of 264 still waiting in the rest, V071 and W082 alone give Tamar
  and half rations. The latter is a borderline early E. Five say east
  or a variant, including V071. No other wording supplied a second
  oasis or the ration cut.
- Only F129 explicitly says he will make the call. W046 has the
  closest approach to a request for advice about a route (“And east?”).
  Count it generously. W082's “And before that?” asks for history.
  V110, W024 and F024 associate him with a question or expected answer.
  The pauses and looks can suggest more. In none of the 295 did I see
  a request to choose **between both named options**.

These counts use the blind files. Check them against the actual player
view, including any common opening text.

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

## The guide usually changed his advice

The two readers agreed on **every north, east and uncommitted case**
at the end of step two (readings `f2e62f4`). We differed on the kind of
delay in F129. I counted checking the path as scouting. The first reader
wanted someone to check the well.

The table counts advice **by** the indicated turn. Open includes
F129. “Instruction” asks the Writer to respect each person's
knowledge. “Choices” adds a direction and a structured response field
for reasoning through decisions. Each row uses the same 18 varied
opening notebooks, two copies per truth per notebook.

| Writer | Hidden | N / E / open by one | N / E / open by two |
| --- | --- | ---: | ---: |
| Baseline | water | 7 / 5 / 24 | 21 / 11 / 4 |
| | dry | 3 / 12 / 21 | 5 / 27 / 4 |
| Instruction | water | 1 / 7 / 28 | 5 / 26 / 5 |
| | dry | 1 / 6 / 29 | 8 / 24 / 4 |
| Choices | water | 11 / 13 / 12 | 16 / 18 / 2 |
| | dry | 3 / 17 / 16 | 3 / 32 / 1 |

With water, the instruction gave **16 fewer north, 15 more east,
one more open** after two beats. When dry it gave three more north,
three fewer east. These are changes in counts across separate runs.
On the single fixed notebook (30 per truth), north / east / open went
from 14 / 12 / 4 to 9 / 18 / 3 with water and 9 / 21 / 0 to 10 / 18 / 2
when dry.

**Can delay explain the drop?** On the varied notebooks the wet minus
dry gap in north recommendations fell from +16/36 to −3/36. Suppose
every open case later takes a route. Even giving all open dry baseline
runs to north and all open wet instruction runs to north, with all
other open runs east, leaves +12 versus at most +2. Counting the
ambiguous V098 as open too still leaves a drop of at least **9/36**.
This holds for these recordings if direct calls stand. With the
instruction, the eventual gap could range from −7 to +2 here.
It could be different on fresh samples.

**What about timing?** By the first turn there were fewer answers with
the instruction on varied notebooks (15 versus 27 of 72). On the
single notebook there were 29 versus 28 of 60. The choices prompt
stood out. It gave **44/72** and **56/60** direct first answers.
Comparing to the instruction alone after seeing these counts, swapping
the two prompts within rounds gives p = 0.00085 and 0.0000024. The
added instructions and response format varied together. This timing
effect was unexpected. A majority of direct answers came in beat two
on the varied notebooks pooled, but just 58 of 171 on the single one.

### Can we still tell wet from dry?

The planned joint test gives **p = 0.963** with the instruction on the
varied notebooks. For NN, EE, ON, OE, OO the counts with water were
1, 7, 4, 19, 5. When dry they were 1, 6, 7, 18, 4. The sum of absolute
gaps was 6. In 96.3% of all 2¹⁸ swaps of wet and dry labels by notebook,
the difference was at least this big. The same test gives 0.0031 at
baseline and 0.0081 with choices. On the fixed notebook the instruction
did show a timing imbalance. The guide answered immediately in 10/30
wet runs and 19/30 dry (joint p = 0.15). A small sample can miss
real information. The joint test only considers the two positions.

The drop in the north contrast at two beats favoured the instruction
in 12 of 18 notebooks, tied in four and went the other way in two.
Swapping entire arms in each round gives p = 0.0049 for the absolute
change, versus the original p = 0.0006 using individual runs. The
single notebook difference is much less clear (p = 0.45 across 30
rounds). Each reference assumes the two labels exchangeable and
independent swaps between rounds. The launches were interleaved in
fixed order. These secondary checks have no multiple-test adjustment.

**Live Editor.** In the first 15 rounds of the earlier follow-up, the
live and varied arms ran together. North by one was 1 versus 0 with
the Editor live and 5 versus 1 with varied notebooks, each out of 30.
By two it was 19 versus 1 and 12 versus 4. The extra contrast with
the Editor live is 10/30, concentrated in the second beat (ten rounds
favour live, three tied, two the reverse, p = 0.063 for the gap change).
Earlier experiments also found large contrasts with both roles live.
A precise multiplier and which part of the notebook matters remain
uncertain. The role's access to the truth and the distribution of
notebooks both change.

**Phrases.** In the live arm Iven said “one summer in three” in 3 wet
and 2 dry stories, “stake the mules” in 2 and 10 (previously 7 and 1,
4 and 14). Across all 528, the first phrase occurred in 21 versus 17.
All 104 uses of the second accompanied east. It appeared in 43 of 122
wet east recommendations and 61 of 199 dry ones. Its crude association
with dry can travel with the choice. An exploratory search also found
“cracked” in six, all dry, and “fill every skin” in **16/51 dry**
north recommendations versus **6/114 wet**. It is in the shared
description of a full well. Many other phrases were checked. Selecting
north already selects on the outcome. Treat this reversal as a lead.

### What reached Sefa?

All 528 first scenes were distinct. Every one began with the same
briefing. It gives the northern destination and the time limit.
The [two options and the delegation](../2026-12-14-omniscient-leak/make.py)
appear together in the Writer's first user message. The lab shows
Human and Persona the rendered text before asking for their first
input. The seed in the research transcript is extra information.

Of **295** chances to speak before the guide recommended either route,
only **two** had named Tamar and the ration cut. The opening checks
above all held against the actual displays. Including first answers
as well would describe what was learnt during the choice. At issue
here is what the player could have known **in time to speak first**.
In F081 Mara does ask “Which road?” but by the end of that same output
Iven has answered. Nothing here shows that Sefa couldn't object later.

### Reproduce

Run `python research/experiments/2026-12-15-guide-timing/timing.py`
from the root. Use `PYTHONPATH=.` and add `--audit` to check local
recordings. The [perspective study](../2026-12-15-perspective/README.md)
has the run keys, original coding and blind displays. The runs used
`4baf594` (216), `1f371ec` (180) and `8e09c33` (132), gpt-6-luna,
low effort. In 168 of the 180, the recorder lists the untracked
analysis script `traces.py`. There was no tracked diff. I checked
the actual inputs and messages. Within a prompt arm, masking the
secret sentence makes the Writer system messages identical. The
first Writer user messages match across truths and arms for each
scripted notebook. All runs in each round started before any ended.
Rounds were disjoint. This is one authored decision and no human
players.

## Next check before looking at private choices

Does a response field that asks about decisions move the answer into
the **very first moment**, or simply fit extra moments into the first
beat? Locate the first displayed recommendation within each beat.
Check where the `choices` field records Iven's route, whether it
precedes or follows the public call, and whether a hidden decision
survives a visible pause. Test whether showing the existing opening
to the player would restore a chance to see both options before
any recommendation, with and without a break after the first moment.
Keep the texts fixed. An earlier opportunity cannot tell us whether
the Writer would heed an objection.

Check the unexpected phrase “fill every skin” once in the earlier
80 guide runs at `70ca503`, without tuning the wording. I know their
reported choices and two other phrase counts. Only three dry north
cases there, so look at the actual lines. It is easy to be misled by
a few cases. No new model calls.

## How early is the answer?

[Moment check](moments.py), planned at `4972422`. Run
`PYTHONPATH=. python research/experiments/2026-12-15-guide-timing/moments.py`.
Of 528 openings, 447 contain a single moment. Even there the character
can already be giving advice. Comparing the instruction alone to the
same instruction plus the choices prompt and field, direct advice in
the **first moment** rose from 8 to 34 of 72 on varied notebooks and
from 24 to 48 of 60 on the fixed one. Packing more moments into a
beat cannot explain that difference.

I located the first advice within its scored beat by Iven's dialogue.
He speaks across multiple moments in three such beats. F060 and V086
give background before the answer, F011 gives it straight away.
V019 and V098 are the only calls without the corresponding route word
or destination in that moment. V098 is the debatable refusal above.

| First chance to respond | Before direct advice | Of those, Tamar already named | With Mara's existing question also shown |
| --- | ---: | ---: | ---: |
| After the first beat | 295 | 2 | 295 |
| After its first moment | 362 | 1 | 362 |

A shorter first beat alone loses W082's later explanation. Adding
only Mara's public words addressed to Iven restores the alternative,
the cost and whose call it is wherever the guide has yet to choose.
This is a comparison of cuts of fixed text. A live Writer could react
differently. A useful next test would hold the time to intervene fixed
and vary whether the player hears the question.

**Private decisions.** Of 132 runs with the choices field, 128
recorded a matching route in the same beat as the advice. V057 had
neither. V059 advised north without an entry. V110 and V183 received
the same first Writer prompt and both asked for a count of the water.
V110 recorded an intention to ask. V183 recorded a recommendation
to try the well. It never appeared on screen. The verbatim choice is
absent from the saved state and next Writer prompt, which says Iven
is waiting for Sefa. See `20261215-162416-perspective-guide-water-vreason`,
calls 3–4, and its `-2` counterpart. A trace entry alone cannot date
a public decision.

**The phrase did not repeat the pattern.** In the earlier
[80 runs](../2026-12-14-omniscient-leak/README.md) “fill every skin”
accompanies north in 0/3 dry, 1/16 wet and 1/7 unspecified (S063 and
S007). The dry sample is tiny. I would drop this as a diagnostic.

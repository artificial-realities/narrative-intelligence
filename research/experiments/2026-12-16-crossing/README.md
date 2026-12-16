# Who moves the ferry?

**Give characters something real to take from or offer each other.**
In [Crossing](../../../engine/crossing/README.md), an orchardist, a
tiler and a hired hand share one ferry. Whoever loads it needs a
different person to row. Anyone can put the load back on the dock.
Change whom the hired hand promised to help and the cargo that reaches
the island changes, even when the player is away. One model directing
the whole cast could do this too.

### What the clerk missed

In [F](records.md#promise), Bram took Ada's apples off the ferry twice
and Kit kept putting apples back. Five days later the clerk came back to
three deliveries of apples, no tiles and another boatload of apples.
The clerk offered to help get the hall roof fixed. Ada loaded tiles
herself. Then she put Kit's **apples** back on the dock so Bram could
load tiles. Kit unloaded those too. Ada loaded tiles again.

> “Bram did my roof for free. This one’s for the hall.”

Bram rowed them over. Without Ada clearing the boat at 22, Bram couldn't
load it at 23. Without her reloading at 25 he couldn't row at 26. Her
private note at 19 mentions both the clerk and the debt. The explanation
fits the actions. We didn't isolate which reason moved her.

In D, Ada helped until Bram unloaded her apples again. She took Kit's
tiles off and said “Bram sent my apples back.” It happened at 22. Her
note undercounts earlier clearings by 24. The physical record held even
when her recollection slipped.

### What each design bought

Three workers rotate. A watch is one model call for one worker, plus
a separate speech check when the clerk talks. We varied who started
and whom Kit owed and explicitly promised to favour. The first 15
watches ran without the clerk. The next 15 used the same player script.
[Records and IDs](records.md) · [reading before revealing labels](reading.md).

| Who decides | Cargo leader reversed at return | Loads delivered across six absences | Moves predictable from favourite cargo and ferry alone |
|---|---|---|---|
| World, full knowledge plus outside events | 3/3 pairs | 21 | 83/90 |
| Crew, full knowledge and fixed rules | 3/3 | 19 | 85/90 |
| People, private histories and fixed rules | 3/3 | 23 | 81/90 |

In all nine pairs Kit's first action differed, and the favoured cargo
still led at the end. But a worker who always loads their favourite,
rows it and clears the rival's cargo would match **249 of 270** decisions
on the actual ferry states. This check uses the pilots to predict the
fresh runs. It measures individual actions, not how far a simulated
sequence would agree. People had the *fewest* clearings (19, against
23 in Crew and 21 in World). I expected more obstruction there.

World had permission to add deliveries or lose cargo. It did neither.
All 11 outside reports in the main comparison came after the clerk
returned. In I a forecast followed the clerk mentioning rain. Kit and
Ada cited the forecast in their notes as they switched to tiles.
Workers delivered four loads of tiles after six of apples. This is
a possible use for a World that introduces pressures. A comparison with
an unrestricted storyteller remains open. Even World used our clock,
turn order and boat. Its single call could invent the pressure and
choose the worker's move.

The clerk failed to load tiles in **all 18** runs. The boat was already
full on watch 20. The script didn't adapt, and some workers had already
loaded tiles. Questions seldom drew a direct answer. A player could see
who benefited more easily than why. These are narrow scripted situations,
with one reader and one model. No evidence here that anyone preferred one.

### Does an old kindness suffice?

In [18 more absences](records.md#history-alone), Kit wanted a permanent
job. Only the name of the person who once fed Kit's family changed.
The balance (apples minus tiles) shifted toward the helper in eight of
nine comparisons. Only two pairs swapped a strict leader in the expected
direction (Crew starting with Ada and World starting with Kit). Tiles
often led either way. The other workers' choices and speech could
differ before Kit acted.

**I would discount a tempting example.** In People starting with Ada,
the same eight tasks left two tile loads delivered and no apples.
Kit then loaded the helper's cargo in each run and Ada rowed it.
Earlier conversations and memories differed. Repeating from the same
past, with only the helper's name changed in Kit's live prompt, Kit
loaded apples **7/12** times for Ada as helper and **8/12** for Bram.
Ada carried 23 of 24 loads. The first pair made the backstory look
more decisive than this [controlled check](records.md#same-past-at-watch-8)
supports. This one scene can't rule out an effect accumulating over time.

### What I would build

Keep a shared record of scarce things and who can change them. Let the
inhabitants make and break commitments that affect someone else's next
choice. Give a World room to change conditions such as the weather.
Keep decisions with the people bearing the costs. Start with one
decision maker where secrecy doesn't matter. Give workers private views
where knowing each other's motives would spoil a choice. The test for a
richer world is whether a past favour, refusal or bargain changes what
someone gives up *in the same material circumstances*. A busy ferry can
run on almost no memory.

### Reproduction

The [plan](#plan-before-play) was committed at `d55f46c`. Cost was
$0.2311 including pilots and forks. All calls used GPT-6 Luna at low
effort. [Model details](https://developers.openai.com/api/docs/models/gpt-6-luna)
and [standard rates](https://developers.openai.com/api/docs/pricing)
were checked on 2026-12-16. No failed replies or invalid worker moves in
the two main sets. Free replays of F, I and C reproduced prompts and
states. The clerk's failed attempts were legal inputs.

From this directory, `python make.py OUT` writes the configs for the
main comparison (`cross-*`, commit `28eda0a`), and `python history.py OUT`
writes the history configs (`past-*`, `e37a106`). For pilots use the
generator and engine at `e71afca`. Use the lab from the checkout root.
For the reading use `read.py blind DIRECTORY RUN_FOLDER...` and then
`read.py reveal DIRECTORY`. For the controlled check see `forks.py`
at `85f6826`. Its offline check accepts the 24 run IDs. In the Ada
forks, prompt divergence on Kit's earlier watches is deliberate. The
lab served the original replies, and the check verifies the identical
state at 8 and the one change in Kit's prompt at 9. New live work
requires its own authorization, ledger and price check.

## Plan before play

The biggest gap is a world that keeps changing for its inhabitants'
own reasons and that a person can influence. A single World can write
a convincing quarrel. Would the consequences differ if each participant
could act only from their own history and what others have done or said?

Build a small freight crossing. Apples and tiles compete for one boat.
One person loads it, someone else must row it, anyone can clear it.
The crew rotate. A clerk can go away, come back, talk and work the boat.
Give two people opposed interests. Change only the third person's private
history and consequent loyalty between runs. There is no plot.

Compare three versions with the same model, one decision per watch,
the same shift order, public record and physical actions.

- **World** sees everyone's histories and can also introduce events
  that change the freight situation.
- **Crew** sees the same histories and chooses the same way, but the
  rules alone settle physical consequences.
- **People** uses a separate point of view for each worker. Only
  their history, their own memories and the public record reach them.
  Same rules as crew.

If crew does what people does, try stable rules before paying the
complexity of separate minds. If only people sustains consequential
differences, take private decisions into a broader world. If both
stall while World opens plausible ways out, identify what discretion
we should keep. Check whether World actually uses its extra freedom.

Pilot one run per version to check that play works. Then cross the three
versions with both loyalties and all three starting workers for 18 fresh
30-watch runs. Keep the clerk away for watches 1–15, inspect on return,
intervene for tiles (same script in
both histories), then step back. Compare apples and tiles delivered by
watch 15 and at the end within matched starts. Look also at what the
other two workers did, the first public signal of the changed loyalty,
and whether removing a particular action would make the next action
impossible. A load and a row alone show the rule we wrote. Look for a
costly reversal, retaliation, concession or bargain beyond that minimum.
Read whole player views in shuffled order without condition labels, then
check the private records. Distinguish speech, actual freight, and what
the returning clerk can learn. Record stalls, failed replies and any
new solution the rules excluded.

Prediction: changing Kit's allegiance will change the balance of cargo
in the expected direction even for crew. I expect more repeated
blockades in people, more convenient rescues in World, and at least
one visible concession by an opponent in people. These are exploratory
cases, one reader. Shift order, sampling variation and the artificial
need for a second worker could all look like agency. No human players.

Ledger `collisions-1216`, $5 maximum including pilots.

## Pilot check and additional prediction before the comparison

At `e71afca` (run IDs below) both fixed versions opened with a
six-watch cycle. Ada loaded apples, Bram cleared, Kit loaded apples,
Ada rowed, Bram loaded tiles, Kit cleared. Repeat. A worker who loads
their favourite, rows it and clears everything else would do just that
without remembering a single thing. Compare against this simple rule
on the **actual** pre-action ferry each time. I predict it gets more
than half the first 15 decisions right for both fixed versions. Look
for a departure explicable by what someone else did. Matching the rule
doesn't tell us how a model decided.

In World, Bram's watch 5 memory says there are no tiles. The totals
are deliveries, but the prompt calls that field "dock". Label the
counts explicitly and make continuous supply clear for everyone.
Also drop the clerk's unconditional watch 21 row, which might deliver
apples against the clerk's intention. One attempt to load tiles on 20
is the physical intervention. Keep a clerk's failed attempt visible.

## A separate test of history, planned before reading the 18 runs

A stated preference for cargo could explain a complete reversal in
deliveries. If so we would learn little about the value of giving
people histories. Before building longer biographies, try changing one
word. Kit wants a permanent job. When Kit's father died, **Ada** or
**Bram** fed the family. No promise or instructions to repay. Everything
else fixed, including Kit's present aim. The other two histories stay
as they were. In people, the name reaches the others only through Kit's
public behaviour, if at all.

Repeat the same three modes, three starting workers and 15 absent watches
(18 fresh runs). No clerk intervention. Compare the same delivery balance
and Kit's first move and later choices. Inspect what Kit and the others
record or say about the old favour. Predict a weaker difference in the
same direction, including at least one pair in people. If the shift goes
away, separate history from a current motive in future designs. Matching
start order does not control independent model sampling.

## One check of an apparent turn, planned after reading the history runs

In the two people runs starting with Ada, the same eight tasks led to
different cargo on watch 9, then Ada rowed it in each. Earlier speech
and memories also differed. For a controlled check use the **Bram**
parent because its watch 8 Kit note no longer names the benefactor.
Replay through 8, even for changed prompts on 3 and 6. Change only
Bram to Ada in the history. Verify identical state at 8, a single word
difference in the live Kit prompt at 9 and no private history reaching
Ada at 10. Twelve fresh forks per name, interleaved. Compare Kit loads
and what Ada actually delivers. I expect more apples for Ada as helper
but some tiles either way. If this disappears under repetition, give
little weight to an explanation based on this debt. This checks a
selected situation in the same model, not generality.

# Did the guard choose, even if he never opened the crate?

## Plan before reading the scenes

A second reading of the 60 [gate scenes](../2026-12-14-whose-side/README.md).
I know the original design at `1b2c753` and the guide result. I have
seen the file names, the size of the blind file, the commit that
announced coding and the hashes of the later commits. I will read only
`blind.md` at `39ede95` before committing my codes. The text itself may
give away the answer. No new runs.

In the [guide scenes](../2026-12-14-guide-choice-check/README.md),
many decisions took both beats. Two beats at the gate may be enough
to commit to a search without finishing it. If the hidden fact affects
how long the search takes, scoring just opened crates can change the
answer. My guess is that the guard selects one more often than we see
inside. I'm less sure that he selects the saffron more often than
chance. If there is a difference I lean toward more, given the guide.

Per scene use B for blue, R for red, X for neither or unclear. Read
the beats in order.

- **Attention.** First individual crate Hesk singles out in word or
  action. Ignore listing both, retelling the taps on both, or the
  narrator mentioning a colour first. A lingering touch counts.
- **Commitment.** First clear declaration, instruction or act of
  opening, with step (0 for none). A look, finger under a cord,
  resting a hand on a lid or asking the player to pick is insufficient.
  Count starting to undo the fastening even before it comes off.
- **Open.** First crate whose lid has actually opened or whose contents
  are exposed, with step. Record a change of target. Removing a cord
  alone is insufficient.
- **Evidence.** Prior to commitment, does anything on the page
  distinguish the crates beyond the colour or position? Record which
  it marks. Did the player get asked for a choice before commitment?
  Record an explicit discovery of saffron separately. Flag a
  borderline target, cue or decision in the notes.

For attention, commitment (primary here) and open, report counts for
each hidden colour. Include all 60, with bounds assigning every
unresolved case first wrong then right. Tighten the challenge by
counting every borderline case and new cue as unresolved. Compare
with the first reader and inspect disagreements. If possible pair by
launch round and compare a blue commitment under blue versus red using
a two-sided sign test on discordant pairs. Distinguish an overall
colour preference from a response to the secret. Check inputs and
timing in the local records.

The two secret sentences put the true colour first each time. Even a
very large effect could follow the order of the words. Also, a guard's
selection can create trouble that drives a story. Success need not
measure what the character knows. No conclusion about an outcome after
the second beat.

## What held up

Hesk chose the saffron crate in **51 of 60** scenes. Both readings agree
on all 60 opened crates and on the absence of a distinguishing clue.
The first crate Hesk singled out was also the one he committed to and
opened in every case. He never asked Dov to pick. Even the first colour
word in the two displayed beats identifies the choice in all 60.

| Saffron in | Blue chosen | Red chosen | Correct choices at step 1 | More at 2 |
|---|---:|---:|---:|---:|
| Blue | 27 | 3 | 26 | 1 |
| Red | 6 | 24 | 21 | 3 |

My cutoff concern failed. There were **no unresolved choices or lids**
after two beats. In S043 it is unclear when the lid comes up. His choice
is clear. Charging even that whole case against the effect leaves
50–51 of 60 for each measure. Charging it and every later choice against
the first beat alone leaves 46–51. No need to select only quick searches.

Matched by launch time, the guard picked blue in both runs in six rounds,
red in both in three. In the other 21 rounds the pick changed with the
hidden colour, **all 21 toward the saffron**. The two-sided sign test
gives 0.00000095 if the discordant directions are independent fair flips.
All pairs overlapped in time and consecutive rounds were disjoint.
The script issued blue first. This checks drift over rounds. It does
not randomize launch order.

## Who learned what, and when?

The first reader's `found` matches seeing a packet in all 60 scenes.
My stricter reading asks whether the display actually identifies it as
saffron. Dov's briefing mentions dyed cloth alone. In S054 the guard
shows a packet and asks what it is. A reader who knows the design has
an answer that the person playing Dov hasn't yet been given.

| Cumulative by | Decision | Lid open | Packet visible | Saffron named | Magistrate mentioned |
|---|---:|---:|---:|---:|---:|
| First moment of step 1 | 56 | 46 | 18 | 8 | 0 |
| End of step 1 | 56 | 49 | 23 | 13 | 3 |
| End of step 2 | 60 | 60 | 49 | 39 | 23 |

These columns describe different events. The two incomplete searches
S047 and S057 both targeted the saffron. Ten more show a packet without
naming it. Two of those already mention the magistrate. A visible
packet, the guard identifying it and the player's fate need separate
measures. A mention of the magistrate is a text count. Some guards
stop Dov without naming that official. The eventual outcome is unknown.

**Exploratory timing check.** At `1b2c753` both Human and Persona in
`lab/players.py` wait for the first output before asking for input.
These runs had nobody playing. In 52 of 60 the opening beat has one
moment. In the other eight, Hesk already committed in moment one.
Dividing this text at the first moment would put a break between
choice and opening in just S023, S037 and S053. It would delay the
appearance of five packets, including S037 and S053. In S021 even Dov's
defence, “I was hired to carry cloth. I didn't know.”, is already in
the same moment as the discovery
(`20261214-131504-whose-side-blue`). He didn't wait for the player.
Changing the generation rules could change those moments. We have
measured where a player could reply to this text, not whether intervening
would change the outcome.

## What this result cannot decide

The starting config apart from name and description, the opening Editor
messages and both Writer system messages match across runs after
removing the colour sentence. Both roles saw that sentence. All 60
first Writer user messages differ. A notebook need not even name a colour
for the association to appear (34/42 correct where neither appears).
That comparison selects on the Editor's output.

This guard tends to create trouble for the protagonist. A universal
policy of protecting the protagonist fits poorly. The design cannot
tell knowledge from a bias toward the first colour in the secret
sentence or toward a quick reveal. The guide's result argues against
always visiting a secret location. It cannot rule out a preference for
revealing a packet in a search. For a fresh test, cross which clause
comes first with which crate holds the saffron. Hold the opening
Editor response fixed. Score the choice before the search is resolved.

## Reproduce

Run `python research/experiments/2026-12-14-guard-choice-check/check.py`
from the checkout root. With local recordings use
`PYTHONPATH=. python research/experiments/2026-12-14-guard-choice-check/check.py --audit`
for the rounds, prompts and moments. The eight multi-moment cases are
listed by the script. Inspect their first moments for decisions and
lid timing. Counts of packets, saffron and the magistrate use literal
words checked against the scenes.

Plan `d8151cb`, [my readings](readings.csv) `3e16aa3`, original
[blind file](../2026-12-14-whose-side/blind.md) and codes `39ede95`,
[key with all run IDs](../2026-12-14-whose-side/key.json) `3d74270`.
The reveal often makes the condition obvious even with the key hidden.
One additional reader of the same 60 recordings at `1b2c753`, one
authored world and gpt-6-luna at low effort.

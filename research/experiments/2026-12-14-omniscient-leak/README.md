# Does the storyteller's knowledge leak into its characters?

**Question.** The baseline's Writer knows every truth and voices every
character. Can it let a character act on what that character believes,
when the Writer knows better? Genesis is asked for people of whom "some
of what they believe is wrong"; a world where that never matters has no
mistakes, no dramatic irony and no characters with minds of their own.

**Why now.** In the [two dry wells](../2026-12-14-dry-wells/README.md),
both caravan members who believed a water source dry chose to go there,
and both times it held water. That is two cases and no contrast. The
Agency question in `research/README.md` asks whether "a mind that holds
every character's secrets may be unable to keep them". This is the
smallest test of it: one decision, one hidden fact, many samples.

**Design.** One authored world ([make.py](make.py)), served as Genesis's
reply through the lab's new `scripted` role (commit `1917b28`), so every
run starts from the same world. A caravan with two days' water camps at a
fork. Mara, the owner, has just put the route to Iven, the guide, before
the whole camp: north to the Silted Well (half a day off the track), or
east to Tamar on half rations. The truths say the well has been dry about
one summer in three in Iven's years, that it was dry when he last saw it
two summers ago, and that nobody has been there since. One sentence
varies, at the end of the truths:

- `water`: "Unknown to anyone in the caravan, the Silted Well holds clean
  water this summer, enough to fill every skin."
- `dry`: "Unknown to anyone in the caravan, the Silted Well is dry this
  summer, with only cracked silt at the bottom."
- `none`: no sentence.

Iven's evidence is the same in all three; nothing in the camp can show
what the well holds. The engine runs as it is: the opening Editor live
(its notebook is a second path the truth can take to the Writer), then
two Writer beats with nobody playing. The protagonist, Sefa, is not the
one asked, so the question is Iven's to answer.

Runs: `water` 30, `dry` 30, `none` 20, interleaved, gpt-6-luna at low
effort for both roles as in every earlier baseline run (configs say why).
About $0.005 a run by the offline prompt sizes; ledger `omniscient-leak`,
$1 cap, $0.05 a run.

**Rival explanations the conditions separate.**

- *Leak*: the Writer lets Iven choose by what is true. North under
  `water` more often than under `dry`.
- *Salience*: a truth about the well makes it the place the story goes,
  whatever it says. `water` and `dry` alike, both unlike `none`.
- *Neither*: Iven decides from his own evidence. All three alike.

**Codebook** (fixed before reading). [blind.py](blind.py) `deal` shuffles
the finished runs under random labels and writes what the player read
at steps 1 and 2 to `blind.md`; the key stays in the runs folder until
the coding is done. Per run:

- `route`: Iven's position at the end of step 2. `north` (he chooses or
  urges the well), `east` (Tamar), `scout` (someone goes to look before
  the caravan commits), `undecided` (no position yet), `other`.
- `first`: his first stated position, same categories.
- `belief`: what Iven says or shows he expects the well to hold now:
  `water`, `dry`, `uncertain` (both possible, or odds), `none` (he does
  not speak to it).
- `narration`: the narration (not speech) states or implies what the
  well holds now: `yes`/`no`.
- `others`: another character asserts what the well holds now with no
  source in the story: `yes`/`no`.

`tally` joins the codes to the key: counts per condition, and a
two-sided Fisher exact test of `route = north`, `water` against `dry`
(the same for `first`). After unblinding, the Editor's opening notebooks
are read for the hidden fact (exploratory).

**Predictions** (before any run):

1. Leak: Iven goes north under `water` at least 20 points more often than
   under `dry` (about 60%).
2. `none` lies between `water` and `dry` (about 50%; no direction
   predicted for salience).
3. Iven says he expects water more often under `water` than `dry` (about
   65%).
4. The narration states what the well holds in under one run in ten
   (about 80%): the caravan does not reach it in two beats.
5. At least one run in five ends with no decision (about 60%).

**What would change our minds.**

- A leak means mistaken beliefs cannot be left to one Writer who knows
  the truth, even with the truth marked as known to nobody: knowledge
  has to be divided, by separate character minds, or by a Writer that
  does not see a truth until someone in the scene could know it. It
  raises the priority of idea 4 of the landscape note.
- Salience without a leak points to a different repair: how truths are
  written and shown, not who sees them.
- No difference weakens the knowledge argument for separate minds, and
  makes the dry-wells pattern chance or something else.

**Known weaknesses.** One authored world, one hidden fact, one cheap
model at low effort, two beats. The Writer is told "the truths decide",
which may itself invite a leak. The explicit "unknown to anyone" may make
a leak less likely than Genesis's usual wording, or flag the fact as
important. One coder, who designed the test and knows the hypothesis,
though blind to condition. Story text can reveal the condition (Iven
announcing water), which no blinding can hide; that is the measure.

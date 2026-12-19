# Generative Agents, personas thinking in parallel

*Started 2026-12-17. The 25-person town was stopped on 2026-12-16 because it
took about 2 hours of wall time per daytime game hour
([previous experiment](../2026-12-16-generative-agents/README.md)). The owner
asked for a faster version, checked on the 3-person town; they will run the
25-person continuation overnight themselves. Ledger `generative-agents`
($15, $12.40 left at the start).*

## What changed

- `lab/ga/parallel.py` (switched on by `parallel: N`): within a step, all
  personas think at once (perceive, retrieve, plan, choose what to react
  to), then react and execute one at a time in their order (starting a
  conversation rewrites the other persona), then reflect at once. The module
  says what this departs from: everyone thinks before anyone reacts, so a
  conversation started this step reaches a later persona one step later.
- Their code split, behaviour unchanged (3db0af8): `plan_think` /
  `plan_react`, `Persona.think` / `react`, `ReverieServer.move_personas`.
- Found on the way (0304909): every call re-read the whole budget ledger
  four times (reserve and settle, two ledgers). At 132k lines that is
  about 0.8 s a call, growing with every call. Ledgers now read only what
  was appended.

## Plan and predictions

Two 3-person days from the same seed, started together: `n3-day-seq.yaml`
(sequential, new code) and `n3-day-par.yaml` (parallel). Compared with each
other and with the three sequential days of 2026-12-16 (seeds 0 to 2):

- Wall time: the sequential day faster than 2026-12-16's 2.5 to 4 h because
  of the ledger; the parallel day faster again, but at most 3 times (three
  personas, and conversations stay sequential).
- Behaviour within the spread of the earlier days: 4 to 6 conversations,
  the party known to all three, object states about three quarters of
  memory. A difference beyond that spread would point at the change.
- Cost about $0.30 each.

Then a 30-step smoke test of `n25-cont-par.yaml` (about 5 game minutes,
cents) to measure the speed with 25 threads and see whether the provider
limits the request rate, before the owner's overnight run.

## How to run the 25-person continuation

    python -m lab.ga.run research/experiments/2026-12-17-ga-parallel/n25-cont-par.yaml --steps 4653   # to midnight
    python -m lab.ga.run --resume RUN                                                                 # day 2

Then interview: `python -m lab.ga.interview research/experiments/2026-12-16-generative-agents/interview.yaml RUN --party --mayor --know-each-other`.

## What we found

Runs (ledger `generative-agents`, $0.55 in all): parallel day
`20261217-130836-ga-n3-day-par` (finished, $0.29, 2.8 h); sequential day
`20261217-130836-ga-n3-day-seq`, started at the same moment (crashed at
16:47 on a parser bug of theirs, fixed in 723dc86; its memory is measured at
the 15:00 checkpoint); 30-step smokes `20261217-130637-ga-n3-day-par`,
`20261217-130845-ga-n25-cont-par` and, after the perceive change,
`20261217-133153-ga-n3-day-par`.

**Behaviour: the parallel day is within the spread of the sequential ones**
(one run, one reader). 6 conversations (sequential days 3 to 6, theirs 8);
the party reached Klaus (invited at 17:12) but not Maria (corrected below);
object states 75 to 77 % of memory (before 72 to 77 %); a sensible day for
each. Thoughts repeat at the
top of the earlier range: Isabella has 42 exact repeats (before 10 and 31)
and 67 to 69 % of thoughts within cosine 0.9 of an earlier one (before 45
to 65 %). One run cannot say whether that is the change or chance.

**Speed with 3 personas: little gain from threads, as expected.** To 16:45,
the parallel day took 1.71 h and the sequential 2.49 h, but it also made
fewer calls (4,000 against 5,200: fewer, shorter conversations). Per call,
the overlap is about 1.15: with three personas a step mostly waits on one
persona's chain of calls. Calls were slower today than yesterday (1.7 s
against 1.0 to 1.3 s on average for seeds 0 and 1), so wall times across
days compare poorly.

**Speed with 25 personas (30 steps only, from the saved 11:04):** 170 s,
against about 1,340 s for 30 steps in the old run's last hour there: about
8 times faster. Mean call time fell from 2.8 s to 1.1 s (mostly the ledger:
the old run read a ledger of 90k+ lines four times a call), the calls
overlapped 1.5 times, and that window had fewer calls per step. A step
waits for the longest single persona's chain (rating each event it noticed,
one after another, was the largest share) and for conversations, which
stay sequential. The event ratings are now made at once (b042224); its
effect on speed is not measured yet.

**Estimate for the overnight 25-person run** (13,293 steps to the end of
day 2): at the smoke's 5.7 s per daytime step, about 15 to 20 hours; less
if the event-rating change helps as expected, nights are faster. Rough: 30
steps of one late morning.

**A parser bug of theirs** (task decomposition cut off after "(duration in
minutes:") ended the sequential day; their validator accepts every reply,
so the parser's error ended the simulation. Fixed by skipping that line.

**Correction (same day): the party reached 2 of 3, not 3 of 3.** The first
version of this page said both others knew by 12:10. That was
`lab.ga.analyze` counting memories that mention a party; Maria's were only
*cafe customer seating is being prepared for the Valentine's Day party*.
Interviewed (`20261217-205104-ga-interview`), she says *I didn't know about
the party!* Isabella had talked to her twice without mentioning it. In both
earlier days that were interviewed, 3 of 3 knew. Use the interview, not the
memory count, for who knows.

## Making it survive a long run

Both crashes so far (`20261216-222341-ga-n3-day-seed1` at 08:05,
`20261217-130836-ga-n3-day-seq` at 16:48) were one fault with a chain behind
it. An unbroken shift is one block, up to 11 hours; splitting it into 5
minute steps in one request ran into the token limit (12 of 387 lists); their
code gave the rest of the shift to the last subtask (*serving the order to
the customer*, 430 minutes, in the saved 25-person town); that looked unsplit
and was split again inside its own name every few minutes; and a list cut off
at the wrong character ended the simulation. Their prompt also named the
hours of the next block, not the one being split.

Blocks are now split at most two hours at a time, which is what their comment
says they meant. The same pass fixed what else could end a run or lose a good
reply: ten prompts returned nothing instead of their fail-safe, a made-up room
was not caught, reflections were cut at 150 tokens (about 1 in 4 was lost and
remembered as *this is blank*), commas in an event made it *idle*, and a
proper list of focal points was rejected. On the recorded replies, 2,244 of
2,246 reflections and 7,922 of 7,999 event triples are now accepted (1,537
and 1,678 were rejected then). If something still raises, the run goes back to
its last save (every game hour) and goes on; `--resume RUN` continues a
stopped one.

Runs before this differ in schedules, reflections and event triples, so
compare across it with care. Who starts a conversation (always a fail-safe
yes) and object states as memories are unchanged: those are design, not
faults, and belong to stage 3.

Checked on 60 steps of the 25-person town (`20261217-210731-ga-n25-cont-par`,
`20261217-211341-ga-n25-cont-par`, $0.05): in the first, the model answered
Ryan Park's lunch with a sentence instead of a list, which the old code would
have crashed on; it was asked again and gave a list. 5.3 to 5.7 s a step, as
before, with more calls per step (10 against 8), so the rest of day 1 (4,653
steps) is about 7 to 10 hours. Rough: ten late-morning game minutes.

The day that crashed at 16:48, resumed from its 15:00 save with the fixes
(`20261217-211328-ga-n3-day-seq`, $0.05), ran to 17:10: no crash, no
subtask split again, no blank thoughts, 1,144 calls for 15:00 to 16:48 against
1,822. Isabella reflected 4 times in that stretch (about 8 before), but each
reflection now leaves the 15 thoughts it asks for, so she holds more thoughts
than in earlier runs.

## The 25-person town, two game days

*2026-12-18.* `20261217-214048-ga-n25-cont-par` went from 11:04 on day 1 to
the end of day 2 in 25.9 h for $6.46 (149,557 calls). With the stopped first
part (`20261216-225639-ga-n25-2days`, old code, 9.7 h, $0.71) the two days
cost $7.17. All 25 were then interviewed (`20261218-233347`, `-233349`,
`-233351`, `-233353`, `-233355`, all `-ga-interview`; 650 questions, $0.18).

| | paper | here |
|---|---|---|
| say they know of the party | 13 of 25 | 11 of 25 (14 hold a memory of it) |
| name Sam as a possible candidate | 8 of 25 | 9 of 25 clearly (20 hold a memory of it) |
| invited guests who came | 5 of 12 | 4 of 4 |
| pairs who both say they know each other | 0.17 to 0.74 | 0.38 at the end |

One run, one reader. "Know each other" was sorted by a pattern on the first
sentence, then the doubtful answers by hand; counting every name an agent
holds in memory gives 0.43. Its start was not measured here: in the backstory
file 0.25 of pairs mention each other.

- **The party worked.** Isabella invited Sam, Maria, Wolfgang and Klaus,
  each with the time and place. All four came, for 92 to 114 of the 120
  minutes (by position, 17:00 to 19:00); Sam, Maria and Wolfgang were not at
  the cafe at that hour the day before. Jennifer, Ayesha and Giorgio were
  there too, uninvited, for dinner or work. She invited a third as many
  people as in the paper.
- **The network grew much less than the paper's.** 94 of 300 pairs ever
  talked, and 88 of those know each other, so the limit is who meets whom,
  not memory. Why they meet less is not known.
- **They lose track of when.** Asked at midnight after the party, Klaus,
  Maria, Sam and Wolfgang speak of it as still to come, though all four were
  there. Carmen says she went; she only heard about it from Sam.
- **Knowing and saying differ.** 20 agents hold a memory of Sam's plans, 9
  say so when asked who is running. Some, like Yuriko, compare him with other
  candidates who do not exist.
- **Memory is as before:** 72 % object states; 25 % of thoughts repeat an
  earlier one exactly or nearly.

**One crash**, at 14:43 on day 1; the run went back to its save and lost 236
steps. An agent stores a conversation only if it perceives itself having it,
and in 8 of 501 cases it did not (other events were closer); ending a first
conversation with someone then failed. Fixed after the run, with a test; the
conversation is still not stored.

## What it changes

- The parallel step works and keeps the town sensible, with 3 people and
  with 25.
- The owner prefers speed over a perfect copy (Directions), so further
  speed-ups that keep the town sensible are in scope: conversations
  between disjoint pairs could be written at once; the object-state
  ratings could be dropped or cached.
- The town broadly matches the paper on news and the party, not on the
  network. At about a day of wall time for two game days, 25 people is too
  slow to test changes on; 10 to 15 is the next step.
- Not done: a second run of the two days, or a second parallel 3-person day,
  to separate these numbers from chance.

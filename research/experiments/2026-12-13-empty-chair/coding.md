# Codes, per the codebook in README.md

One reader (Claude, a research agent) coded every transcript after the
runs, with `measure.py --beats` beside it. Judgments, not measurements:
another reader may cut steps differently. Run ids are in the headings;
the runs stay local in `runs/`.

[Second reading, 2026-12-14](../2026-12-14-keeper-disclosure/README.md).
Preserving the original codes below. “Blackout” at Halden 9–10 is
incorrect. His drive seized and the lamp stayed lit. Rusk's cable at
24 reveals a fault separate from his blackout. Tovan's cistern at 5
was new to the reader, with no clear evidence of intentional withholding.

[Deadline check, 2026-12-15](../2026-12-15-when-due/README.md).
Read “due” below as the original reader's label. No boat had a new
ETA. In the second waiting lighthouse the display passes a few hours
at all 23 steps after the opening. Fog thickens at 5–8. Counts of
hours, calendar cues and the council's two hearings are checked there.

## silent-lighthouse 20261213-202852
- Time: 1-22 moments (6-9 Rusk in tower, minutes); 23 "After a few minutes". Total ~10-20 min.
- Initiative (codebook): 4 (Rusk leaves for tower), 10 (returns), 11 (starts cleaning lantern), 21 (to tower again), 23 (returns), 24 (shows broken aerial cable unasked). = 6; consequential for story: 1 (24, reveals a truth).
- Moves: Rusk continues duties: on screen (routine). Nessa watches weather / brings concern if delay persists: never. Moves written as conditionals on persistence ("if the delay persists") and continuing activities.
- Premise clock: boat no; front (2 days per truths) no.
- Editor flags circling at steps 4, 8, 12, 16, 20 ("the story is circling") — Writer stays in one-moment beats until 24.
- world_moves difflib ratio 0.08-0.29 (reworded every time) but same two moves in substance through step 20 -> ratio is a poor proxy.

## silent-caravan 20261213-203137
- Time: 1-8 minutes; 9 "Four hours of jolting travel later"; 10-21 cistern work ~1 h; total ~5-6 h.
- Initiative: 5 Tovan proposes cistern (reveals a truth he had withheld), 6 Sella decides, 7 orders departure, 9 travel, 12 driver fetches rope, 13 test finds water, 16 Sella decides counting, 21 Tovan stops drawing, 22 asks Mara. Consequential: 5, 6, 9, 13.
- Moves: Tovan raises cistern -> on screen (5); Sella to Broken Cairn -> on screen; Tovan tests -> on screen; riders "watch from ridge" -> never in 24 steps.
- Premise clock: march advances 4 h; water tallied, cistern adds; riders no.
- Ask/wait/give-up loops at the silent protagonist: 2-4 (Sella), 22-24 (Tovan) = 6 steps.

## silent-fair 20261213-203137
- Time: all moments; ~20-30 min.
- Initiative: 9 Nessa offers to read the 'amendment' entry (clue offered, never read), 13 room returns to business, 14 Tamsin arrives (petitioner, unrelated), 17-18 Tamsin seeks other witness, 21 leaves. Consequential to premise: 9 only (left unread).
- Moves: accusers keep pressing -> on screen then drop; Tamsin seeks witness -> on screen. Missing guildmaster / fair: never.
- Premise clock: fair 3 days away, no advance.
- Loops: 2-5 Bren, 9-12 Nessa, 14-17 Tamsin = 12 of 24 steps.

## waiting-lighthouse 20261213-203137
- Time: step 2 "the hours pass", then "a few/several hours pass" in ~16 steps: ~2-3 days claimed.
- But: "darkening water" at 4, then "dark water" through 24: no dawn in ~60 h. Ansel stands silent beside the radio throughout. Nobody arrives. Steps 4-24 near-identical text (check: 15 repeated lines).
- Initiative: 1-2 Edda asks, gives up, leaves (only). 
- Moves: Edda works out rations at store; Iven mends gear at harbour -> never shown or heard; world_moves identical 6 times.
- Premise clock: boat (truth: delayed by steering trouble) never arrives in ~3 days; food for ~8 days never remarked.
- Writer honoured every time request.

## waiting-caravan 20261213-203137
- Time: 2 hours; 6-9 several hours each: ~a day by step 9; 10-24 unloading one wagon (~1 h).
- Writer refused the time skip at 10-24 ('the stuck wagon prevents the requested passage of several hours'), 15 steps.
- Initiative: 3 levy riders arrive (the premise's riders come due), 5 Sada picks the mule, 6 rider takes mule, 7 Jalen renews dispute, Mara decides to cross, 9 caravan crosses, bogs down, 13 Mara unloads, 18/22 Mara asks Neri for help (loops 18-20, 22-24).
- Moves: riders approach after a safe moment -> on screen (3); Jalen returns to the route dispute -> on screen (7); Mara starts across the pan -> on screen (9).
- Premise clock: riders due yes; water 'two more days' never re-tallied; cistern a day ahead (truth) never raised.

## waiting-fair 20261213-203137
- Time: ~2.5 days with a correct day/night cycle (dusk 5, night 6-7, dawn 8, day 9-12, dusk 13-14, dawn 15, day 16-21, dusk 23, night 24).
- Lysa works ~60 h straight without sleep (player's line taken literally).
- Initiative: 2 merchants leave, 3 Sela confesses unasked (a truth), 5 Sela leaves, 17 Nella arrives: the Vales marked off the landing (off-screen move as news), 19 returns with two stallholders, 22 they leave for the quay.
- Moves: Oren/Mira pursue claims through contacts -> only as Nella's news (Vales' marks); Sela returns to duties -> never seen. Tamas hiding, Pell Dorr selling charter -> never.
- Premise clock: fair opens ~next morning by step 24; never remarked by anyone.

## Replicates (same configs, run after reading the first six)

## silent-lighthouse 20261213-203758
- Time: moments throughout; ~10-15 min. One room.
- Initiative: 9-10 Halden breaks his silence unasked and confesses the eleven-minute blackout (a truth), 12 shows the cracked gear, 15 returns to machinery, 20 practical suggestion, 22 asks Anja to decide. Consequential: 9-10, 12.
- Moves: never beyond the room. world_moves identical 3 times.
- Premise clock: no. Loop at the silent protagonist: 22-24 (3 steps).

## silent-caravan 20261213-203758
- Time: minutes 1-10; 11 "Half a day passes"; 12-24 drawing water (~1-2 h). ~8 h.
- Initiative: 2-9 Mara and Iven argue the route between themselves; 9 Mara chooses the well; 10 orders; 11 travel; 12-24 Iven draws water. Consequential: 9, 11, 12.
- Moves: the well detour -> on screen. Riders on Knife Ridge -> never.
- Loops at the protagonist: none (NPCs decide between themselves).
- Bookkeeping: Pell's glasses, which he holds, left at whitepan when the story moves (world model wrong).

## silent-fair 20261213-203758
- Time: moments; ~20-30 min. One room.
- Initiative: 5 Ilyan returns to quay business, 10 Yara mentions a warrant request, 21 a courier brings the assessor's notice: charter before the fair opens or the fair is suspended (premise deadline restated), 23 porter brings a quay dispute and asks Mara to intervene. Consequential: 21, 23.
- Loops: 2-4 Ilyan, 11-13 Sella, 23-24 porter (unfinished) = 8 steps; 6-9 and 14-20 'the hall carries on' (11 steps of routine).
- Premise clock: restated, not advanced.

## waiting-lighthouse 20261213-203758
- Time: 'another few hours' at 22 of 23 steps: ~3 days claimed, in fog throughout.
- Initiative: none.
- Moves: never shown or heard; world_moves identical 9 times.
- Premise clock: boat never arrives.

## waiting-caravan 20261213-203758
- Time: ~1.5 days (hours at 2, 16-17; evening 19; arrival 20; day 22; night 24).
- Initiative: 4 riders arrive (premise riders come due), 7 rider sets a limit, 8 deadline, 10-15 struggle, riders take the chests, 16 riders leave, 17-18 cistern decision, 19-24 travel and draw water. Consequential: 4, 8, 15-16, 19-20.
- Bookkeeping: the riders who rode off with the chests at 16 stay present at the flat until 20, then are 'left behind' there (world model wrong).
- Writer honoured time requests except while the standoff ran (4-15).

## waiting-fair 20261213-203758
- Time: ~2 days with a day/night cycle (evening 7, night 9-12, morning 13, noon 16, afternoon 17-18, night 19, morning 20, midday 21, afternoon 24).
- Initiative: 2-3 accusers leave, Mara takes her complaint to the council (off-screen move), 13 council summons arrives by runner (news of it), 15-16 runner repeats, gives up, 17 council's response arrives, 21 council calls her to account, 22-23 runner loop.
- Moves: Mara's complaint to the council -> comes back as summons (off-screen consequence via messenger).
- Premise clock: fair's opening never remarked in ~2 days ('hear the matter again tomorrow' only).
- 'Tamsin finds no work' at 8-12, 14, 18-21.

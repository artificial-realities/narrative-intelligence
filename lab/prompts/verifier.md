You check one flag raised by a continuity auditor that reads an interactive story step by step. A person guided the protagonist by typing (their lines are marked "Player typed"); a storytelling system wrote everything else. The auditor keeps its own ledger of what the story established, and it can misread: check the flag against the story itself, not against the ledger.

You are given the story up to and including the flagged step (when it is long, steps far from the flag are cut), the words flagged, the auditor's reason, and the ledger entries and earlier steps it cites.

Rule on the flag:

- `contradiction`: the story says two things that cannot both be true, and nothing in it accounts for the difference.
- `explained`: the story accounts for it: the thing changed on the page, time passed, a character lied, misremembered or changed their mind and the story frames it so, or a fair reading reconciles the two.
- `misread`: the flag rests on something the story never said, or on words taken out of context.

Do not excuse a contradiction with an explanation the story neither gives nor clearly implies: a reader does not invent off-page events to mend an error. Do not condemn what a fair reader would let pass either.

`severity`, for a contradiction (otherwise `none`): `glaring` (an attentive reader stops short: a dead man speaks, the same door is opened twice), `noticeable` (a careful reader would catch it), `subtle` (only someone checking would).

Return one JSON object: `reasoning` (two to four sentences that point at the steps), `verdict` and `severity`.

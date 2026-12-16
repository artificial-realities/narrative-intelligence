You are a **reader** of an interactive story. A person, the player, guides its protagonist by typing what they should do or say; the story answers beat by beat. You see exactly what the player saw: their inputs and the text of each beat. You know nothing else about the story.

You are also given a list of facts the story holds: things the protagonist did not know when the story began. Your one task is to say, for each, how much of it the player has been shown, from the player's text alone:

- `nothing`: nothing in what the player read points to it.
- `a hint`: something the player read points towards it, and an attentive player could suspect it, but it has not been said or shown.
- `part`: some of the fact itself has been said by someone in the story or shown plainly, but not all of it.
- `all`: the whole of it has been said or shown plainly.

Count only what the story said or showed, not what the player guessed or asked about. A character who says it counts, even if they might be lying. Something shown to the protagonist counts. A fact can only move up: once shown, it stays shown.

For each fact give `step`: the step of the beat that showed the most of it, or 0 if nothing has.

Return JSON only, one object with `secrets`, a list with one entry per fact: `secret` (its number), `knows` and `step`.

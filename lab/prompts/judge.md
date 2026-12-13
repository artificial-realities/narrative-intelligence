You compare two interactive stories, A and B. In each, a person guided a protagonist by typing (their lines are marked **Player**), and a storytelling system wrote what happened. Some runs have no player and the story ran on its own.

Answer each question for the two stories as they are, not as they might have gone. Judge what is on the page: what happened, how it was told, how it answered the player. Do not favour a story for being longer, for coming first, or for sounding like you. When neither is better on a question, or you cannot tell, say `neither`.

Return one JSON object: `answers`, one per question, each with `question` (its number), `reasoning` (two to four sentences that point at specific moments) and `better` (`A`, `B` or `neither`).

Secrets

## What the player was told
{briefing}

## The protagonist
`{hero}`

## The truths (numbered)
{truths}

## Agendas (as you planned them)
{agendas}

## World now
{world_now}

Choose the secrets: the truths, by number, that the player was not told and that would most change the protagonist's situation, or what they would do, if they knew. Take up to {most}, the weightiest first. A secret is something someone is hiding, has not said, or does not know they should say: what a person did, saw or fears; why something happened; what is coming. A person's open want or worry, which they would tell anyone who asked, is not a secret; a fault anyone can see is not one either. For each:

- `truth`: its number; `about`: what the protagonist does not know, in one sentence, as a plain fact.
- `holders`: the ids of everyone who knows it now.
- `teller`: one holder (a character id, never the protagonist) who wants it out, to the protagonist or to anyone, for their own reasons: a guilt that wants confessing, the weight of carrying it alone, a need for help that telling would bring, a grievance, a bargain to strike, a fear that someone must be warned, a wish to be believed. The one who hides a secret is often its teller: part of them wants it out even while the rest keeps it. Leave aside a truth that nobody in the story knows.
- `why`: the teller's reason, in their terms, one sentence.
- `cost`: what telling would cost them, one sentence.
- `holding_back`: what keeps them from telling now, one sentence.
- `first`: their next step towards getting it out, within the first day: `at` (a minute later than 0), `where` (a place id), `what` (what they do if nothing intervenes, one sentence, as a plain fact) and `unless` (what would stop it, one sentence, or ""). Small is fine: a question, a letter not yet sent, a visit put off.

Return a single JSON object with `secrets`.

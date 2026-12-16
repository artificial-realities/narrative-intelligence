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

Choose the secrets: the truths, by number, that would matter to the protagonist and that the player was not told. Take up to {most}, those that matter most to the protagonist. For each:

- `truth`: its number; `about`: what the protagonist does not know, in one sentence, as a plain fact.
- `holders`: the ids of everyone who knows it now.
- `teller`: one holder (a character id, never the protagonist) who wants it out, to the protagonist or to anyone, for their own reasons: a guilt that wants confessing, a grievance, a bargain to strike, a debt to settle, a fear that someone must be warned, a wish to be believed. If nobody who knows a truth has a reason to want it out, leave that truth aside.
- `why`: the teller's reason, in their terms, one sentence.
- `cost`: what telling would cost them, one sentence.
- `holding_back`: what keeps them from telling now, one sentence.
- `first`: their next step towards getting it out, within the first day: `at` (a minute later than 0), `where` (a place id), `what` (what they do if nothing intervenes, one sentence, as a plain fact) and `unless` (what would stop it, one sentence, or ""). Small is fine: a question, a letter not yet sent, a visit put off.

Return a single JSON object with `secrets`.

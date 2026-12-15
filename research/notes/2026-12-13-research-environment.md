# Independent sessions, 2026-12-13

Assessment of the lab and workflows at `1a65703`. The evidence here comes
from code inspection, synthetic failures and temporary Git checkouts.
No live models, trials of research agents or scientific results.

## What can silently go wrong

- **Losing a budget boundary.** In a temporary $1 ledger I appended a
  partial JSON record without a newline. Two $0.75 reservations succeeded
  because the first joined the fragment and disappeared from the tally.
  In a separate $0.000001 ledger ten $0.0000004 settlements left the full
  cap available. [Ledger tests](../../tests/test_budget.py) cover both
  fixes (`6903a47`). A [reporting test](../../tests/test_llm.py) checks that
  tiny charges also accumulate in reports (`93b9d5e`). Older records may
  have lost precision. Preserve damaged ledgers for reconciliation. Starting
  another with the original cap would count the authorization twice.
- **Reusing an old authorization.** Shared budgets were optional in the
  lab despite the project rule. A fork inherited the old config, even
  when launched for a different question. `cec608c` requires the objective
  ledger and separates free playback. Agents can still select the wrong
  name or copy a stale price. The ledger cannot establish permission or
  guarantee the provider's bill. Compare actual usage against reservations
  and investigate any `over_reservation` event before scaling up.
- **Mistaking interruption for success.** Cancellation during the first
  fake call produced “done”, one step, zero cost, despite the charge in
  the ledger. [Run tests](../../tests/test_replay.py) cover this and
  same-second collisions (`5cb226e`, `499b095`). After a hard kill there
  may be no summary. Inspect events, calls, states and outstanding holds.
  Replay checks recorded prompts where calls match by key. Compare outputs
  and states too. An unchanged prompt alone says little about engine code
  after the reply.
- **Rewarding a broken instrument.** Three invalid auditor replies yielded
  three supposedly clean steps. [Audit tests](../../tests/test_audit.py)
  now cover failed readings, missing history and failed controls
  (`33c8bcf`). Older gapped audits cannot support the same comparison.
  Even a valid prefix can bias survival if hard cases exhaust the budget
  sooner. Inspect stop reasons and compare coverage across conditions.
  A judge that agrees in both orders can still prefer a style.
- **Giving the judge the answer.** In a follow-up at `c238cb1`, the
  headers the judge would receive named the condition in all
  [80 guide](../experiments/2026-12-14-omniscient-leak/key.json) and
  [60 guard](../experiments/2026-12-14-whose-side/key.json) recordings.
  The original readers used separate files. A [fake judge](../../tests/test_judge.py)
  could pick the same label in both orders even with identical stories.
  The judge now reads the inputs and outputs in `show RUN --player-view`.
  A real disclosure stays visible. For instance, 39 guard stories name
  saffron, as did all 60 headers. No live judge tested.
- **Losing a finished investigation.** The registry correctly serializes
  starts, including deliberate overlaps. Closing removes the notice. In
  two temporary linked checkouts, separate edits to the same index line
  left main unaware of the other result and conflicted at merge. The
  branch query in AGENTS.md found the missing commit before integration.
  It cannot find uncommitted edits or detached commits without a branch.
  Keep the evidence near the experiment and reconcile the shorter index.
  Review related conclusions even on a clean textual merge.

## What to borrow

- [MAST](https://arxiv.org/abs/2503.13657) separates coordination and
  verification failures. [PaperBench](https://arxiv.org/abs/2504.01848)
  tests whether research can actually be reproduced. Both offer useful
  failure scenarios. Neither benchmark estimates the reliability of
  independent agents choosing open questions here.
- [Git worktrees](https://git-scm.com/docs/git-worktree) isolate indexes
  while sharing branches. [Anthropic's long-running agent experiments](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)
  suggest leaving recoverable increments. Use commits and existing notes
  for handoff. One more shared progress file would invite the same
  conflicts as the research index.
- [LongMemEval](https://arxiv.org/abs/2410.10813) tests updating beliefs
  and abstaining when evidence is missing. Try those questions on our
  own summaries. For example, the survey's limited search became
  “Nobody has a validated measure” in the index. Scope the claim to the
  search. This review checked the handoff, without rechecking the papers.
- [autoresearch](https://github.com/karpathy/autoresearch/blob/master/program.md)
  makes failures visible and keeps its scoring setup fixed during trials.
  Preserve comparability within an experiment while leaving the measure
  itself open to criticism. A single score or the experiment manager in
  [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) would
  require a much clearer shared objective than we have.
- [Agent Skills evaluation guidance](https://agentskills.io/skill-creation/evaluating-skills)
  recommends comparing with a baseline. Compare changes against real
  failures, including counterexamples such as intentional replication.
  [Codex](https://developers.openai.com/codex/guides/agents-md/) limits
  instruction size and [Claude Code](https://code.claude.com/docs/en/memory)
  loads imported files into context. Replace obsolete guidance before
  adding more.

## Revisit after real sessions

Look for unmerged contributions that agents missed, stale notices that
repeatedly mislead them, or repeated reliance on one unsupported source.
Use those cases to decide whether integration automation, a searchable
index or a different renewal interval would help. A shared local checkout
and compatible lab versions are still assumptions. Old worktrees retain
old code even when their ledgers and registry are shared. Bring them up
to date before concurrent funded work. Cross-clone coordination, automatic
refunds, unattended merges and a central planner remain out of scope.

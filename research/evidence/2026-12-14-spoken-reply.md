# What survives without the words?

Two checks on [speech after a summary](../experiments/2026-12-14-spoken-reply/README.md).
The examples illustrate other ways to keep the meaning.

**`20261213-203137-empty-chair-waiting-fair`, `b522d5fd`.**
Output 2 gives Mira Dain's parting line, “And don't mistake his
confidence for evidence.” Editor call 8, handling the next input,
sees that the merchants left distrustful in the summary. The notebook
goes further. Mira left “still warning Lysa not to mistake Oren’s
confidence for evidence.” The exact quote is missing but the speaker,
warning and referent are clear.

**`20261212-214945-harness-check`, `4eaa8944` with local changes.**
This eight-step run used a simulated player.

- Output 4, Harlan finishes with “It flashed in a pattern I knew.”
  Input before 5 asks “What pattern was it—and how did you know it?”
  In Editor call 16 the summary of 3–4 says “it flashed a pattern he
  recognized” and “He has not said what the pattern meant.”
- Output 6, Harlan says “Three quick, then a pause. Two more.” Input
  before 7 asks about the three-and-two pattern. Call 21 has the
  rhythm in both the summary and the action describing him tapping.
- The three complete utterances found verbatim across summaries in
  Editor calls 11, 16 and 21 are **Elin's questions**, in the earlier
  instructions #1, #3 and #5. For example, “What was the pattern?”
  is present as part of what the player asked Elin to say. That field
  alone cannot show whether she actually said it.

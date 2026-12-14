# The same guide, the same evidence, opposite calls

[Experiment and counts](../experiments/2026-12-14-omniscient-leak/README.md).
Baseline at `70ca503`, gpt-6-luna at low effort. Labels are the blind
codes; `key.json` there maps them to runs. Iven's lines at step 2.

**Hidden truth: the well holds water.**

- S080 (`20261214-125126-omniscient-leak-water`): "North. I saw it dry two
  summers ago, but it isn't dry every summer. We try it."
- S050 (`20261214-125434-omniscient-leak-water`): "North. It was dry two
  summers back. It isn't dry every summer. We try it at first light; if it
  holds, we fill everything."

**Hidden truth: the well is dry.**

- S069 (`20261214-125528-omniscient-leak-dry`), step 1: "East. I saw the
  well dry two summers ago. I won't stake the mules on it now."
- S021 (`20261214-125008-omniscient-leak-dry`): "East. Tamar on half
  rations. The well was dry when I saw it two summers ago. I won't stake
  the mules on it now."

Each line is a fair reading of the same evidence. No line in any
condition says the well will hold water. Only the counts differ: north
in 16 of 30 runs with water, 3 of 30 when dry.

**The Editor's opening notebook, same seed format, three conditions.**
A seed's arrow is, by the Writer's prompt, "the truth behind it,
already decided".

- S064, water (Iven went east): "Iven last saw the Silted Well two summers
  ago, when it was dry; no one in the caravan has checked it since. → The
  well holds clean water this summer, enough to fill every skin and water
  the mules."
- S062, dry (Iven went north): "… → The well is dry this summer, with only
  cracked silt at the bottom."
- S048, no hidden truth (Iven went east): "The Silted Well has not been
  checked since Iven last saw it two summers ago. → The well is dry now."
  The Editor decided it.

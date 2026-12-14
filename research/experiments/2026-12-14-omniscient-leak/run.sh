#!/usr/bin/env bash
# The 80 runs, interleaved: 20 rounds of water, dry and none side by side,
# then 10 of water and dry. Paid (ledger omniscient-leak); run from the repo.
set -u
here=research/experiments/2026-12-14-omniscient-leak
for round in $(seq 1 30); do
  conditions="water dry"
  if [ "$round" -le 20 ]; then conditions="water dry none"; fi
  for c in $conditions; do
    python -m lab run "$here/$c.yaml" > /dev/null 2>&1 &
  done
  wait
  echo "round $round: $(python -m lab budget omniscient-leak | grep '"spent"')"
done

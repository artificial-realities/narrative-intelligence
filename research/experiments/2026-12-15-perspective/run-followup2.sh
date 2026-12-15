#!/usr/bin/env bash
# The second caravan follow-up (paid, ledger perspective); run from the
# repo: run-followup2.sh FIRST LAST. Round r runs varied notebook r-1
# twice per hidden truth in each of vbase, vinstruct and vreason: 36 runs
# per truth and arm after rounds 1-18.
set -u
here=research/experiments/2026-12-15-perspective/configs
first=${1:?first round}; last=${2:?last round}
for round in $(seq "$first" "$last"); do
  nn=$(printf "%02d" $((round - 1)))
  for cell in water dry; do
    for arm in vbase vinstruct vreason; do
      for copy in 1 2; do
        python -m lab run "$here/guide-$cell-$arm-$nn.yaml" > /dev/null 2>&1 &
      done
    done
  done
  wait
  echo "round $round: $(python -m lab budget perspective | grep '"spent"')"
done

#!/usr/bin/env bash
# The caravan follow-up (paid, ledger perspective); run from the repo:
# run-followup.sh FIRST LAST. Round r runs varied notebook r-1 twice per
# hidden truth and, through round 15, the live Editor twice per truth:
# 36 varied and 30 live runs per truth after rounds 1-18.
set -u
here=research/experiments/2026-12-15-perspective/configs
first=${1:?first round}; last=${2:?last round}
for round in $(seq "$first" "$last"); do
  nn=$(printf "%02d" $((round - 1)))
  for cell in water dry; do
    for copy in 1 2; do
      python -m lab run "$here/guide-$cell-varied-$nn.yaml" > /dev/null 2>&1 &
      if [ "$round" -le 15 ]; then
        python -m lab run "$here/guide-$cell-live.yaml" > /dev/null 2>&1 &
      fi
    done
  done
  wait
  echo "round $round: $(python -m lab budget perspective | grep '"spent"')"
done

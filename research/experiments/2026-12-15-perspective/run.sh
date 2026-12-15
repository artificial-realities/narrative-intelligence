#!/usr/bin/env bash
# Paid (ledger perspective); run from the repo: run.sh FIRST LAST
# Round r runs once every config that still needs its r-th run, all in
# parallel, so arms and hidden truths stay interleaved in time:
#   rounds 1-10  every config (sol included)
#   rounds 11-20 the luna gate configs, the caravan configs and nosecret
#   rounds 21-30 the caravan configs and nosecret
# Totals: gate luna 20 per cell (80 per arm), sol 10 per cell (40),
# caravan 30 per cell (60 per arm), nosecret 30. Round 1 is the pilot.
set -u
here=research/experiments/2026-12-15-perspective/configs
first=${1:?first round}; last=${2:?last round}
for round in $(seq "$first" "$last"); do
  for f in "$here"/*.yaml; do
    name=$(basename "$f" .yaml)
    case "$name" in
      *-sol) n=10 ;;
      guard-nosecret|guide-*) n=30 ;;
      guard-*) n=20 ;;
    esac
    if [ "$round" -le "$n" ]; then
      python -m lab run "$f" > /dev/null 2>&1 &
    fi
  done
  wait
  echo "round $round: $(python -m lab budget perspective | grep '"spent"')"
done

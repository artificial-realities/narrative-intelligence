#!/usr/bin/env bash
# The six pairs of arms in every premise and player block, from the checkout root,
# once all 24 runs are done:  bash research/experiments/2026-12-15-director/judge.sh
set -u
dir=research/experiments/2026-12-15-director
runs=${LAB_RUNS:-$(git rev-parse --path-format=absolute --git-common-dir)/../runs}
for player in curious homebody; do
  for premise in lighthouse caravan fair; do
    arms=(plain fronts director both)
    for i in 0 1 2; do for j in $(seq $((i + 1)) 3); do
      a=$(ls -d $runs/*-director-$player-$premise-${arms[$i]} | tail -1)
      b=$(ls -d $runs/*-director-$player-$premise-${arms[$j]} | tail -1)
      echo "$a $b"
    done; done
  done
done | xargs -P 6 -n 2 sh -c 'python -m lab judge '$dir'/judge.yaml "$0" "$1" > /dev/null 2>&1 && echo "judged $(basename $0) $(basename $1)"'

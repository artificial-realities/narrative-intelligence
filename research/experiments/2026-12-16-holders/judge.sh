#!/usr/bin/env bash
# Each holders run against the director test's `both` run of its premise and player,
# from the checkout root:  bash research/experiments/2026-12-16-holders/judge.sh
set -u
dir=research/experiments/2026-12-16-holders
runs=${LAB_RUNS:-$(git rev-parse --path-format=absolute --git-common-dir)/../runs}
for player in curious homebody; do
  for premise in lighthouse caravan fair; do
    b=$(ls -d $runs/*-director-$player-$premise-both | tail -1)
    for n in 1 2; do
      a=$(ls -d $runs/*-holders-$player-$premise-$n | tail -1)
      echo "$a $b"
    done
  done
done | xargs -P 6 -n 2 sh -c 'python -m lab judge '$dir'/judge.yaml "$0" "$1" > /dev/null 2>&1 && echo "judged $(basename $0) $(basename $1)"'

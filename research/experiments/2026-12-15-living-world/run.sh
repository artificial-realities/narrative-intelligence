#!/usr/bin/env bash
# Run the 18 configs, six at a time, from the checkout root:
#   bash research/experiments/2026-12-15-living-world/run.sh
set -u
dir=research/experiments/2026-12-15-living-world
ls $dir/*.yaml | xargs -P 6 -I{} sh -c 'python -m lab run {} > "$(dirname {})/log-$(basename {} .yaml).txt" 2>&1'
grep -h "^done\|^stopped\|Error" $dir/log-*.txt

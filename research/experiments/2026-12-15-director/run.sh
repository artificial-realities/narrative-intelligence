#!/usr/bin/env bash
# Run the configs given (default: all), six at a time, from the checkout root:
#   bash research/experiments/2026-12-15-director/run.sh [CONFIG...]
set -u
dir=research/experiments/2026-12-15-director
mkdir -p $dir/logs
if [ $# -eq 0 ]; then set -- $dir/configs/*.yaml; fi
printf '%s\n' "$@" | xargs -P 6 -I{} sh -c 'python -m lab run {} > "'$dir'/logs/$(basename {} .yaml).txt" 2>&1'
grep -h "^done\|^stopped\|Error" $dir/logs/*.txt

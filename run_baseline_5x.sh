#!/bin/bash
# Run the baseline agent 5 times with the LLM simulated user, then print the summary.
#   ./run_baseline_5x.sh <case>
set -euo pipefail
CASE=${1:?case}
for i in 01 02 03 04 05; do
  if [ -e "cases/$CASE/runs/baseline-sim/run-$i" ]; then echo "run-$i exists, skipping"; continue; fi
  ./run.sh "$CASE" sim "run-$i"
done
python3 summarize.py "$CASE" baseline-sim

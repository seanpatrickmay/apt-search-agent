#!/bin/bash
# Run one test case once in a fresh container.
#
#   ./run.sh <case> <mode> <run-name> [agent]
#
#   case      01-budget-holds | 02-must-have-features | 03-prices-match-source
#   mode      sim (an LLM plays the user) | human (you type in the terminal) | web (you use the page at http://localhost:8080)
#   run-name  output folder name, e.g. run-01   -> cases/<case>/runs/<agent>-<mode>/<run-name>/
#   agent     baseline (default) | proposed
#
# Example: ./run.sh 01-budget-holds sim run-01
set -euo pipefail
CASE=${1:?case}; MODE=${2:?mode sim|human}; RUN=${3:?run name}; AGENT=${4:-baseline}
OUT="$PWD/cases/$CASE/runs/$AGENT-$MODE/$RUN"
if [ -e "$OUT" ]; then echo "$OUT already exists; pick another run name." >&2; exit 1; fi
mkdir -p "$OUT"
# Recorded in the run's config.json, so a run can always be traced to the code and image it used.
CODE_SHA="$(git rev-parse --short HEAD 2>/dev/null || echo unknown)"
git diff --quiet HEAD 2>/dev/null || CODE_SHA="$CODE_SHA-uncommitted-changes"
IMAGE_BUILT="$(docker image inspect -f '{{.Created}}' apt-search-tests 2>/dev/null || echo unknown)"
TTY=""; [ "$MODE" = human ] && TTY="-it"
PORT=""; [ "$MODE" = web ] && TTY="-it" && PORT="-p 8080:8080"
docker run --rm $TTY $PORT --add-host=host.docker.internal:host-gateway \
  -e CASE="$CASE" -e MODE="$MODE" -e AGENT="$AGENT" -e TESTER="${TESTER:-unknown}" \
  -e CODE_SHA="$CODE_SHA" -e IMAGE_BUILT="$IMAGE_BUILT" \
  -v "$OUT:/output" apt-search-tests
echo "Outputs in $OUT"

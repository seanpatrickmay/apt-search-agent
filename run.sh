#!/bin/bash
# Run one test case once in a fresh container.
#
#   ./run.sh <case> <mode> <run-name> [agent] [remote]
#
#   case      01-budget-holds | 02-must-have-features | 03-prices-match-source
#   mode      sim (an LLM plays the user) | human (you type in the terminal) | web (you use the page at http://localhost:8080)
#   run-name  output folder name, e.g. run-01   -> cases/<case>/runs/<agent>-<mode>/<run-name>/
#   agent     baseline (default) | proposed
#   remote    optional: send every model call to Mixlayer (reads MIXLAYER_API_KEY from the environment or .env)
#             instead of the local Ollama. Without it, Ollama is used.
#
# Example: ./run.sh 01-budget-holds sim run-01
#          ./run.sh 01-budget-holds web p01 proposed remote
set -euo pipefail
CASE=${1:?case}; MODE=${2:?mode sim|human}; RUN=${3:?run name}; AGENT=${4:-baseline}; BACKEND=${5:-ollama}
OUT="$PWD/cases/$CASE/runs/$AGENT-$MODE/$RUN"
if [ -e "$OUT" ]; then echo "$OUT already exists; pick another run name." >&2; exit 1; fi
mkdir -p "$OUT"
# Recorded in the run's config.json, so a run can always be traced to the code and image it used.
CODE_SHA="$(git rev-parse --short HEAD 2>/dev/null || echo unknown)"
git diff --quiet HEAD 2>/dev/null || CODE_SHA="$CODE_SHA-uncommitted-changes"
IMAGE_BUILT="$(docker image inspect -f '{{.Created}}' apt-search-tests 2>/dev/null || echo unknown)"
TTY=""; [ "$MODE" = human ] && TTY="-it"
PORT=""; [ "$MODE" = web ] && TTY="-it" && PORT="-p 8080:8080"
REMOTE_ARGS=()
if [ "$BACKEND" = remote ]; then
  [ -f .env ] && { set -a; . ./.env; set +a; }
  : "${MIXLAYER_API_KEY:?remote needs MIXLAYER_API_KEY (export it or put it in .env)}"
  M="${MIXLAYER_MODEL:-qwen/qwen3.5-4b-free}"
  # -e NAME with no value passes the key through from this shell, so it never appears on the command line.
  REMOTE_ARGS=(-e LLM_BACKEND=mixlayer -e MIXLAYER_API_KEY -e MIXLAYER_MODEL="$M" -e PI_MODEL="mixlayer/$M" -e SIM_MODEL="$M" -e CHECK_MODEL="$M")
fi
docker run --rm $TTY $PORT --add-host=host.docker.internal:host-gateway "${REMOTE_ARGS[@]}" \
  -e CASE="$CASE" -e MODE="$MODE" -e AGENT="$AGENT" -e TESTER="${TESTER:-unknown}" \
  -e CODE_SHA="$CODE_SHA" -e IMAGE_BUILT="$IMAGE_BUILT" \
  -v "$OUT:/output" apt-search-tests
echo "Outputs in $OUT"

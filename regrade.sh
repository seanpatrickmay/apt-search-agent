#!/bin/bash
# Re-run the grader on existing run folders after changing make_outputs.py (rebuild the image first).
#   ./regrade.sh cases/01-budget-holds/runs/baseline-sim/run-*
set -euo pipefail
for RUN in "$@"; do
  CASE=$(echo "$RUN" | sed -E 's#.*cases/([^/]+)/runs/.*#\1#')
  GROUP=$(basename "$(dirname "$RUN")")
  docker run --rm --add-host=host.docker.internal:host-gateway -e CASE="$CASE" -e AGENT="${GROUP%-*}" -e MODE="$( [ "${GROUP##*-}" = human ] && echo human || echo sim )" \
    -v "$PWD/$RUN:/output" apt-search-tests python3 /task/harness/make_outputs.py /output
done

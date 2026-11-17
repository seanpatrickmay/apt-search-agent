#!/bin/bash
# One command for the test-case video. Start your screen recording first, then:
#
#   ./record_video.sh <case> <your-name>
#   e.g. ./record_video.sh 01-budget-holds aahil
#
# It checks setup, builds the image, runs the baseline once with the simulated user and
# explains the breakdowns it found, shows the 5 committed baseline runs, then starts a
# user-testing session where you play the user.
set -uo pipefail
CASE=${1:?usage: ./record_video.sh <case> <your-name>}; TESTER=${2:?usage: ./record_video.sh <case> <your-name>}
[ -d "cases/$CASE" ] || { echo "No case '$CASE'. Choose one of: $(ls cases | tr '\n' ' ')"; exit 1; }
STAMP=$(date +%m%d-%H%M)
banner() { printf '\n\033[1m%s\n%s\n%s\033[0m\n' "========================================================================" "$1" "========================================================================"; }

banner "STEP 0  Setup check"
docker info >/dev/null 2>&1 || { echo "Docker is not running. Start Docker Desktop and run this again."; exit 1; }
echo "Docker: running"
curl -s http://localhost:11434/api/tags >/dev/null || { echo "Ollama is not running. Open the Ollama app and run this again."; exit 1; }
echo "Ollama: running"
if ! curl -s http://localhost:11434/api/tags | grep -q '"qwen3.5-studio'; then
  MEM_GB=$(( $(sysctl -n hw.memsize 2>/dev/null || awk '/MemTotal/{print $2*1024}' /proc/meminfo) / 1073741824 ))
  if [ "$MEM_GB" -ge 16 ]; then SIZE=4b; else SIZE=2b; fi
  echo "Model qwen3.5-studio not found. ${MEM_GB} GB memory, so downloading Qwen3.5-$SIZE (about 3-4 GB)..."
  ollama pull "qwen3.5:$SIZE" && ollama create qwen3.5-studio -f "Modelfile-$SIZE" || exit 1
fi
echo "Model: qwen3.5-studio ready"

banner "STEP 1  Build the environment (one Docker image; every run starts a fresh container)"
docker build -t apt-search-tests . || exit 1

banner "STEP 2  Baseline agent, simulated user  (case $CASE)"
echo "An LLM plays the user from the persona in cases/$CASE/case.json. The agent can only use"
echo "the mock listing site and mock maps. This takes about 3-15 minutes."
./run.sh "$CASE" sim "video-$TESTER-$STAMP"
RUN="cases/$CASE/runs/baseline-sim/video-$TESTER-$STAMP"

banner "STEP 3  What went wrong in that run (graded against the frozen ground truth)"
python3 explain_run.py "$RUN"
echo; echo "Output files in $RUN:"; ls "$RUN"

banner "STEP 4  The 5 baseline runs in the repo: how many showed each breakdown"
python3 summarize.py "$CASE" baseline-sim 2>/dev/null || echo "(no committed baseline runs yet)"

banner "STEP 5  User testing: now YOU play the user"
echo "Follow the task card. Press Enter to send the suggested first message, chat as a real"
echo "user would, type /done when finished, then answer the probes and the survey."
read -r -p "Press Enter to start user testing (or Ctrl+C to stop here)... " _
TESTER="$TESTER" ./run.sh "$CASE" human "video-$TESTER-$STAMP"
python3 explain_run.py "cases/$CASE/runs/baseline-human/video-$TESTER-$STAMP"

banner "DONE  Stop your screen recording. Upload it and add the link to team/core-metrics.md."

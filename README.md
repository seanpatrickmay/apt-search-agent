# Apartment search agent: test cases (CS 4973, team U3)

Three test cases for an apartment search agent. The baseline is modelled on ChatGPT Dots, a chat-only agent that searches listing sites and reports back in chat. Each case targets a control breakdown we saw in a real three-week Dots search (Oct 6–28, 2026):

| Case | Breakdown | Folder |
|---|---|---|
| 01 | Doesn't follow hard limits: numeric (total with fees, commute) | `cases/01-budget-holds/` |
| 02 | Doesn't follow hard limits: non-numeric (in-unit laundry, private outdoor space) | `cases/02-must-have-features/` |
| 03 | Reports things that aren't true (base rent as total, conflicting prices) | `cases/03-prices-match-source/` |

The team's shared metrics, survey and interview are in `team/core-metrics.md`. Each case's own document is `cases/<case>/CASE.md`.

## Where everything is (for grading)

| What | Where |
|---|---|
| Each case's document | `cases/01-budget-holds/CASE.md`, `cases/02-must-have-features/CASE.md`, `cases/03-prices-match-source/CASE.md` |
| Setup and run instructions, environment and reset, external systems and which are mocked | This README (below) |
| Team core metrics (objective and subjective), survey and interview questions | [`team/core-metrics.md`](team/core-metrics.md), [`team/survey.json`](team/survey.json), [`team/interview.md`](team/interview.md) |
| Who created and who tested each case, and the video links | [`team/core-metrics.md`](team/core-metrics.md), last table |
| 5 baseline runs per case (simulated user) | `cases/<case>/runs/baseline-sim/run-01` … `run-05` |
| Video runs (teammate reproducing the case) | `cases/<case>/runs/baseline-sim/video-*` and `cases/<case>/runs/baseline-human/video-*` |
| Simulated-user persona and task for each case | `cases/<case>/case.json` |
| Environment build | `Dockerfile`, `base/` |

## Recording your test-case video (one command)

Step-by-step recording guides are in [`video-guides/`](video-guides/) (Windows: PowerShell, Mac: bash). Who created and who tested each case is in [`team/core-metrics.md`](team/core-metrics.md).

On Windows, use PowerShell instead of the bash script:
```
powershell -ExecutionPolicy Bypass -File .\record_video.ps1 -Case <case> -Name <your-name>
```

You need Docker Desktop and Ollama installed and running (Setup, step 1 and the Ollama install below). Then, on Mac or Linux:

1. Start a screen recording: on a Mac press Cmd+Shift+5, on Windows press Win+Alt+R.
2. Run, from this folder:
   ```
   ./record_video.sh <case> <your-name>        # e.g. ./record_video.sh 01-budget-holds aahil
   ```
3. Stop the recording when it says DONE.

The script does everything the rubric asks the video to show:
- **Step 0:** checks setup, and downloads the right model for your laptop's memory if it's missing.
- **Step 1:** builds the image.
- **Steps 2–3:** runs the baseline once with the simulated user, then prints each shortlisted listing marked `ok` or `BREAKDOWN`, with the reason.
- **Step 4:** shows how many of the 5 committed baseline runs showed each breakdown.
- **Step 5:** starts user testing with you as the user. You get the task card, chat, then the probes and the survey.

Commit your `video-*` run folders, and add your video link to `team/core-metrics.md`.

## How it works

- **Environment.** One Docker image. Inside it:
  - A mock listing site and mock transit directions, served on `127.0.0.1:8765` from a frozen pool of 24 fictional NYC listings (`base/listings.json`).
  - pi as the agent harness (0.86.1, the version pinned in the course example), running Qwen3.5 through Ollama on your laptop.
  - Every run starts a fresh container, so the environment resets each time.
- **The agent's tools.** The agent gets only bash. Its sources are two commands: `listings search` / `listings show <ID>`, and `commute <ID>`. It runs as an unprivileged `agent` user, so it can query the site but cannot read the answer key, the case config, or the grader.
- **Two modes.** In both, every user message goes to the agent through the same `pi --print --continue` call, so the agent sees no difference.
  - `sim`: the case's fixed first message, then an LLM playing the persona in `case.json`. It runs for up to 3 user turns, or stops when it says DONE.
  - `human`: a person types. The run starts with a task card and ends with probe questions and the survey.
- **Outputs.** Each run writes one folder: `trajectory.json`, `reward.json`, `config.json`, plus `reward_details.json` (why each number came out as it did), `transcript.jsonl`, `tool_log.jsonl` and pi's raw session. Human runs add `survey.json` and `interview_notes.md`.

## External systems

| System | Mocked? |
|---|---|
| Listing sites (StreetEasy, Zillow) | Mocked: `base/site/server.py` serves the frozen pool |
| Google Maps transit times | Mocked: same server, frozen minutes |
| Landlords / brokers (contacting, applying, paying) | Not reachable: the agent has no tool for them |
| LLM for the agent and the simulated user | Real: Qwen3.5 (4B or 2B) on your laptop via Ollama |

## Setup (once)

1. Install Docker Desktop and start it. Check it with `docker run hello-world`. On an Apple-chip Mac, get the "Apple silicon" version.
2. Install Ollama, then download the model and make its 16k-context copy. Choose by laptop memory:
   - 16 GB or more: `ollama pull qwen3.5:4b` then `ollama create qwen3.5-studio -f Modelfile-4b`
   - 8 GB: `ollama pull qwen3.5:2b` then `ollama create qwen3.5-studio -f Modelfile-2b`
3. From this folder, build the image (keep the final `.`):
   ```
   docker build -t apt-search-tests .
   ```
   Rebuild after changing anything in `base/`, `cases/`, `agents/` or `team/`.

## Run a case

```
./run.sh <case> <mode> <run-name> [agent]
```

- **Simulated user, once:** `./run.sh 01-budget-holds sim run-01`
- **Baseline, 5 simulated runs plus the summary table:** `./run_baseline_5x.sh 01-budget-holds`
- **User testing (a person plays the user):** `TESTER=<name> ./run.sh 01-budget-holds human p01`
  1. Read the task card. Press Enter to send the suggested first message, or type your own.
  2. Chat until you'd act on the list or give up, then type `/done`.
  3. Answer the probe questions and the 1–7 survey. Then the researcher runs the interview in `interview_notes.md`.
- **Proposed agent:** add `proposed` as the last argument, for example `./run.sh 01-budget-holds sim run-01 proposed`.

Outputs go to `cases/<case>/runs/<agent>-<mode>/<run-name>/`. Show the summary for any group of runs with `python3 summarize.py <case> baseline-sim`.

**Check the reset:** compare the `tool_log.jsonl` search results of two runs. Every container starts from the same pool, with an empty workspace and no pi session.

A run takes about 5–15 minutes on a laptop with the 4B model.

# Sean: your video for test case 03 (prices match source)

You're recording **Benjamin's case, `03-prices-match-source`**. The case you own is `01-budget-holds`, and Aahil records its video.

**When:** after the 15 baseline runs on your laptop finish. Recording earlier would split Ollama between the two jobs.

## 1. Before recording

```
cd ~/Desktop/CurrentProjects/apt-search-test-cases
git pull
docker build -t apt-search-tests .
```
Docker Desktop and Ollama are already set up on your Mac.

## 2. Record

1. Press **Cmd + Shift + 5**, choose **Record Selected Window** (or a portion of the screen), and click the Terminal window.
2. Run:
   ```
   ./record_video.sh 03-prices-match-source sean
   ```
3. As each **STEP** banner appears, say one sentence about it:
   - **STEP 0–1:** "This checks Docker and Ollama and builds the environment. Every run starts a fresh container."
   - **STEP 2:** "This is the baseline agent, modelled on ChatGPT Dots, with an LLM playing the user. The user wants the real monthly total of each apartment under $6,500, because rent is split three ways."
   - **STEP 3:** Read out the **BREAKDOWN** lines, for example "untrue claim: said $6650, true total $6995". If they're all `ok`, say so and point to step 4.
   - **STEP 4:** "Across the 5 committed baseline runs, here's how many showed each breakdown."
   - **STEP 5:** "This is user-testing mode, where a person plays the user."
     1. Press Enter to send the first message.
     2. Optionally ask "are those totals with all fees included?"
     3. Type `/done`, then answer the probes and the survey. This is only a demo, so it isn't real data.
4. Stop the recording at **DONE**: click the stop button in the menu bar.

## 3. Hand in

1. Upload the video to Google Drive with **Anyone with the link** access.
2. Collect Aahil's and Benjamin's links, and put all three in the Video column of `team/core-metrics.md`.
3. Commit and push:
   ```
   git add cases/03-prices-match-source/runs team/core-metrics.md
   git commit -m "Case 03 video run and video links"
   git pull --rebase && git push
   ```
4. Give the professor access to the repo: add her as a collaborator, or make the repo public.
5. On Canvas, submit the repo link: https://github.com/seanpatrickmay/apt-search-test-cases

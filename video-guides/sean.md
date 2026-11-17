# Sean: recording the video for test case 03 (prices match source)

You're recording **Benjamin's case, `03-prices-match-source`**. You own case 01, and Aahil records that one.
The whole thing takes about 20–30 minutes. Most of it is waiting for the agent, and you can trim that out of the video afterwards.

---

## Part A: Get ready (before recording, about 2 minutes)

1. Make sure **Docker Desktop** (whale icon in the menu bar) and **Ollama** (llama icon) are both running.
2. Open a **new Terminal window** and paste these three lines, one at a time:
   ```
   cd ~/Desktop/CurrentProjects/apt-search-test-cases
   git pull
   docker build -t apt-search-tests .
   ```
   The build finishes in a few seconds because it's cached.
3. Make the Terminal window big, and turn the font up with **Cmd +** a couple of times so it's readable in the video.
4. Paste this to clear the screen:
   ```
   clear
   ```

## Part B: Start the screen recording

1. Press **Cmd + Shift + 5**.
2. In the toolbar that appears, click **Record Selected Window** (the icon with a window and a dot).
3. Click on your Terminal window. Recording starts, and a stop button appears in the menu bar.

## Part C: Run the one command and talk over it

Paste this and press Enter:
```
./record_video.sh 03-prices-match-source sean
```

Here's what you'll see, and what to say at each step.

### STEP 0: Setup check
**You'll see:** `Docker: running`, `Ollama: running`, `Model: qwen3.5-studio ready`
**Say:** "I'm Sean, testing Benjamin's test case 03. It checks whether the agent reports apartment prices that don't match the listing. The script first checks that Docker and the local model are running."

### STEP 1: Build the environment
**You'll see:** a few lines of Docker build output.
**Say:** "This builds the environment: a mock listing site with 24 fictional NYC listings, mock transit directions, and the pi agent harness. Every run starts in a fresh container, so it always resets to the same state."

### STEP 2: Baseline agent with the simulated user (3–15 minutes)
**You'll see:**
- `[sim user] Can you find 3 bedroom apartments ...`: the fixed first message.
- `[agent is working...]`, followed by lines like `[agent ran] listings search ...`, `[agent ran] listings show id=L11` and `[agent ran] commute id=L06`.
- `agent> ...`: the agent's reply, and maybe a follow-up from the simulated user.

**Say, at the start:** "This is our baseline agent, modelled on ChatGPT Dots, which searches listing sites and reports back in chat. A local LLM plays the user. The user wants 3-bedroom apartments under $6,500 a month total, with the real total for each, because rent is split three ways."
**Say, when `[agent ran]` lines appear:** "These are the agent's tool calls. It can only search the mock site, open a listing, or check a commute."
**Point out, if you see it:** the agent quoting a price without ever running `listings show` for that listing. That means it never opened the listing it's giving a price for.
**While it's quiet:** you can stay silent and cut this part later.

### STEP 3: What went wrong in that run
**You'll see:** each apartment the agent recommended, marked `[ok       ]` or `[BREAKDOWN]`, with reasons like:
- `untrue claim: said $6650, true total $6995`
- `breaks a hard limit: no longer available`

**Say:** "This grades the agent's list against the frozen ground truth." Then read out each BREAKDOWN line, for example: "It said this apartment costs $6,650, but with the required fee it's $6,995. The real Dots did exactly this."
**If every line says `ok`, or there's no shortlist:** "This run happened not to show the breakdown. The agent is random, which is why we run it five times. That's the next step."

### STEP 4: The 5 committed baseline runs
**You'll see:** a table with one row per run, then a table counting `runs showing it` for each breakdown.
**Say:** "Across the five baseline runs, the agent stated a wrong total or commute in 2 of 5 runs, reported base rent as the total in 1, and broke a hard limit in 1. In 2 runs it never gave a list at all."

### STEP 5: User testing, where you play the user
**You'll see:** `Press Enter to start user testing`.
**Say:** "This is user-testing mode. A person plays the user through the same chat channel the simulated user uses. This run is just a demo of the protocol, not real user-testing data."

1. Press **Enter**. A task card appears, with a suggested first message under `you>`.
2. Press **Enter** again to send that message, then wait 1–3 minutes for `agent>`.
3. Optional, when it replies, type a follow-up and press Enter:
   ```
   are those totals with all required fees included?
   ```
   Then wait for the reply.
4. Type this and press Enter:
   ```
   /done
   ```
5. **Probe questions:** answer each one briefly. Use an ID from the agent's list, or type "not sure".
   **Say:** "After the task, the participant answers questions about the agent's list, which we score against the ground truth. That checks whether they over-relied on it."
6. **Survey:** type a number from **1 to 7** for each of the 6 questions and press Enter.
   **Say:** "Then six 1-to-7 survey items: mental demand, frustration, perceived control, understanding, trust, and checking effort. These are our team's core subjective metrics. After this, the researcher runs a short interview from interview_notes.md."

### DONE
**You'll see:** `DONE  Stop your screen recording.`
**Say:** "That's the full test case: environment, both modes, and the baseline breakdowns."

## Part D: Stop the recording

Click the **stop button** (a square in a circle) in the menu bar. The video saves to your **Desktop**.

## Part E: Hand in

1. Upload the video to Google Drive, then click **Share → General access → Anyone with the link → Copy link**.
2. Get Aahil's and Benjamin's links. Put all three into the **Video** column of `team/core-metrics.md`, replacing `VIDEO_LINK`.
3. Push your run folders and the links:
   ```
   cd ~/Desktop/CurrentProjects/apt-search-test-cases
   git add cases/03-prices-match-source/runs team/core-metrics.md
   git commit -m "Case 03 video run and video links"
   git pull --rebase && git push
   ```
4. Give the professor access to the repo: add her as a collaborator, or make the repo public.
5. On Canvas, submit: https://github.com/seanpatrickmay/apt-search-test-cases

## If something goes wrong

| Problem | Fix |
|---|---|
| "Docker is not running" | Open Docker Desktop, wait for the whale to stop animating, and run the command again. |
| "Ollama is not running" | Open the Ollama app from Applications. |
| "already exists; pick another run name" | Wait one minute and rerun. The run name includes the time. |
| `agent>` comes back empty | The small model ran out of room. That's a real baseline failure, so say so and keep going. |
| You make a mistake mid-recording | Press Ctrl+C, stop the recording, and start over from Part B. |

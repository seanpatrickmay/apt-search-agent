# Benjamin: your video for test case 02 (must-have features)

You're recording **Aahil's case, `02-must-have-features`**, to show that someone who didn't build it can set it up and run it from the docs alone. The case you own is `03-prices-match-source` (see step 6).

**Time:** about 45 minutes the first time, mostly downloads and waiting.
**Deadline:** the whole team submits by midnight tonight, so send Sean your link by **11 PM**.

---

## 1. Install three things (one time, about 15 minutes)

1. **Git for Windows**: https://git-scm.com/download/win. Keep all the defaults.
2. **Docker Desktop**: https://www.docker.com/products/docker-desktop/
   - Install it, restart if it asks, and open it.
   - Wait until the bottom-left corner says **Engine running**.
   - If it asks to install or update WSL, say yes.
3. **Ollama**: https://ollama.com/download/windows. Install it. It runs in the background, with a llama icon in the system tray.

## 2. Get the repo

1. Accept the GitHub invite, either from your email or at https://github.com/seanpatrickmay/apt-search-test-cases/invitations.
2. Open **PowerShell** (Start menu, then type "PowerShell") and paste:
   ```
   git config --global user.name "Benjamin Tso"
   git config --global user.email "YOUR_EMAIL"
   cd $HOME\Documents
   git clone https://github.com/seanpatrickmay/apt-search-test-cases.git
   cd apt-search-test-cases
   ```
   The first time, a browser window opens so you can log in to GitHub.

## 3. Download the model and build, before you record (about 10 minutes)

This keeps the downloads out of the video. In the same PowerShell window, run the line for your laptop's memory (Settings → System → About → Installed RAM):

- **16 GB or more:**
  ```
  ollama pull qwen3.5:4b ; ollama create qwen3.5-studio -f Modelfile-4b
  ```
- **8 GB:**
  ```
  ollama pull qwen3.5:2b ; ollama create qwen3.5-studio -f Modelfile-2b
  ```

Then build the image, and pull the latest version of the repo:
```
docker build -t apt-search-tests .
git pull
```

## 4. Record

1. Click on the PowerShell window, then press **Win + Alt + R** to start recording it (Xbox Game Bar). If that does nothing, open **Snipping Tool**, click **Record**, and select the PowerShell window.
2. Run:
   ```
   powershell -ExecutionPolicy Bypass -File .\record_video.ps1 -Case 02-must-have-features -Name benjamin
   ```
3. As each **STEP** banner appears, say one sentence about it. Suggested lines:
   - **STEP 0–1:** "This checks Docker and Ollama and builds the environment. Every run starts a fresh container, so it resets to the same state."
   - **STEP 2:** "This is the baseline agent, modelled on ChatGPT Dots, with an LLM playing the user. The user's must-haves are a washer and dryer inside the apartment, and private outdoor space. A building laundry room or a shared roof deck doesn't count." Then wait. It takes 3–15 minutes, and you can cut the waiting out later.
   - **STEP 3:** Read out any line marked **BREAKDOWN** and its reason, for example "breaks a hard limit: laundry: in-building" or "shown as a match but unknown: laundry not stated". If every line says `ok`, say "no breakdown this run, the agent is random, so see step 4."
   - **STEP 4:** "Across the 5 committed baseline runs, here's how many showed each breakdown."
   - **STEP 5:** "This is user-testing mode, where a person plays the user."
     1. Press Enter to send the suggested first message and wait for the reply (1–3 minutes).
     2. Optionally send one follow-up, like "do all of these definitely have a washer/dryer in the unit?"
     3. Type `/done`.
     4. Answer the 3 questions however you like, and type numbers 1–7 for the survey. This is only a demo, so it isn't real user-testing data.
4. When it says **DONE**, stop the recording: **Win + Alt + R** again, or Stop in Snipping Tool. The video is saved in `Videos\Captures`.

**The video must show three things, and the script covers all of them:** how the case is set up, how a user would run it in user testing, and the control breakdowns with the baseline.

## 5. Hand it in

1. **Upload the video** to Google Drive, click **Share → General access → Anyone with the link**, and send Sean the link.
2. **Push your run folders.** In PowerShell, in the repo folder:
   ```
   git add cases/02-must-have-features/runs
   git commit -m "Case 02 video run (Benjamin)"
   git pull --rebase
   git push
   ```

## 6. Your own case: 03-prices-match-source

1. Open https://github.com/seanpatrickmay/apt-search-test-cases/blob/main/cases/03-prices-match-source/CASE.md.
2. Click the **pencil icon** and read the whole document. Change anything that isn't how you'd say it.
3. Click **Commit changes**.

Sean records the video for your case.

## If something goes wrong

| Problem | Fix |
|---|---|
| "running scripts is disabled on this system" | Use the full `powershell -ExecutionPolicy Bypass -File ...` line from step 4. |
| "Docker is not running" or a WSL error | Open Docker Desktop and wait for **Engine running**. If it still fails, open PowerShell as administrator, run `wsl --update`, then restart Docker Desktop. |
| "Ollama is not running" | Open **Ollama** from the Start menu. |
| An agent reply takes more than 5 minutes | That's normal on a laptop, especially with 8 GB. Keep waiting. |
| `agent>` comes back empty | The small model ran out of room before replying. That's a real baseline failure, so keep going and mention it. |
| Anything else | Text Sean a screenshot. |

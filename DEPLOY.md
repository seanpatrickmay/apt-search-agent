# Deploying the demo (Render + Mixlayer)

Serves one case (default: `01-budget-holds`, `proposed` agent) as a web page. No survey, no results files: the
top-right button is "Start over" and clears the chat. Model calls go to Mixlayer (`qwen/qwen3.5-4b-free`).

## Deploy
1. Commit and push `render.yaml`, `base/`, `run.sh` and the other changed files to GitHub.
2. Render dashboard > New > Blueprint > pick this repo. It reads `render.yaml`.
3. When asked, set `MIXLAYER_API_KEY`. Optionally set `ACCESS_PASSWORD` (any user name works); blank means open.
4. Wait for the Docker build (a few minutes). The URL is on the service page.

## Behaviour to know
- One shared session. Anyone with the URL sees and continues the same chat; "Start over" resets it for everyone.
- Free instances sleep after 15 minutes idle (first load after that takes about a minute) and lose the chat.
- Logs are on the service's Logs tab. Files in `/tmp/output` (transcript, tool and gate logs) reset on each deploy.
- The agent never sees the API key: `base/harness/llm.py` runs a local proxy that adds it.

## Change the case, agent or model
Edit the env vars in the dashboard: `CASE` (`01-budget-holds`, `02-must-have-features`, `03-prices-match-source`),
`AGENT` (`proposed` or `baseline`), `MIXLAYER_MODEL` (see `mxl models list --live-prices`).

## Local runs are unchanged
Ollama is still the default. Add `remote` to use Mixlayer: `./run.sh 01-budget-holds web p01 proposed remote`
(Windows: `run_web.ps1 ... -Remote`). It reads `MIXLAYER_API_KEY` from the environment or `.env`.

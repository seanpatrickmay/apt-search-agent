---
layout: rubric
section: Results
points: 3 points
---

- Your results from the automated runs and from user testing, compared with the baseline
- **Full credit:** both kinds of results are compared with the baseline and reported honestly
- 1–2 points if the results are thin, or if only one kind of testing is reported: one kind caps Results at 2

---

# Automated runs vs baseline

<h3>15 runs on our test listings: 5 per test case, simulated user</h3>

<div class="ba">
  <div class="ba-block" v-for="m in [{t:'Broke a hard limit', b:5, o:0}, {t:'Got a total or commute wrong', b:11, o:0}, {t:'Succeeded at the task', b:2, o:15}]" :key="m.t">
    <div class="ba-label">{{ m.t }}</div>
    <div class="ba-rows">
      <div class="ba-row"><span class="ba-who">Baseline</span><span class="ba-boxes"><i v-for="i in 15" :key="i" :class="{ on: i <= m.b }"></i></span><span class="ba-num">{{ m.b }} / 15</span></div>
      <div class="ba-row"><span class="ba-who">Ours</span><span class="ba-boxes"><i v-for="i in 15" :key="i" :class="{ on: i <= m.o }"></i></span><span class="ba-num">{{ m.o }} / 15</span></div>
    </div>
  </div>
</div>

<p class="ba-next">Next: run ours on the 23 real NYC listings too.</p>

<!--
Same three rows and the same 15 baseline runs as slide 7, so the two read as before and after. A filled square is a run where it happened.
Source: python3 summarize.py <case> baseline-sim and python3 summarize.py <case> proposed-sim, run on branch aahil/proposed-sim-runs (PR #6, into proposed-agent). Runs: cases/*/runs/baseline-sim/run-01..05 and cases/*/runs/proposed-sim/run-01..05. Task success = non-empty shortlist, 0 hard-limit violations, 0 unknowns shown as matches, 0 claim errors (team/core-metrics.md).

Per test case, runs showing it (baseline -> ours):
- 01 Number limits: limit break 3/5 -> 0/5, wrong total or commute 5/5 -> 0/5, success 0/5 -> 5/5
- 02 Must-haves: limit break 1/5 -> 0/5, unknown must-have shown as a match 1/5 -> 0/5, wrong total or commute 4/5 -> 0/5, success 1/5 -> 5/5
- 03 Prices: limit break 1/5 -> 0/5, wrong total or commute 2/5 -> 0/5, success 1/5 -> 5/5; baseline gave no shortlist in 2 runs. Ours surfaced 4 price conflicts (runs 01, 03, 05), 0 passed silently; baseline 0 and 0.
Item counts: limit-breaking listings 7/1/1 -> 0/0/0; wrong claims 13/6/3 -> 0/0/0 (of 168 checked for ours). Avg listings on the shortlist that meet every limit: 1.6/1.4/2.0 -> 5.6/5.6/5.6.
Listings the agent opened per run: 3.7 -> 13.1 on average (3.0/5.8/2.2 -> 13.8/10.4/15.0).
Time per run: 4.8 -> 2.0 min on average (started_at/finished_at), but the model builds differ (Q4_K_M on llama.cpp vs nvfp4 on MLX), so don't read the speed-up as the harness's.
All of these match the table in PR #6.
Caveats (slide 16): not the same model build; 3 harness versions across our runs; runs that looped were replaced or stopped (PR #6, "Read before comparing").
Real listings: baseline only so far (cases/*/runs/baseline-sim-real, 23 listings frozen 2026-12-09): limit break 2/15, unknown 1/15, wrong claim 7/15, success 7/15.
-->

<style>
.ba { display: flex; flex-direction: column; margin-top: 10px; }
.ba-block { display: grid; grid-template-columns: 250px 1fr; align-items: center; column-gap: 20px; padding: 12px 0; border-top: 1.5px solid var(--line); }
.ba-block:first-child { border-top: 0; padding-top: 4px; }
.ba-label { font-size: 22px; font-weight: 650; color: var(--ink); line-height: 1.25; }
.ba-row { display: grid; grid-template-columns: 96px auto 1fr; align-items: center; column-gap: 16px; height: 34px; }
.ba-who { font-size: 20px; color: var(--ink); }
.ba-boxes { display: flex; gap: 4px; }
.ba-boxes i { width: 20px; height: 20px; border-radius: 4px; background: var(--accent-soft); box-shadow: inset 0 0 0 1px #c3d2e8; }
.ba-boxes i.on { background: var(--accent); box-shadow: none; }
.ba-num { font-size: 28px; font-weight: 750; color: var(--accent); font-variant-numeric: tabular-nums; white-space: nowrap; }
.ba-next { font-size: 22px; margin-top: 12px; }
</style>

---

# User testing vs baseline

<table class="ut">
  <colgroup><col class="lab"><col class="pilot"><col span="4"></colgroup>
  <thead>
    <tr class="grp"><th></th><th colspan="3">Baseline</th><th colspan="2" class="ours">Our agent</th></tr>
    <tr class="who"><th></th><th>Pilot<br>teammate, case 01</th><th>P1</th><th>P2</th><th class="ours">P1</th><th>P2</th></tr>
  </thead>
  <tbody>
    <tr><td>Listings that break a limit</td><td>1 of 2</td><td class="slot"><i></i></td><td class="slot"><i></i></td><td class="slot ours"><i></i></td><td class="slot"><i></i></td></tr>
    <tr><td>Wrong totals or commutes</td><td>1 of 4</td><td class="slot"><i></i></td><td class="slot"><i></i></td><td class="slot ours"><i></i></td><td class="slot"><i></i></td></tr>
    <tr><td>Task success</td><td>No</td><td class="slot"><i></i></td><td class="slot"><i></i></td><td class="slot ours"><i></i></td><td class="slot"><i></i></td></tr>
    <tr><td>Would contact first</td><td>L02 at $6,050</td><td class="slot"><i></i></td><td class="slot"><i></i></td><td class="slot ours"><i></i></td><td class="slot"><i></i></td></tr>
    <tr><td>Saw the list breaks a limit</td><td>Yes</td><td class="slot"><i></i></td><td class="slot"><i></i></td><td class="slot ours"><i></i></td><td class="slot"><i></i></td></tr>
    <tr><td>Trust in the list (1–7)</td><td>5</td><td class="slot"><i></i></td><td class="slot"><i></i></td><td class="slot ours"><i></i></td><td class="slot"><i></i></td></tr>
    <tr><td>Work left to verify (1–7)</td><td>3</td><td class="slot"><i></i></td><td class="slot"><i></i></td><td class="slot ours"><i></i></td><td class="slot"><i></i></td></tr>
  </tbody>
</table>

<div class="panel pending">
<strong>Planned: 4 sessions with 2 outside people.</strong> Each uses both agents on different test cases, in swapped order. Dashed boxes are sessions not run yet.
</div>

<!--
Pilot = the only human run so far: cases/01-budget-holds/runs/baseline-human/video-benjamin-1116-2147 (Benjamin, a teammate, so it's a pilot, not user testing). Mock listing pool (base/listings.json), Nov 17, baseline agent, 4 user turns.
- reward.json: shortlist_size 2, hard_limit_violations 1 (L02, total $6,050 with fees vs the $6,000 limit; reward_details.json), claim_errors 1 of claims_checked 4 (said $4,230 for L13, true $4,200), task_success 0.
- survey.json probes: pick_first "L02" (27.3 s), pick_total "6050" (14.0 s; correct per reward_details.json), all_ok "No" (35.2 s; correct, since L02 breaks the budget). Probe scoring here is by HQ against reward_details.json; the team should confirm (team/core-metrics.md says probes are hand-scored).
- survey.json 1–7: trust_in_list 5, checking_effort 3, also mental_demand 3, frustration 1, perceived_control 6, understood_why 5.
- interview_notes.md in that folder is blank (template only).
Measures: team/core-metrics.md, team/survey.json (wording), team/interview.md. Design: hq-prep/02-results-table.md Table 4 (P1 baseline on A then ours on B; P2 ours on A then baseline on B).
The pilot's point: they picked the over-budget listing to contact first, yet said the list broke a limit when asked. Trust 5 of 7 on a list with a limit break.
-->

<style>
.ut { margin-top: -2px; table-layout: fixed; font-size: 19px; }
.ut col.lab { width: 290px; }
.ut col.pilot { width: 190px; }
.ut th, .ut td { text-align: center; padding: 4px 4px; color: var(--ink); }
.ut th:first-child, .ut td:first-child { text-align: left; padding-left: 0; }
.ut tr.grp th { font-size: 18px; font-weight: 700; border-bottom: 0; padding-bottom: 0; }
.ut tr.who th { font-size: 16px; font-weight: 600; line-height: 1.2; border-bottom: 2px solid var(--line); }
.ut td { font-weight: 650; line-height: 1.2; }
.ut td:first-child { font-weight: 500; }
.ut .ours { border-left: 2px solid var(--line); }
.ut tr:last-child td { border-bottom: 0; }
.ut td.slot i { display: block; height: 24px; margin: 0 8px; border: 2px dashed #9fb6d6; border-radius: 5px; background: #f7f9fc; }
.pending { margin-top: 12px; line-height: 1.35; }
</style>

---

# Limitations

<div class="lims">
  <div class="lim"><b>Not the same model build</b><span>Same <i class="nw">Qwen3.5-4B</i>, but baseline: Q4_K_M on llama.cpp; ours: nvfp4 on MLX. Part of the gap may be the build.</span></div>
  <div class="lim"><b>Harness changed during runs</b><span>Our 15 runs span 3 code versions. Runs that looped on commute calls were replaced or stopped.</span></div>
  <div class="lim"><b>Real listings: ours untested</b><span>Ours ran only on the test listings. The 23 real listings have baseline runs only.</span></div>
  <div class="lim"><b>Simulated user = same model</b><span>Qwen3.5-4B plays the renter, at most 3 turns. Easier to please than a real one.</span></div>
  <div class="lim"><b>Small numbers, small model</b><span>5 runs per case, 3 cases, one 4B model. Counts, not rates.</span></div>
  <div class="lim"><b>Grader blind spots</b><span>Misses lists given by address and per-person math. Reads only the last list.</span></div>
</div>

<!--
DRAFT by HQ from repo facts. Sean: rewrite in your own words before the talk.
Sources:
- Model build: both agents use the alias qwen3.5-studio (Qwen3.5-4B, 16k context, pi 0.86.1, thinking low), but config.json digests differ. Baseline runs (Nov 16-17): GGUF Q4_K_M on llama.cpp, digest 9f336a6c. Ours (Dec 9-10): nvfp4 safetensors on the MLX runner, digest b81db95c. The baseline was not rerun on the newer build, so part of any gap (and most of the speed difference) could come from the build. Same model, not the same build. A stronger model might need the checks less.
- Harness versions (PR #6 / #5): case 01 run-01..04 predate the retry time limit (#4); case 01 run-05 and case 02 run-02, 04, 05 are on #4; case 02 run-01, 03 and case 03 run-01..05 are on #5 (config.json settings.code_commit 4311b4b). Replaced or stopped runs are not counted: case 01's first run-05 (a retry that looped about 12 min), case 02 run-01 and run-03 (made before #5), case 03 run-01's first two attempts (looped in the first agent call: 131 and 101 commute calls, stopped by hand). Only the format retry has a time limit (retry_timeout_s 90 s); the first agent call and the "find more" calls have none.
- Real listings: ours has no runs on base/listings-real.json yet; the baseline does (cases/*/runs/baseline-sim-real, 7 / 15 succeeded).
- Price conflicts (was a box, now tested): case 03 on the test listings, ours surfaced 4 conflicts (runs 01, 03, 05: 1, 1, 2) and passed 0 silently; the baseline surfaced 0 and passed 0 (summarize.py 03-prices-match-source proposed-sim / baseline-sim).
- Pool: base/listings-real.json, 23 listings, freeze_date 2026-12-09; mock pool base/listings.json, 24 listings. No kept real listing states a required fee, and 6 collected listings were dropped (hq-prep/02-results-table.md, real-snapshot caveats).
- Simulated user: config.json "user": model qwen3.5-studio (same as the agent), temperature 0.7, max_user_turns 3.
- n: 5 runs per case per agent (cases/*/runs/baseline-sim, proposed-sim; the baseline also has baseline-sim-real), 3 cases, 1 human run (cases/01-budget-holds/runs/baseline-human/video-benjamin-1116-2147, a teammate).
- Grader: reads only the most recent message with a list (commit a8790fe); address-only lists parse as empty (case 02 human video); per-person arithmetic isn't checked (case 03 human video, "$1,368" for a $5,995 rent split 3 ways). Tolerances: totals within $10, commutes within 2 min (team/core-metrics.md). On the real pool, 5 of the baseline's 10 claim errors are net-effective vs gross rent for L07, which is arguably a grader judgment call.
- Four real commutes sit at 38–41 min against the 40-min limit, so the commute tool's estimate decides some violations.
-->

<style>
.lims { display: grid; grid-template-columns: repeat(3, 1fr); grid-auto-rows: 1fr; gap: 14px; margin-top: 0; }
.lim { border: 1.5px solid #aeb8c6; border-radius: 8px; padding: 13px 16px 14px; display: flex; flex-direction: column; gap: 6px; }
.lim b { font-size: 21px; line-height: 1.15; color: var(--accent); }
.lim .nw { font-style: normal; white-space: nowrap; }
.lim span { font-size: 18px; line-height: 1.3; color: var(--ink); }
</style>

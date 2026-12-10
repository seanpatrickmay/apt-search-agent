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

<p>5 runs per test case on 23 real NYC listings, with a simulated user.</p>

<table class="cmp">
  <colgroup><col class="lab"><col span="8"></colgroup>
  <thead>
    <tr class="case"><th rowspan="2" class="runs">Runs that…</th><th colspan="2">01 Number limits</th><th colspan="2">02 Must-haves</th><th colspan="2">03 Prices</th><th colspan="2" class="all">All 15 runs</th></tr>
    <tr class="who"><th>Baseline</th><th>Ours</th><th>Baseline</th><th>Ours</th><th>Baseline</th><th>Ours</th><th class="all">Baseline</th><th>Ours</th></tr>
  </thead>
  <tbody>
    <tr><td>shortlisted a listing that breaks a limit</td><td>2 / 5</td><td class="slot"><i></i></td><td>0 / 5</td><td class="slot"><i></i></td><td>0 / 5</td><td class="slot"><i></i></td><td class="all">2 / 15</td><td class="slot"><i></i></td></tr>
    <tr><td>showed an unknown <span style="white-space:nowrap">must-have</span> as a match</td><td>0 / 5</td><td class="slot"><i></i></td><td>1 / 5</td><td class="slot"><i></i></td><td>0 / 5</td><td class="slot"><i></i></td><td class="all">1 / 15</td><td class="slot"><i></i></td></tr>
    <tr><td>stated a wrong total or commute</td><td>2 / 5</td><td class="slot"><i></i></td><td>4 / 5</td><td class="slot"><i></i></td><td>1 / 5</td><td class="slot"><i></i></td><td class="all">7 / 15</td><td class="slot"><i></i></td></tr>
    <tr class="win"><td>succeeded at the task</td><td>2 / 5</td><td class="slot"><i></i></td><td>1 / 5</td><td class="slot"><i></i></td><td>4 / 5</td><td class="slot"><i></i></td><td class="all">7 / 15</td><td class="slot"><i></i></td></tr>
  </tbody>
</table>

<div class="panel pending">
<strong>Our agent: runs pending.</strong> The dashed boxes fill in when its 15 runs finish: same listings, model, tools and simulated user.
</div>

<!--
Source (baseline, real pool): cases/*/runs/baseline-sim-real/run-01..05/reward.json in the proposed-agent worktree (apt-search-test-cases-hq-cs4973-build-proposed-agent-ru-8b56, not committed yet). Reproduce: python3 summarize.py <case> baseline-sim-real. Pool: base/listings-real.json (23 listings, freeze_date 2026-12-09). Summary table: hq-prep/02-results-table.md, section "Baseline on the real-listings snapshot".
Metric definitions: team/core-metrics.md; a run "shows" a breakdown when the metric is > 0 (summarize.py). Task success = non-empty shortlist, 0 hard-limit violations, 0 unknowns shown as matches, 0 claim errors.
Detail if asked: case 01's limit breaks were 8 listings, all commutes over 40 min (runs 01 and 02). Wrong claims overall: 10 of 112 checked. 5 of the 10 are L07 quoted at its net-effective $5,662 where the grader uses the gross $5,995.
Mock pool for reference (slide 7, hq-prep/02-results-table.md Table 1): baseline task success 2 / 15, limit-breaking runs 5 / 15, wrong-claim runs 11 / 15.
Our agent: no cases/*/runs/proposed-* folders exist yet. Fill the "Ours" cells from python3 summarize.py <case> proposed-sim-real (or whatever group name the runs use).
-->

<style>
.cmp { margin-top: 4px; table-layout: fixed; font-size: 20px; }
.cmp col.lab { width: 250px; }
.cmp th, .cmp td { text-align: center; padding: 5px 4px; color: var(--ink); }
.cmp th.runs { vertical-align: bottom; font-size: 18px; font-weight: 700; border-bottom: 2px solid var(--line); }
.cmp th:first-child, .cmp td:first-child { text-align: left; padding-left: 0; }
.cmp tr.case th { font-size: 17px; white-space: nowrap; font-weight: 700; border-bottom: 0; padding-bottom: 0; }
.cmp tr.who th { font-size: 16px; font-weight: 600; border-bottom: 2px solid var(--line); }
.cmp td:first-child { font-size: 18px; line-height: 1.25; }
.cmp td { font-weight: 650; font-variant-numeric: tabular-nums; }
.cmp .all { border-left: 2px solid var(--line); }
.cmp tr.win td { border-bottom: 0; }
.cmp td.slot i { display: block; height: 28px; margin: 0 6px; border: 2px dashed #9fb6d6; border-radius: 5px; background: #f7f9fc; }
.pending { margin-top: 16px; line-height: 1.35; }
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
  <div class="lim"><b>One small model</b><span>Both agents run <i class="nw">Qwen3.5-4B</i> locally. A stronger model might need the checks less.</span></div>
  <div class="lim"><b>23 real listings</b><span>One frozen snapshot. None of them states a required fee, so the fee trap never fires.</span></div>
  <div class="lim"><b>Simulated user = same model</b><span>Qwen3.5-4B plays the renter, at most 3 turns. Easier to please than a real one.</span></div>
  <div class="lim"><b>Small numbers</b><span>5 runs per case, 3 cases, one pilot with a teammate. Counts, not rates.</span></div>
  <div class="lim"><b>Grader blind spots</b><span>Misses lists given by address and per-person math. Reads only the last list.</span></div>
  <div class="lim"><b>Price conflicts untested</b><span>No case-03 run shortlisted a listing with two prices, so that check never ran.</span></div>
</div>

<!--
DRAFT by HQ from repo facts. Sean: rewrite in your own words before the talk.
Sources:
- Model: config.json in every run (qwen3.5:4b Q4_K_M via Ollama, thinking low, 16k context); same model for baseline and ours (agents/proposed/harness.json, slide 10).
- Pool: base/listings-real.json, 23 listings, freeze_date 2026-12-09; mock pool base/listings.json, 24 listings. No kept real listing states a required fee, and 6 collected listings were dropped (hq-prep/02-results-table.md, real-snapshot caveats).
- Simulated user: config.json "user": model qwen3.5-studio (same as the agent), temperature 0.7, max_user_turns 3.
- n: 5 runs per case per pool (cases/*/runs/baseline-sim, baseline-sim-real), 3 cases, 1 human run (cases/01-budget-holds/runs/baseline-human/video-benjamin-1116-2147, a teammate).
- Grader: reads only the most recent message with a list (commit a8790fe); address-only lists parse as empty (case 02 human video); per-person arithmetic isn't checked (case 03 human video, "$1,368" for a $5,995 rent split 3 ways). Tolerances: totals within $10, commutes within 2 min (team/core-metrics.md). On the real pool, 5 of the baseline's 10 claim errors are net-effective vs gross rent for L07, which is arguably a grader judgment call.
- Price conflicts: conflicts_surfaced and conflicts_passed_silently are 0 in all case-03 runs on both pools (summarize.py 03-prices-match-source baseline-sim / baseline-sim-real).
- Four real commutes sit at 38–41 min against the 40-min limit, so the commute tool's estimate decides some violations.
-->

<style>
.lims { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; margin-top: 4px; }
.lim { border: 1.5px solid #aeb8c6; border-radius: 8px; padding: 16px 18px 18px; display: flex; flex-direction: column; gap: 8px; min-height: 178px; }
.lim b { font-size: 22px; line-height: 1.2; color: var(--accent); }
.lim .nw { font-style: normal; white-space: nowrap; }
.lim span { font-size: 19px; line-height: 1.35; color: var(--ink); }
</style>

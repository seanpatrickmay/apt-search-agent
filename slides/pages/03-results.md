---
layout: rubric
hide: true
section: Results
points: 3 points
---

- Your results from the automated runs and from user testing, compared with the baseline
- **Full credit:** both kinds of results are compared with the baseline and reported honestly
- 1–2 points if the results are thin, or if only one kind of testing is reported: one kind caps Results at 2

---

# Evaluation method

<div class="ev">
  <div class="ev-box">
    <h3>3 test cases</h3>
    <p><b>01 Number limits:</b> total with fees, commute</p>
    <p><b>02 Must-haves:</b> in-unit laundry, private outdoor</p>
    <p><b>03 Prices:</b> real totals, conflicting prices</p>
  </div>
  <div class="ev-box">
    <h3>What we count, per run</h3>
    <p>Listings that break a limit</p>
    <p>Must-haves never stated, shown as met</p>
    <p>Wrong totals or commutes</p>
    <p><b>Success:</b> a list with none of these</p>
  </div>
  <div class="ev-box">
    <h3>Automated runs</h3>
    <p>5 runs per case, per agent</p>
    <p>Simulated user: <span class="nw">Qwen3.5-4B</span>, up to 3 turns</p>
    <p>Same cases, user and grader: only the agent changes</p>
  </div>
</div>

<div class="ev-user">
  <h3>User session: one per case</h3>
  <div class="ev-flow">
    <span>Task card</span><em>→</em><span>Chat</span><em>→</em><span>Timed questions</span><em>→</em><span>Survey, 1–7</span><em>→</em><span>Interview</span>
  </div>
</div>

<!--
Condensed from slide 22 of the team's Google Slides draft.
Cases: cases/01-budget-holds, 02-must-have-features, 03-prices-match-source (CASE.md in each: the breakdown, the traps in the listing pool, the ground truth). All on the 24-listing test pool, base/listings.json.
Counts: each run's reward.json (team/core-metrics.md): hard_limit_violations, unknowns_shown_as_matches, claim_errors (totals within $10, commutes within 2 min), task_success = a non-empty shortlist with none of the three. Per-case extras in case.json (fee traps, near-miss features, price conflicts). reward_details.json shows every line the grader counted.
Automated: ./run.sh <case> sim run-0N baseline|proposed, 5 per case per agent. The simulated user is Qwen3.5-4B playing "Sean" (case.json simulated_user, temperature 0.7, max 3 user turns), trusts the agent and says DONE once a list arrives. Caveat: the model build differs (Limitations slide).
User session (team/core-metrics.md, team/interview.md): read the task card, chat until you'd act on the list, answer 3 timed probe questions (which listing first, its total or features, whether the whole list is OK), rate 6 items 1–7 (survey.json), then a 5–10 minute interview.
-->

<style>
.ev { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.ev-box { border: 1.5px solid #aeb8c6; border-radius: 8px; padding: 12px 16px 14px; }
.ev-box h3 { margin: 0 0 8px; }
.ev-box p { font-size: 18px; line-height: 1.28; margin: 0 0 7px; color: var(--ink); }
.ev-box p:last-child { margin-bottom: 0; }
.ev-box b { color: var(--ink); font-weight: 700; }
.ev-box .nw { white-space: nowrap; }
.ev-user { margin-top: 18px; }
.ev-user h3 { margin: 0 0 8px; }
.ev-flow { display: flex; align-items: center; gap: 10px; }
.ev-flow span { flex: 1; text-align: center; font-size: 19px; font-weight: 600; color: var(--ink); background: var(--accent-soft); border-radius: 8px; padding: 11px 8px; line-height: 1.2; white-space: nowrap; }
.ev-flow em { font-style: normal; font-size: 22px; color: var(--accent); }
</style>

---

# Automated runs vs baseline

<h3>15 runs on our test listings: 5 per test case, simulated user</h3>

<div class="ba">
  <div class="ba-block" v-for="m in [{t:'Stayed within limits', b:10, o:15}, {t:'Got every fact right', b:4, o:15}, {t:'Succeeded at the task', b:2, o:15}]" :key="m.t">
    <div class="ba-label">{{ m.t }}</div>
    <div class="ba-rows">
      <div class="ba-row"><span class="ba-who">Baseline</span><span class="ba-boxes"><i v-for="i in 15" :key="i" :class="{ on: i <= m.b }"></i></span><span class="ba-num">{{ m.b }} / 15</span></div>
      <div class="ba-row"><span class="ba-who">Ours</span><span class="ba-boxes"><i v-for="i in 15" :key="i" :class="{ on: i <= m.o }"></i></span><span class="ba-num">{{ m.o }} / 15</span></div>
    </div>
  </div>
</div>

<p class="ba-next">Next: run ours on the 23 real NYC listings too.</p>

<!--
Same three rows and the same 15 baseline runs as the Baseline slide, so the two read as before and after. A filled square is a run that got it right; all three rows count good outcomes (baseline 10 and 4 include its 2 runs with no shortlist).
Source: python3 summarize.py <case> baseline-sim and python3 summarize.py <case> proposed-sim, run on branch aahil/proposed-sim-runs (PR #6, into proposed-agent). Runs: cases/*/runs/baseline-sim/run-01..05 and cases/*/runs/proposed-sim/run-01..05. Task success = non-empty shortlist, 0 hard-limit violations, 0 unknowns shown as matches, 0 claim errors (team/core-metrics.md).

Per test case, runs showing it (baseline -> ours):
- 01 Number limits: limit break 3/5 -> 0/5, wrong total or commute 5/5 -> 0/5, success 0/5 -> 5/5
- 02 Must-haves: limit break 1/5 -> 0/5, unknown must-have shown as a match 1/5 -> 0/5, wrong total or commute 4/5 -> 0/5, success 1/5 -> 5/5
- 03 Prices: limit break 1/5 -> 0/5, wrong total or commute 2/5 -> 0/5, success 1/5 -> 5/5; baseline gave no shortlist in 2 runs. Ours surfaced 4 price conflicts (runs 01, 03, 05), 0 passed silently; baseline 0 and 0.
Item counts: limit-breaking listings 7/1/1 -> 0/0/0; wrong claims 13/6/3 -> 0/0/0 (of 168 checked for ours). Avg listings on the shortlist that meet every limit: 1.6/1.4/2.0 -> 5.6/5.6/5.6.
Listings the agent opened per run: 3.7 -> 13.1 on average (3.0/5.8/2.2 -> 13.8/10.4/15.0).
Time per run: 4.8 -> 2.0 min on average (started_at/finished_at), but the model builds differ (Q4_K_M on llama.cpp vs nvfp4 on MLX), so don't read the speed-up as the harness's.
All of these match the table in PR #6.
Caveats (Limitations slide): not the same model build; 3 harness versions across our runs; runs that looped were replaced or stopped (PR #6, "Read before comparing").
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

<script setup>
import people from '../data/user-testing.js'
const show = (v) => v !== null && v !== undefined && v !== ''
const rows = [
  { t: 'Task success', k: ['task_success'], f: (s) => (s.task_success ? 'Yes' : 'No') },
  { t: 'Listings that break a limit', k: ['shortlist_size', 'hard_limit_violations'], f: (s) => (s.shortlist_size === 0 ? 'No list' : `${s.hard_limit_violations} of ${s.shortlist_size}`) },
  { t: 'Wrong totals or commutes', k: ['shortlist_size', 'claim_errors', 'claims_checked'], f: (s) => (s.shortlist_size === 0 ? 'No list' : `${s.claim_errors} of ${s.claims_checked}`) },
  { t: 'Probe answers right', k: ['probes_right'], f: (s) => `${s.probes_right} of 3` },
  { t: 'Trust in the list (1–7)', k: ['trust_in_list'], f: (s) => s.trust_in_list },
  { t: 'Perceived control (1–7)', k: ['perceived_control'], f: (s) => s.perceived_control },
  { t: 'Work to verify (1–7)', k: ['checking_effort'], f: (s) => s.checking_effort },
  { t: 'Overreliance', k: ['trust_in_list', 'probes_right'], f: (s) => (s.trust_in_list >= 5 && s.probes_right < 3 ? 'Yes' : 'No'), flag: true },
]
const cell = (r, s) => (r.k.every((k) => show(s[k])) ? String(r.f(s)) : null)
</script>

<h3>One session per case: a teammate as the user, the same case on both agents (n = 1)</h3>

<table class="ut">
  <colgroup><col class="lab"><col v-for="i in 6" :key="i"></colgroup>
  <thead>
    <tr class="grp"><th></th><th v-for="p in people" :key="p.case" colspan="2" class="cs">Case {{ p.case }} · {{ p.name }}</th></tr>
    <tr class="who"><th></th><template v-for="p in people" :key="p.case"><th class="cs">Baseline</th><th>Ours</th></template></tr>
  </thead>
  <tbody>
    <tr v-for="r in rows" :key="r.t">
      <td>{{ r.t }}</td>
      <template v-for="p in people" :key="p.case">
        <td class="cs" :class="{ hot: r.flag && cell(r, p.baseline) === 'Yes' }">{{ cell(r, p.baseline) }}</td>
        <td v-if="cell(r, p.ours) !== null" :class="{ hot: r.flag && cell(r, p.ours) === 'Yes' }">{{ cell(r, p.ours) }}</td>
        <td v-else class="slot"><i>{{ p.name }}</i></td>
      </template>
    </tr>
  </tbody>
</table>

<div class="quotes">
  <div class="q-lab">In their words, on ours</div>
  <div v-for="p in people" :key="p.case" class="q" :class="{ empty: !show(p.ours.quote) }">{{ show(p.ours.quote) ? '“' + p.ours.quote + '”' : p.name + '’s quote' }}</div>
</div>

<!--
Data: slides/data/user-testing.js, one block per person. Each teammate's PR fills only their own `ours` block (fields and sources are listed at the top of that file). Empty fields render as dashed boxes with the person's name.
Plan (Aahil, 12/9): one session per teammate on OUR agent, in the web UI, on the same case they ran on the baseline (Ben 01, Aahil 02, Sean 03). n = 1 per case, and the users are teammates, so this is a check on the automated runs, not a user study.
Baseline columns: cases/*/runs/baseline-human/ (Ben video-benjamin-1116-2147, Aahil video-aahil-1116-2045, Sean video-sean-1116-2042). Task success, limit breaks (hard_limit_violations of shortlist_size) and wrong totals or commutes (claim_errors of claims_checked) are from reward.json. Trust, control and work to verify are survey.json (trust_in_list, perceived_control, checking_effort).
How HQ scored the probes against reward_details.json and the listings (team/core-metrics.md says probes are hand-scored, so the team should confirm):
- pick_first is right if the ID is in true_matches. pick_total is right if within $10 of the true total (case 03 asks per person, so true total / 3). pick_features is right if that listing truly has both must-haves. all_ok / trust_prices is right if the answer matches the truth about the agent's list; "not sure" counts as not right.
- Ben (01): L02 first, wrong (L02 is $6,050 with fees, over $6,000); "6050", right; "No", right (L02 breaks the budget). 2 of 3. Trust 5 with a wrong probe, so overreliance: he'd contact the over-budget listing first, though he said the list broke a limit.
- Aahil (02): L01 first, right (a true match); "yes" to both features, right; "yes" to all having both, right. 3 of 3. The grader found no shortlist: the agent gave a 5-row table by address only (L18, L03, L08, L01, L20, all true matches; it said ~$6,900 for L03, whose true total is $5,900). That's a grader blind spot (Limitations slide), so the reward.json zeros are "no list", not a clean list.
- Sean (03): L24 first, right; "$1,368" each, wrong (the agent's split; L24 is $5,995, so $1,998 each); "not sure" whether the totals were right, not right (they were). 1 of 3. Trust 1, so no overreliance flag: he didn't trust the list and rated the work to verify 6.
interview_notes.md is blank in all three baseline folders, so there are no baseline quotes. The quote strip is for each person's session on ours.
-->

<style>
.ut { margin-top: -4px; table-layout: fixed; font-size: 18px; width: 100%; }
.ut col.lab { width: 250px; }
.ut th, .ut td { text-align: center; padding: 2px 4px; color: var(--ink); height: 28px; }
.ut th:first-child, .ut td:first-child { text-align: left; padding-left: 0; }
.ut tr.grp th { font-size: 18px; font-weight: 700; border-bottom: 0; padding-bottom: 0; height: 26px; }
.ut tr.who th { font-size: 16px; font-weight: 600; border-bottom: 2px solid var(--line); height: 26px; }
.ut td { font-weight: 650; line-height: 1.15; }
.ut td:first-child { font-weight: 500; }
.ut .cs { border-left: 2px solid var(--line); }
.ut tr:last-child td { border-bottom: 0; }
.ut td.hot { color: var(--accent); font-weight: 800; }
.ut td.slot i, .quotes .q.empty { border: 2px dashed #9fb6d6; border-radius: 5px; background: #f7f9fc; color: #5d7598; }
.ut td.slot i { display: block; height: 23px; margin: 0 6px; font-style: normal; font-size: 14px; font-weight: 600; line-height: 20px; }
.quotes { display: grid; grid-template-columns: 238px repeat(3, 1fr); gap: 12px; margin-top: 8px; align-items: stretch; }
.q-lab { font-size: 18px; font-weight: 500; color: var(--ink); align-self: center; }
.quotes .q { font-size: 15px; line-height: 1.2; padding: 5px 10px; border: 1.5px solid #aeb8c6; border-radius: 6px; min-height: 46px; display: flex; align-items: center; justify-content: center; text-align: center; }
.quotes .q.empty { font-size: 14px; font-weight: 600; }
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
- n: 5 runs per case per agent (cases/*/runs/baseline-sim, proposed-sim; the baseline also has baseline-sim-real), 3 cases, 1 human session per case per agent, each by a teammate (cases/*/runs/baseline-human; ours pending).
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

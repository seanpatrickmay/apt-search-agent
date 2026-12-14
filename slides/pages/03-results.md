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
    <p>Pools: 24 test, 100 real NYC listings</p>
    <p>Same build, user, grader: only the agent changes</p>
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
Automated: ./run.sh <case> sim run-0N baseline|proposed, 5 per case per agent. The simulated user is Qwen3.5-4B playing "Sean" (case.json simulated_user, temperature 0.7, max 3 user turns), trusts the agent and says DONE once a list arrives. Both agents and the simulated user run the same build: Qwen3.5-4B nvfp4 on Ollama MLX (digest b81db95c9a08).
Pools: the 24-listing test pool (base/listings.json) and a 100-listing real NYC snapshot (base/listings-real-100.json, frozen 2026-12-11).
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

<h3>15 runs per agent on each pool: 5 per test case, simulated user, same model build</h3>

<div class="ba">
  <div class="ba-pool" v-for="pool in [
    {name:'Our test listings', sub:'24 listings, traps planted', m:[{t:'Stayed within limits', b:10, o:15}, {t:'Got every fact right', b:6, o:15}, {t:'Succeeded at the task', b:4, o:15}]},
    {name:'Real NYC listings', sub:'100 listings, Dec 11', m:[{t:'Stayed within limits', b:11, o:15}, {t:'Got every fact right', b:8, o:14}, {t:'Succeeded at the task', b:7, o:14}]}
  ]" :key="pool.name">
    <div class="ba-pool-h">{{ pool.name }} <span>· {{ pool.sub }}</span></div>
    <div class="ba-block" v-for="m in pool.m" :key="m.t">
      <div class="ba-label">{{ m.t }}</div>
      <div class="ba-row"><span class="ba-who">Baseline</span><span class="ba-boxes"><i v-for="i in 15" :key="i" :class="{ on: i <= m.b }"></i></span><span class="ba-num">{{ m.b }}</span></div>
      <div class="ba-row"><span class="ba-who">Ours</span><span class="ba-boxes"><i v-for="i in 15" :key="i" :class="{ on: i <= m.o }"></i></span><span class="ba-num">{{ m.o }}</span></div>
    </div>
  </div>
</div>

<p class="ba-next">Ours never shortlisted a listing that breaks a limit, on either pool (0 of 30 runs)</p>

<!--
Both agents and the simulated user run the same build: Qwen3.5-4B nvfp4 on Ollama MLX (qwen3.5-studio, digest b81db95c9a08, 16k context, pi 0.86.1, thinking low). Same cases, simulated user and grader; only the agent changes. Numbers are runs out of 15. A filled square is a run that got it right, and all three rows need a non-empty shortlist (same definitions as the Baseline slide). Task success = non-empty shortlist, 0 hard-limit violations, 0 unknowns shown as matches, 0 claim errors (team/core-metrics.md).

LEFT: test listings (base/listings.json, 24). Baseline = cases/*/runs/baseline-sim-mlx (branch hq/cs4973-rerun-the-15-baseline-s-bc6d, 35dc743). Ours = cases/*/runs/proposed-sim (PR #6). Left baseline = the Baseline slide.
Per test case, runs showing it (baseline -> ours):
- 01 Number limits: limit break 3/5 -> 0/5, wrong total or commute 3/5 -> 0/5, success 1/5 -> 5/5 (fee traps 3/5 -> 0/5)
- 02 Must-haves: limit break 1/5 -> 0/5, unknown must-have shown as a match 0/5 -> 0/5, wrong total or commute 2/5 -> 0/5, success 2/5 -> 5/5
- 03 Prices: limit break 0/5 -> 0/5, wrong total or commute 3/5 -> 0/5, success 1/5 -> 5/5; baseline gave no shortlist in 1 run. Ours surfaced 4 price conflicts and passed 0 silently; baseline surfaced 2 and passed 1 silently.
Item counts: limit-breaking listings 6 of 54 -> 0 of 84; wrong claims 17 of 70 (24%) -> 0 of 168. Listings opened per run 5.6 -> 13.1. Time per run 2.3 -> 2.0 min.
November baseline (baseline-sim, Q4_K_M on llama.cpp): success 2 of 15. Moving it to our build gave 4 of 15, so the gap is the agent, not the build.

RIGHT: 100 real NYC listings (base/listings-real-100.json, frozen 2026-12-11: 23 from the Dec 9 snapshot + 77 public Craigslist / Corcoran / Equity / UDR pages, contact details stripped; transit commutes from Transitous to Bryant Park). True matches: case 01 35, case 02 16, case 03 67. Runs: cases/*/runs/baseline-real100 and proposed-real100 (branch real-100, pushed as 4e51220; answer key base/real-snapshot/answer-key-100.md).
Per test case, success (baseline -> ours): 01 1/5 -> 4/5, 02 2/5 -> 5/5, 03 4/5 -> 5/5.
Runs with a limit break 3/15 -> 0/15; unknown must-have shown as met 1/15 -> 0/15; wrong total or commute 7/15 -> 1/15. Shortlisted listings that are true matches 66 of 71 (93%) -> 82 of 82. Wrong claims 22 of 109 (20%) -> 1 of 161.
Ours' one miss (01/run-03): every shortlist row was right, but a prose line put the $6,000 budget next to L10 after the harness redacted the wrong figure, and the grader read it as a price claim.
Cost: ours opened 25.3 pages per run vs 5.4 and took 15.1 min vs 1.7 min (Limitations slide). The baseline never opened a page in 4 of 15 runs.
Traps it caught on real pages: L12 (375 Bushwick Ave, $5,995 post vs $6,500 gross) and L34 ($7,500 vs a $7,600 cross-post) went to near misses; L72's outdoor space isn't stated, so it was blocked.
-->

<style>
.ba { display: grid; grid-template-columns: 1fr 1fr; column-gap: 36px; margin-top: 6px; }
.ba-pool-h { font-size: 22px; font-weight: 700; color: var(--ink); padding-bottom: 6px; border-bottom: 2px solid var(--line); margin-bottom: 4px; white-space: nowrap; }
.ba-pool-h span { font-weight: 500; font-size: 18px; color: var(--muted); }
.ba-block { padding: 7px 0 6px; border-top: 1.5px solid var(--line); }
.ba-pool-h + .ba-block { border-top: 0; }
.ba-label { font-size: 19px; font-weight: 650; color: var(--ink); line-height: 1.2; margin-bottom: 3px; }
.ba-row { display: grid; grid-template-columns: 82px auto 1fr; align-items: center; column-gap: 12px; height: 28px; }
.ba-who { font-size: 18px; color: var(--ink); }
.ba-boxes { display: flex; gap: 3px; }
.ba-boxes i { width: 16px; height: 18px; border-radius: 3px; background: var(--accent-soft); box-shadow: inset 0 0 0 1px #c3d2e8; }
.ba-boxes i.on { background: var(--accent); box-shadow: none; }
.ba-num { font-size: 24px; font-weight: 750; color: var(--accent); font-variant-numeric: tabular-nums; white-space: nowrap; }
.ba-next { font-size: 20px; margin-top: 10px; }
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
Ours, Aahil (02), cases/02-must-have-features/runs/proposed-web/aahil-3 (web UI, proposed, 24-listing test pool): reported as graded. reward.json grades only the last message with a list, so it shows 3 listings (L03, L18, L08, all true matches), 0 limit breaks, 0 of 6 claim errors, task success. Turn 1 was an 8-row list: L06, L03, L18, L08, L01, L20, L13, L17, the UI showed "Verified Shortlist 8", and gate_log.jsonl round 0 passed all 8. Those are 8 of the 8 true matches. Then Aahil wrote "only want options with 30 mins", the commute limit recomputed every listing on file, and 5 true matches (L06, L01, L20, L13, L17) moved to Near Misses with the reason (over 30 min). So 3 is the right answer to the new limit; the grader just doesn't count commute as a case 02 limit (matches_found 3 of 8). Probes: L03 first, right; "yes" to both features, right; "yes" to all having both, right. 3 of 3. Trust 5 with all probes right, so no overreliance flag.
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
  <div class="lim"><b>Ours is slower</b><span>On the real listings: 15 min per run vs 1.7 for the baseline. It opens about 25 pages, not 5.</span></div>
  <div class="lim"><b>Harness changed during runs</b><span>Our 15 test-listing runs span 3 code versions. Runs that looped were replaced or stopped.</span></div>
  <div class="lim"><b>One real snapshot, our answer key</b><span>100 listings frozen Dec 11. We tagged the traps; one transit tool sets the commutes.</span></div>
  <div class="lim"><b>Simulated user = same model</b><span>Qwen3.5-4B plays the renter, at most 3 turns. Easier to please than a real one.</span></div>
  <div class="lim"><b>Small numbers, small model</b><span>5 runs per case, 3 cases, 2 pools, one 4B model. Counts, not rates.</span></div>
  <div class="lim"><b>Grader blind spots</b><span>Misses lists given by address and per-person math. Reads only the last list.</span></div>
</div>

<div class="pilot"><b>User testing is a teammate pilot, not an A/B study.</b> One teammate per case (n=1), on the same case for both agents, baseline first. No outside participants, no counterbalancing.</div>

<!--
DRAFT by HQ from repo facts. Sean: rewrite in your own words before the talk.
Resolved since the last draft (removed): "Not the same model build" (the baseline was rerun on our exact build as baseline-sim-mlx: Qwen3.5-4B nvfp4 on MLX, digest b81db95c9a08; success 2 -> 4 of 15, ours 15 of 15) and "Real listings: ours untested" (both agents ran 15 times on 100 real NYC listings: baseline 7 of 15, ours 14 of 15).
Sources:
- Speed (hq-prep/real-100-results.md, real-100 worktree): mean wall clock 15.1 min per run for ours vs 1.7 for the baseline on the 100-listing pool; pages opened 25.3 vs 5.4 per run (up to 64-65 in long runs), on a shared 16 GB Mac mini at 16k context. On the 24 test listings the two are close (2.0 vs 2.3 min). Paging or narrower search filters would cut it.
- Harness versions (PR #6 / #5): case 01 run-01..04 predate the retry time limit (#4); case 01 run-05 and case 02 run-02, 04, 05 are on #4; case 02 run-01, 03 and case 03 run-01..05 are on #5 (config.json settings.code_commit 4311b4b). Replaced or stopped runs are not counted: case 01's first run-05 (a retry that looped about 12 min), case 02 run-01 and run-03 (made before #5), case 03 run-01's first two attempts (looped in the first agent call: 131 and 101 commute calls, stopped by hand). Only the format retry has a time limit (retry_timeout_s 90 s); the first agent call and the "find more" calls have none. All 15 real-pool runs of ours are on one version (67a32fc plus the pool switch in the Dockerfile).
- Real snapshot: base/listings-real-100.json, frozen 2026-12-11 (23 from the Dec 9 pool + 77 public Craigslist / Corcoran / Equity / UDR pages). Trap tags and the answer key (base/real-snapshot/answer-key-100.md) are ours; commutes come from Transitous (departing Wed 2026-12-16 08:30 to Bryant Park), and listings near 40 min turn on that estimate. Net-effective vs gross rent (e.g. $5,662 vs $5,995) is a grader judgment call.
- Simulated user: config.json "user": model qwen3.5-studio (same as the agent), temperature 0.7, max_user_turns 3.
- n: 5 runs per case per agent per pool (baseline-sim-mlx / proposed-sim on the test pool, baseline-real100 / proposed-real100 on the real pool), 3 cases, 1 human session per case per agent, each by a teammate (cases/*/runs/baseline-human; ours pending, web mode writes proposed-web). That is a pilot check, not the counterbalanced A/B study with outside participants: n=1 per case, each teammate on the same case for both agents, always baseline first (Nov 16) and ours second. Say so if asked. A stronger model might need the checks less.
- Grader: reads only the most recent message with a list (commit a8790fe); address-only lists parse as empty (case 02 human video); per-person arithmetic isn't checked (case 03 human video, "$1,368" for a $5,995 rent split 3 ways). Tolerances: totals within $10, commutes within 2 min (team/core-metrics.md). It also reads any $ figure next to a listing ID as a claim: ours' one real-pool miss (01/run-03) was the $6,000 budget written next to L10 in a prose line.
-->

<style>
.lims { display: grid; grid-template-columns: repeat(3, 1fr); grid-auto-rows: 1fr; gap: 10px; margin-top: -8px; }
.lim { border: 1.5px solid #aeb8c6; border-radius: 8px; padding: 9px 14px 10px; display: flex; flex-direction: column; gap: 4px; }
.lim b { font-size: 20px; line-height: 1.15; color: var(--accent); }
.lim .nw { font-style: normal; white-space: nowrap; }
.lim span { font-size: 17px; line-height: 1.25; color: var(--ink); }
.pilot { margin-top: 10px; padding: 7px 14px; border-left: 4px solid var(--accent); background: #f1f4f9; font-size: 17px; line-height: 1.25; color: var(--ink); }
.pilot b { color: var(--accent); }
</style>

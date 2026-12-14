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

<div class="ev-cases">
  <div class="ev-cases-tag">3 TEST CASES</div>
  <div class="ev-case">
    <i class="ev-id">01</i>
    <div class="ev-case-txt"><b>Budget &amp; commute</b><span>Total with fees, transit time</span></div>
  </div>
  <div class="ev-case">
    <i class="ev-id">02</i>
    <div class="ev-case-txt"><b>Must-haves</b><span>In-unit laundry, private outdoor</span></div>
  </div>
  <div class="ev-case">
    <i class="ev-id">03</i>
    <div class="ev-case-txt"><b>Prices &amp; fees</b><span>Real totals, conflicting prices</span></div>
  </div>
</div>

<div class="ev-track ev-auto">
  <div class="ev-head">
    <div class="ev-title"><span class="ev-pill">Track 1</span><b>Automated eval</b></div>
    <span class="ev-ctrl">Same Qwen3.5-4B build for both agents · only the agent changes</span>
  </div>
  <div class="ev-grid">
    <div class="ev-col ev-scale">
      <div class="ev-sub">SCALE &amp; POOLS</div>
      <div class="ev-stat"><strong>5 × 3</strong><span>runs × cases<br/><em>per agent, per pool</em></span></div>
      <div class="ev-pools">
        <span><b>24</b> test</span>
        <span><b>100</b> real NYC</span>
      </div>
    </div>
    <div class="ev-col ev-sim">
      <div class="ev-sub">SIMULATED RENTER</div>
      <div class="ev-role role-llm">LLM · Qwen3.5-4B</div>
      <div class="ev-turn"><b>≤ 3 turns</b> per run</div>
      <div class="ev-detail">Plays renter; stops once a shortlist arrives</div>
    </div>
    <div class="ev-col ev-grade">
      <div class="ev-sub">GRADER</div>
      <div class="ev-role role-code">Deterministic Python code</div>
      <ul class="ev-checks">
        <li><i>✓</i><b>0</b> limit breaks</li>
        <li><i>✓</i><b>0</b> unverified must-haves</li>
        <li><i>✓</i><b>0</b> wrong totals or commutes</li>
      </ul>
      <div class="ev-pass">Pass all 3 → <b>Task success</b></div>
    </div>
  </div>
</div>

<div class="ev-track ev-human">
  <div class="ev-head">
    <div class="ev-title"><span class="ev-pill">Track 2</span><b>Human user study</b></div>
    <span class="ev-ctrl">1 external participant per case · same task on both agents</span>
  </div>
  <div class="ev-flow">
    <span>Task card</span><em>→</em>
    <span>Chat</span><em>→</em>
    <span>3 timed probes</span><em>→</em>
    <span>1–7 survey</span><em>→</em>
    <span>Interview</span>
  </div>
</div>

<!--
Condensed from slide 22 of the team's Google Slides draft and redesigned for fast visual scanning.
Cases: cases/01-budget-holds, 02-must-have-features, 03-prices-match-source (CASE.md in each: the breakdown, the traps in the listing pool, the ground truth).
Track 1 (Automated): ./run.sh <case> sim run-0N baseline|proposed, 5 runs per case per agent on each pool (24-listing test pool base/listings.json + 100-listing real NYC snapshot base/listings-real-100.json frozen 2026-12-11).
Simulated renter vs grader: the simulated user is Qwen3.5-4B playing "Sean" (case.json simulated_user, temperature 0.7, max 3 user turns), trusts the agent and says DONE once a list arrives. Both agents and the simulated user run the exact same model build: Qwen3.5-4B nvfp4 on Ollama MLX (digest b81db95c9a08). Grading is NOT an LLM: make_outputs.py is deterministic Python code checking hard_limit_violations, unknowns_shown_as_matches, and claim_errors (totals within $10, commutes within 2 min); task_success = non-empty shortlist with 0 of all three. Per-case extras in case.json; reward_details.json logs every line counted.
Track 2 (Human user study, team/core-metrics.md, team/interview.md): real external participant per case on a teammate's machine; read the task card, chat until you'd act on the list, answer 3 timed probe questions (which listing first, its total or features, whether the whole list is OK), rate 6 items 1–7 (survey.json), then a 5–10 minute interview.
-->

<style>
h1 { margin-bottom: 12px !important; }

.ev-cases {
  display: grid;
  grid-template-columns: auto 1fr 1.15fr 1fr;
  gap: 8px;
  align-items: stretch;
  margin-bottom: 12px;
}
.ev-cases-tag {
  display: flex;
  align-items: center;
  font-size: 11.5px;
  font-weight: 750;
  letter-spacing: 0.08em;
  color: var(--accent);
  background: var(--accent-soft);
  border: 1px solid #c9daf2;
  border-radius: 8px;
  padding: 0 10px;
  white-space: nowrap;
}
.ev-case {
  display: flex;
  align-items: center;
  gap: 9px;
  background: #f8fafc;
  border: 1.5px solid var(--line);
  border-radius: 8px;
  padding: 7px 10px;
}
.ev-id {
  flex: none;
  width: 26px;
  height: 26px;
  border-radius: 6px;
  background: var(--accent);
  color: #fff;
  font-style: normal;
  font-size: 12.5px;
  font-weight: 800;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-variant-numeric: tabular-nums;
}
.ev-case-txt b {
  display: block;
  font-size: 14.5px;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.18;
}
.ev-case-txt span {
  display: block;
  font-size: 12px;
  color: var(--muted);
  line-height: 1.2;
  margin-top: 2px;
  white-space: nowrap;
}

.ev-track {
  background: #fff;
  border: 1.5px solid #c8d2df;
  border-left: 4px solid var(--accent);
  border-radius: 9px;
  padding: 11px 16px 12px;
}
.ev-auto { margin-bottom: 12px; }
.ev-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e4e9f0;
  margin-bottom: 10px;
}
.ev-title {
  display: flex;
  align-items: center;
  gap: 9px;
}
.ev-pill {
  font-size: 11px;
  font-weight: 750;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #fff;
  background: var(--accent);
  border-radius: 999px;
  padding: 3px 9px;
  line-height: 1.2;
}
.ev-title b {
  font-size: 18px;
  font-weight: 750;
  color: var(--ink);
  letter-spacing: -0.01em;
}
.ev-ctrl {
  font-size: 12.5px;
  font-weight: 550;
  color: var(--muted);
  white-space: nowrap;
}

.ev-grid {
  display: grid;
  grid-template-columns: 224px 248px 1fr;
  gap: 0;
  align-items: stretch;
}
.ev-col {
  padding: 0 16px;
  border-left: 1.5px solid #e4e9f0;
  display: flex;
  flex-direction: column;
}
.ev-col:first-child {
  padding-left: 0;
  border-left: 0;
}
.ev-col:last-child {
  padding-right: 0;
}
.ev-sub {
  font-size: 11px;
  font-weight: 750;
  letter-spacing: 0.07em;
  color: var(--muted);
  margin-bottom: 6px;
}
.ev-stat {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 9px;
}
.ev-stat strong {
  font-size: 30px;
  font-weight: 800;
  line-height: 1;
  color: var(--accent);
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.ev-stat span {
  font-size: 13px;
  font-weight: 650;
  line-height: 1.2;
  color: var(--ink);
}
.ev-stat em {
  font-style: normal;
  font-size: 11.5px;
  font-weight: 500;
  color: var(--muted);
}
.ev-pools {
  display: flex;
  flex-direction: row;
  gap: 7px;
  flex-wrap: nowrap;
}
.ev-pools span {
  display: inline-flex;
  align-items: baseline;
  gap: 5px;
  background: var(--accent-soft);
  border: 1px solid #cedcf0;
  border-radius: 6px;
  padding: 4px 9px;
  font-size: 13.5px;
  color: var(--ink);
  white-space: nowrap;
}
.ev-pools b {
  font-size: 15px;
  font-weight: 800;
  color: var(--accent);
  font-variant-numeric: tabular-nums;
}

.ev-role {
  display: inline-flex;
  align-items: center;
  width: fit-content;
  font-size: 12.5px;
  font-weight: 750;
  border-radius: 6px;
  padding: 3px 9px;
  margin-bottom: 8px;
  line-height: 1.25;
}
.role-llm {
  background: #fdf1dc;
  color: #7a4b00;
  border: 1px solid #edd6ad;
}
.role-code {
  background: var(--accent-soft);
  color: var(--accent);
  border: 1px solid #c3d6f0;
}
.ev-turn {
  font-size: 15.5px;
  line-height: 1.25;
  color: var(--ink);
  margin-bottom: 4px;
}
.ev-turn b {
  font-weight: 800;
  color: var(--ink);
}
.ev-detail {
  font-size: 13.5px;
  line-height: 1.35;
  color: var(--muted);
}

.ev-checks {
  list-style: none !important;
  padding: 0 !important;
  margin: 0 0 7px !important;
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.ev-checks li {
  margin: 0 !important;
  padding: 0 !important;
  font-size: 14.5px;
  line-height: 1.25;
  color: var(--ink);
  display: flex;
  align-items: baseline;
  gap: 6px;
}
.ev-checks i {
  font-style: normal;
  font-weight: 800;
  color: #166534;
}
.ev-checks b {
  font-weight: 800;
  color: var(--accent);
  font-variant-numeric: tabular-nums;
}
.ev-pass {
  font-size: 12.5px;
  color: var(--muted);
  padding-top: 5px;
  border-top: 1px dashed #d5dbe3;
}
.ev-pass b {
  color: var(--ink);
  font-weight: 700;
}

.ev-human {
  padding: 10px 16px 11px;
}
.ev-human .ev-head {
  margin-bottom: 9px;
  padding-bottom: 7px;
}
.ev-flow {
  display: flex;
  align-items: center;
  gap: 8px;
}
.ev-flow span {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  font-weight: 650;
  color: var(--ink);
  background: var(--accent-soft);
  border: 1px solid #d2e0f3;
  border-radius: 7px;
  padding: 8px 6px;
  line-height: 1.15;
  white-space: nowrap;
}
.ev-flow em {
  font-style: normal;
  font-size: 17px;
  font-weight: 700;
  color: var(--accent);
}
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
Cost / Q&A caveats:
- Latency on 100 listings: mean wall clock 15.1 min/run for ours vs 1.7 min for baseline (~9x), opening 25.3 vs 5.4 pages/run (up to 64-65 in long runs) on a shared 16 GB Mac mini at 16k context. The baseline never opened a page in 4 of 15 runs. On the 24 test listings the two are close (2.0 vs 2.3 min). Paging or narrower pre-filtering before full-page checks would cut it.
- Small eval & same-model sim: 5 runs/case per agent per pool, 3 cases, one 4B model (counts, not rates; a stronger model might need the checks less). The simulated user is Qwen3.5-4B (same model build, temp 0.7, max 3 turns), so it's easier to please than a real renter.
- Frozen snapshot & deterministic Python grader: base/listings-real-100.json frozen Dec 11 (23 Dec 9 + 77 public Craigslist / Corcoran / Equity / UDR pages), our own trap tags and answer key (base/real-snapshot/answer-key-100.md), Transitous commutes (Wed 2026-12-16 08:30 to Bryant Park). The Python grader reads only the most recent message with a list (commit a8790fe); address-only lists parse as empty; per-person arithmetic isn't checked; tolerances ±$10 total, ±2 min commute.
- Harness versions (if asked): 15 test-pool runs span PR #4/#5/#6 (looped runs were replaced or stopped); all 15 real-pool runs of ours are on one version.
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

# Backup: each breakdown on real listings

<script setup>
// b / o = runs (of 5) that showed the breakdown; null = can't be measured in these runs (n/a)
const bdRows = [
  { layer: 'Model', span: 1, t: 'Rounded rents, guessed fees', c: '03 Prices', b: 1, o: 0 },
  { layer: 'Harness', span: 4, t: '“Under 6k” drifted upward', c: '01 Number limits', b: 2, o: 0 },
  { t: 'Base rent sent as the total', c: '03 Prices', b: 1, o: 0 },
  { t: 'Unverified must‑haves sent', c: '02 Must-haves', b: 1, o: 0 },
  { t: 'Recommended unopened listings', c: '01 Number limits', b: 4, o: 0 },
  { layer: 'Interface', span: 2, t: 'One unit, two prices', c: '03 Prices', b: 1, o: 0 },
  { t: '111 messages, no overview', c: '—', b: null, o: null },
  { layer: 'Governance', span: 1, t: 'Limits quietly relaxed', c: '01 Number limits', b: 2, o: 0 },
]
</script>

<h3>Runs that showed it, out of 5 · each row on the test case built for it · 100 real NYC listings</h3>

<table class="bd">
  <colgroup><col class="ly"><col class="bk"><col class="cs"><col class="nb"><col class="no"></colgroup>
  <thead>
    <tr><th>Layer</th><th>Breakdown</th><th>Test case</th><th class="num">Baseline</th><th class="num ours">Ours</th></tr>
  </thead>
  <tbody>
    <tr v-for="r in bdRows" :key="r.t" :class="{ top: r.layer }">
      <td v-if="r.layer" :rowspan="r.span" class="ly">{{ r.layer }}</td>
      <td class="bk">{{ r.t }}</td>
      <td class="cs">{{ r.c }}</td>
      <td v-for="(v, j) in [r.b, r.o]" :key="j" class="num" :class="j ? 'ours' : 'base'">
        <span v-if="v === null" class="na">n/a</span>
        <template v-else>
          <span class="dots"><i v-for="i in 5" :key="i" :class="{ on: i <= v }"></i></span>
          <b>{{ v }} of 5</b>
        </template>
      </td>
    </tr>
  </tbody>
</table>

<p class="bd-foot">n/a: the simulated runs are chat-only, so the web page that answers this one is tested only with people</p>

<!--
Backup for the slide before (cs4973-breakdown-backup-slide). Same 30 runs as its right half: 100 real NYC listings, branch real-100 (4e51220), cases/<case>/runs/baseline-real100/run-01..05 and proposed-real100/run-01..05, answer key base/real-snapshot/answer-key-100.md. Same model build, simulated user and grader for both agents.
A filled square is a run that showed the breakdown (so fewer is better, unlike the slide before). Each row is judged on the 5 runs of the test case whose CASE.md targets it; the 15-run counts are given below so nobody thinks we picked the case. All counts come from each run's reward.json / reward_details.json (the grader's shortlist = the final list in the reply) plus tool_calls for what was opened.
- Rounded rents, guessed fees (case 03, prices): a shortlisted monthly total more than $10 off the true total (a claim_error on a $ total). Baseline 1: run-01 (L86 said $5,000, true $5,300; L93 said $3,750, true $3,800 with the $50 gas fee). Ours 0. All 15 runs: baseline 7 (case 01 runs 01, 02, 04: L95 $4,499 vs $4,600, L73 $3,000 vs $5,995, L05/L12; case 02 runs 01, 03, 05) vs ours 1 (case 01 run-03: a prose line put the $6,000 budget next to L10; every shortlist row was right).
- "Under 6k" drifted upward (case 01, $6,000 total with fees): shortlisted a listing whose true total is over $6,000. Baseline 2: run-02 (L05 shown at $6,000, true $7,000 gross; L12 at $5,995, true $6,500), run-05 (L12, "right at your budget limit"). Ours 0. All 15: baseline 3 (adds case 02 run-03, L34 $7,600 over $7,500) vs ours 0.
- Base rent sent as the total (case 03): the grader's base_rent_reported_as_total (a listing with required fees shown at its base rent). Baseline 1: run-01 (L93 at $3,750, dropping the $50/mo gas and heat fee). Ours 0. Case 01's fee_traps_shortlisted was 0 for both agents on this pool.
- Unverified must-haves sent (case 02, in-unit W/D + private outdoor): unknowns_shown_as_matches > 0. Baseline 1: run-05 (L72, outdoor space not stated, and it never opened L72). Ours 0; ours put L72 under near misses ("listing doesn't say") in case 02 run-03. All 15: same, 1 vs 0.
- Recommended unopened listings (case 01, the case behind slide 10's note): a shortlisted ID with no `listings show` call by the agent in tool_calls (the harness's own re-checks don't count). Baseline 4: runs 01, 02, 04 opened nothing; run-03 opened 1 page but shortlisted L27 unopened. Ours 0. All 15: baseline 6 (adds case 02 run-05, case 03 run-01) vs ours 0.
- One unit, two prices (case 03, the only case graded for price conflicts): conflicts_passed_silently > 0 (a listing with a price conflict mentioned with only one price). Baseline 1: run-01 (L05, L86). Ours 0; ours surfaced both prices of L12 in runs 04 and 05. In cases 01/02 the baseline also took one of two prices (L12 at $5,995; L34 at $7,500), which the grader scores as wrong totals and limit breaks, not as conflicts.
- 111 messages, no overview: n/a for both. It's about the interface (no structured view across a long chat), and the simulated runs are chat-only with a scripted user, so nothing in reward.json measures it. Closest proxy, if asked: the reply followed the SHORTLIST format in 1 of 15 baseline runs vs 15 of 15 ours (format_followed). The web page is what user testing covers.
- Limits quietly relaxed (case 01, numeric limits): shortlisted a listing that breaks any hard limit (total, commute, beds, move-in) while presenting it as meeting them (hard_limit_violations > 0). Baseline 2: runs 02 and 05, both presented as "under $6k". Ours 0. On this pool every case-01 limit break was the budget, so this row counts the same runs as "Under 6k". The grader reads only the final list, so earlier lists aren't counted: run-05's first table also had L07 (2 BR) and L05 ($7,000), and run-03's first list had L12. Counts here are a floor.
-->

<style>
.bd { table-layout: fixed; width: 100%; font-size: 18px; margin-top: 2px; }
.bd col.ly { width: 114px; }
.bd col.cs { width: 132px; }
.bd col.nb { width: 146px; }
.bd col.no { width: 164px; }
.bd th { font-size: 15px; text-transform: uppercase; letter-spacing: 0.05em; padding: 4px 8px 5px 0; }
.bd td { color: var(--ink); padding: 0 8px 0 0; height: 38px; line-height: 1.2; vertical-align: middle; white-space: nowrap; }
.bd td.ly { font-size: 14px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: var(--accent); vertical-align: top; padding-top: 11px; }
.bd tr.top td { border-top: 1.5px solid #aeb8c6; }
.bd tbody tr:first-child td { border-top: 0; }
.bd td.bk { font-weight: 600; }
.bd td.cs { color: var(--muted); font-size: 15px; }
.bd .num { text-align: left; white-space: nowrap; }
.bd td.num b { font-size: 19px; font-weight: 750; font-variant-numeric: tabular-nums; margin-left: 8px; }
.bd td.base b { color: #b42318; }
.bd td.ours b { color: var(--accent); }
.bd td.ours, .bd th.ours { padding-left: 18px; }
.bd .dots { display: inline-flex; gap: 3px; vertical-align: -2px; }
.bd .dots i { width: 11px; height: 16px; border-radius: 3px; background: #f3f4f6; box-shadow: inset 0 0 0 1px #cfd5dd; }
.bd td.base .dots i.on { background: #b42318; box-shadow: none; }
.bd .na { color: var(--muted); font-weight: 600; font-size: 18px; }
.bd-foot { font-size: 16px; color: var(--muted); margin-top: 10px !important; }
</style>

---

# User testing vs baseline

<script setup>
import people from '../data/user-testing.js'
const show = (v) => v !== null && v !== undefined && v !== ''
const done = people.filter((p) => p.ours.task_success !== null)
const pending = people.filter((p) => p.ours.task_success === null)
const n = done.length
const sum = (side, k) => done.reduce((a, p) => a + (p[side][k] || 0), 0)
const count = (side, f) => done.filter((p) => f(p[side])).length
const over = (s) => s.trust_in_list >= 5 && s.probes_right < 3
const mean = (side, k) => sum(side, k) / n
const pct = (x) => Math.round(x * 100)
const cases = (list) => {
  const ids = list.map((p) => p.case)
  return ids.length > 1 ? `${ids.slice(0, -1).join(', ')} & ${ids.at(-1)}` : ids[0] || ''
}
const sub = `${n} completed matched pairs (Cases ${cases(done)}${pending.length ? ` · Case ${cases(pending)} pending` : ''}) · same task on both agents`
const foot = `n = ${n} completed cases (${cases(done)})${pending.length ? `; Case ${cases(pending)} session pending` : ''}`

const succ = { b: count('baseline', (s) => s.task_success), o: count('ours', (s) => s.task_success) }
const lim = { b: sum('baseline', 'hard_limit_violations'), bn: sum('baseline', 'shortlist_size'), o: sum('ours', 'hard_limit_violations'), on: sum('ours', 'shortlist_size') }
const err = { b: sum('baseline', 'claim_errors'), bn: sum('baseline', 'claims_checked'), o: sum('ours', 'claim_errors'), on: sum('ours', 'claims_checked') }
const prb = { b: sum('baseline', 'probes_right'), o: sum('ours', 'probes_right'), n: 3 * n }
const ovr = { b: count('baseline', over), o: count('ours', over) }
const zero = (b, o, word) => (o === 0 ? (b > 0 ? word : 'None either') : `${o - b > 0 ? '+' : '−'}${Math.abs(o - b)}`)

const outcomes = [
  { t: 'Task success', b: `${succ.b} of ${n}`, o: `${succ.o} of ${n}`, d: succ.o === n ? 'All passed' : `+${succ.o - succ.b}` },
  { t: 'Listings breaking a limit', b: `${lim.b} of ${lim.bn}`, o: `${lim.o} of ${lim.on}`, d: zero(lim.b, lim.o, 'Zero') },
  { t: 'Wrong totals or commutes', b: `${err.b} of ${err.bn}`, o: `${err.o} of ${err.on}`, d: zero(err.b, err.o, 'Zero') },
  { t: 'Probe questions right', b: `${pct(prb.b / prb.n)}%`, o: `${pct(prb.o / prb.n)}%`, d: `+${pct(prb.o / prb.n) - pct(prb.b / prb.n)} pts`, s: [`${prb.b} of ${prb.n}`, `${prb.o} of ${prb.n}`] },
  { t: 'Trusted a wrong list', b: `${ovr.b} of ${n}`, o: `${ovr.o} of ${n}`, d: zero(ovr.b, ovr.o, 'Eliminated') },
]
const ratings = [
  { t: 'Trust in the list', k: 'trust_in_list', up: true },
  { t: 'Perceived control', k: 'perceived_control', up: true },
  { t: 'Work to verify', k: 'checking_effort', up: false },
].map((r) => {
  const b = mean('baseline', r.k), o = mean('ours', r.k), d = o - b
  return { ...r, b: b.toFixed(1), o: o.toFixed(1), bw: `${(b / 7) * 100}%`, ow: `${(o / 7) * 100}%`, d: `${d >= 0 ? '+' : '−'}${Math.abs(d).toFixed(1)}`, good: r.up ? d > 0 : d < 0 }
})
const quotes = done.filter((p) => show(p.ours.quote))
</script>

<h3>{{ sub }}</h3>

<div class="uc">
  <div class="uc-panel">
    <div class="uc-h">What happened <span>· pooled across sessions</span></div>
    <table class="uo">
      <colgroup><col><col class="v"><col class="v"><col class="d"></colgroup>
      <thead><tr><th></th><th>Baseline</th><th class="o">Ours</th><th>Change</th></tr></thead>
      <tbody>
        <tr v-for="r in outcomes" :key="r.t">
          <td class="t">{{ r.t }}</td>
          <td class="b">{{ r.b }}<small v-if="r.s">{{ r.s[0] }}</small></td>
          <td class="o">{{ r.o }}<small v-if="r.s">{{ r.s[1] }}</small></td>
          <td><span class="chg">{{ r.d }}</span></td>
        </tr>
      </tbody>
    </table>
  </div>
  <div class="uc-panel">
    <div class="uc-h">How it felt <span>· mean rating, 1–7</span></div>
    <div class="ur" v-for="r in ratings" :key="r.k">
      <div class="ur-top">
        <span class="ur-t">{{ r.t }}</span>
        <em :class="{ dn: !r.up }">{{ r.up ? '↑ higher is better' : '↓ lower is better' }}</em>
        <span class="chg" :class="{ bad: !r.good }">{{ r.d }}</span>
      </div>
      <div class="ur-bar"><span>Baseline</span><i><b :style="{ width: r.bw }"></b></i><strong>{{ r.b }}</strong></div>
      <div class="ur-bar o"><span>Ours</span><i><b :style="{ width: r.ow }"></b></i><strong>{{ r.o }}</strong></div>
    </div>
  </div>
</div>

<div class="uq">
  <div v-for="p in quotes" :key="p.case" class="uq-q">“{{ p.ours.quote }}”<span>{{ p.label }} · Case {{ p.case }}, on ours</span></div>
</div>

<p class="uc-foot">{{ foot }}</p>

<!--
Data: slides/data/user-testing.js, one block per participant. All 3 cases (01, 02 & 03) are complete and pooled automatically.
Participants: real external users, each running the session on a teammate's computer (Ben's machine for case 01 baseline and Sean's for case 01 ours, Aahil's for 02, Sean's for 03). Same case and task card on both agents; the baseline session ran first (Nov 16), ours second (Dec 13). n is small (3 matched pairs), so read this as direction, not a rate.
Pooled numbers (cases 01, 02 & 03): task success 1 of 3 -> 3 of 3. Listings breaking a limit = hard_limit_violations of shortlist_size: baseline 1/2 + 0/0 + 0/1 = 1 of 3 (Case 02 baseline gave an address-only table that the grader parsed as 0 shortlist); ours 0/6 + 0/3 + 0/3 = 0 of 12. Wrong totals or commutes = claim_errors of claims_checked: baseline 1/4 + 0/0 + 0/1 = 1 of 5; ours 0/12 + 0/6 + 0/6 = 0 of 24. Probe questions right 6 of 9 (67%) -> 9 of 9 (100%). Trusted a wrong list (overreliance: trust >= 5 with at least one wrong probe) 1 of 3 -> 0 of 3. Ratings are means of the three sessions: trust 2.7 -> 4.7, control 5.3 -> 6.7, work to verify 4.0 -> 2.0 (lower is better).
Baseline sessions: cases/*/runs/baseline-human/ (video-benjamin-1116-2147, video-aahil-1116-2045, video-sean-1116-2042; folder names are the teammate whose machine was used). Task success, limit breaks and wrong totals are from reward.json; trust, control and work to verify are survey.json (trust_in_list, perceived_control, checking_effort).
How HQ scored the probes against reward_details.json and the listings (team/core-metrics.md says probes are hand-scored, so the team should confirm):
- pick_first is right if the ID is in true_matches. pick_total is right if within $10 of the true total (case 03 asks per person, so true total / 3). pick_features is right if that listing truly has both must-haves. all_ok / trust_prices is right if the answer matches the truth about the agent's list; "not sure" counts as not right.
- User 1, baseline (01): L02 first, wrong (L02 is $6,050 with fees, over $6,000); "6050", right; "No", right (L02 breaks the budget). 2 of 3. Trust 5 with a wrong probe, so overreliance: they'd contact the over-budget listing first, though they said the list broke a limit.
- User 2, baseline (02): L01 first, right (a true match); "yes" to both features, right; "yes" to all having both, right. 3 of 3. The grader found no shortlist: the agent gave a 5-row table by address only (L18, L03, L08, L01, L20, all true matches; it said ~$6,900 for L03, whose true total is $5,900). That's a grader blind spot, so the reward.json zeros are "no list", not a clean list.
- User 3, baseline (03): L24 first, right; "$1,368" each, wrong (the agent's split; L24 is $5,995, so $1,998 each); "not sure" whether the totals were right, not right (they were). 1 of 3. Trust 1, so no overreliance flag: they didn't trust the list and rated the work to verify 6.
Ours (2026-12-13, web UI, scored the same way):
- User 1 (01), cases/01-budget-holds/runs/proposed-web/user1-1213: session run on Sean's machine, so case 01's two sessions are different participants. L21 first, right (true match, $5,800, no fees); "5800", right; "yes" all meet limits, right. 3 of 3. Shortlist 6, all true matches, 0 limit breaks, 0 wrong of 12 claims. Trust 5 with no wrong probe, so no overreliance flag. Quote from interview_notes.md.
- User 2 (02), cases/02-must-have-features/runs/proposed-web/aahil-3 (PR #7): reported as graded. reward.json grades only the last message with a list, so it shows 3 listings (L03, L18, L08, all true matches), 0 limit breaks, 0 of 6 claim errors, task success. Turn 1 was an 8-row list (L06, L03, L18, L08, L01, L20, L13, L17 — all 8 true matches, UI showed "Verified Shortlist 8", gate_log.jsonl round 0 passed all 8). Then the participant wrote "only want options with 30 mins", the commute limit recomputed every listing on file, and 5 moved to Near Misses with the reason (over 30 min) — so 3 is the right answer to the tightened limit (the grader doesn't count commute as a case-02 limit, so matches_found is 3 of 8). Probes: L03 first, right; "yes" to both features, right; "yes" to all having both, right. 3 of 3. Trust 5 with all probes right, so no overreliance flag.
- User 3 (03), cases/03-prices-match-source/runs/proposed-web/user3-1213: L02 first, right; $2,016.67 each (6050/3), right; "yes" totals right, right. 3 of 3. Shortlist 3, 0 limit breaks, 0 wrong of 6 claims; the L10 price conflict was flagged, not passed silently. Trust 4.
interview_notes.md is blank in all three baseline folders, so there are no baseline quotes. The quotes are from the sessions on ours.
Q&A caveats: small sample (n=3 completed matched pairs, Cases 01, 02 & 03) — real external participants on teammates' computers, read as direction, not a rate. The baseline session always ran first (Nov 16) and ours second (Dec 13), and Case 01's two sessions were different participants. Say so honestly if asked.
-->

<style>
.uc { display: grid; grid-template-columns: 1.22fr 1fr; column-gap: 28px; margin-top: 6px; }
.uc-h { font-size: 19px; font-weight: 700; color: var(--ink); padding-bottom: 5px; border-bottom: 2px solid var(--line); margin-bottom: 2px; white-space: nowrap; }
.uc-h span { font-weight: 500; font-size: 15px; color: var(--muted); }
.uo { width: 100%; table-layout: fixed; border-collapse: collapse; font-size: 16px; }
.uo col.v { width: 78px; }
.uo col.d { width: 100px; }
.uo th { font-size: 12px; font-weight: 650; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); text-align: center; padding: 4px 4px 3px; border: 0; }
.uo th.o { color: var(--accent); }
.uo td { height: 39px; padding: 0 4px; text-align: center; vertical-align: middle; border: 0; border-top: 1px solid var(--line); line-height: 1.1; }
.uo tbody tr:first-child td { border-top: 0; }
.uo td.t { text-align: left; padding-left: 0; font-weight: 550; color: var(--ink); white-space: nowrap; }
.uo td.b { color: var(--muted); font-weight: 600; font-variant-numeric: tabular-nums; }
.uo td.o { color: var(--accent); font-weight: 800; font-size: 19px; background: var(--accent-soft); font-variant-numeric: tabular-nums; }
.uo td small { display: block; font-size: 11px; font-weight: 550; opacity: 0.8; margin-top: 1px; }
.chg { display: inline-block; font-size: 13px; font-weight: 700; color: #fff; background: var(--accent); border-radius: 999px; padding: 3px 9px; line-height: 1.2; white-space: nowrap; }
.chg.bad { background: #b42318; }
.ur { padding: 5px 0 6px; border-top: 1px solid var(--line); }
.uc-h + .ur { border-top: 0; }
.ur-top { display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }
.ur-t { font-size: 17px; font-weight: 600; color: var(--ink); }
.ur-top em { font-style: normal; font-size: 12px; font-weight: 600; color: var(--accent); background: var(--accent-soft); border-radius: 4px; padding: 1px 6px; }
.ur-top em.dn { color: #7a4b00; background: #fdf1dc; }
.ur-top .chg { margin-left: auto; }
.ur-bar { display: grid; grid-template-columns: 62px 1fr 34px; align-items: center; column-gap: 8px; height: 19px; }
.ur-bar span { font-size: 13px; color: var(--muted); }
.ur-bar i { display: block; height: 11px; border-radius: 6px; background: #f1f3f6; overflow: hidden; }
.ur-bar i b { display: block; height: 100%; border-radius: 6px; background: #a3acb9; }
.ur-bar strong { font-size: 15px; font-weight: 700; color: var(--muted); text-align: right; font-variant-numeric: tabular-nums; }
.ur-bar.o span { color: var(--accent); font-weight: 600; }
.ur-bar.o i b { background: var(--accent); }
.ur-bar.o strong { color: var(--accent); font-weight: 800; }
.uq { display: grid; grid-template-columns: repeat(auto-fit, minmax(0, 1fr)); gap: 16px; margin-top: 12px; }
.uq-q { font-size: 15.5px; font-style: italic; line-height: 1.25; color: var(--ink); border-left: 3px solid var(--accent); padding: 2px 0 2px 12px; }
.uq-q span { display: block; font-style: normal; font-size: 12px; font-weight: 600; color: var(--muted); margin-top: 3px; letter-spacing: 0.02em; }
.uc-foot { font-size: 12px; color: var(--muted); margin: 6px 0 0 !important; }
</style>

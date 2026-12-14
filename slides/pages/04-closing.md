---
layout: rubric
hide: true
section: Presentation
points: 2 points
---

- The talk is clear and fits the time: 10 minutes, then 5 minutes of questions
- The team answers questions well
- 1 point if the talk is hard to follow in places, or the team has trouble answering questions

<!--
Hidden (hide: true): the rubric dividers are for us while editing and don't show in the talk or the PDF. Delete the hide: line to see one.
-->

---

# Takeaways

<script setup>
import people from '../data/user-testing.js'
const done = people.filter((p) => p.ours.task_success !== null)
const n = done.length
const sum = (side, k) => done.reduce((a, p) => a + (p[side][k] || 0), 0)
const workB = (sum('baseline', 'checking_effort') / n).toFixed(1)
const workO = (sum('ours', 'checking_effort') / n).toFixed(1)
const prbB = Math.round((sum('baseline', 'probes_right') / (3 * n)) * 100)
const prbO = Math.round((sum('ours', 'probes_right') / (3 * n)) * 100)
</script>

<div class="tk">
  <div class="tk-row">
    <div class="tk-n">1</div>
    <div class="tk-body"><b>Split judgment from verification</b><span>Let the 4B model search and read prose. Move math, limits and provenance into deterministic code.</span></div>
    <div class="tk-proof"><div><strong>0 of 30</strong> runs broke a limit</div><div>Success <strong>4 → 15</strong> test · <strong>7 → 14</strong> real</div></div>
  </div>
  <div class="tk-row">
    <div class="tk-n">2</div>
    <div class="tk-body"><b>Control is an interface problem, not a prompt problem</b><span>Chat hides state and forces manual checking. Live limits, near misses and a map put it on screen.</span></div>
    <div class="tk-proof"><div>Work to verify <strong>{{ workB }} → {{ workO }}</strong></div><div>Probes right <strong>{{ prbB }}% → {{ prbO }}%</strong></div></div>
  </div>
  <div class="tk-row">
    <div class="tk-n">3</div>
    <div class="tk-body"><b>Verification buys trust with latency: the next bottleneck</b><span>Reading every page took wrong claims to zero. Scale it with smarter pre-filtering, not softer checks.</span></div>
    <div class="tk-proof"><div>Wrong claims <strong>24% → 0%</strong></div><div><strong>15 vs 1.7 min</strong> (~9×) · 100 real</div></div>
  </div>
</div>

<!--
Three design principles, each with the number that backs it. One line each, then go to questions.
1 = "Each breakdown → one change" and "One turn, end to end": the model is the only part that searches and decides; every limit comparison, all the math, and the quote-on-the-page provenance check are code. Evidence: "Automated runs vs baseline": 0 of 30 runs of ours shortlisted a limit-breaking listing (15 test + 15 real); task success 4 -> 15 of 15 on the test listings (baseline-sim-mlx vs proposed-sim, same model build) and 7 -> 14 of 15 on 100 real NYC listings (baseline-real100 vs proposed-real100).
2 = the web page (editable hard limits, map pins, verified shortlist, near misses) vs chat only. Evidence: user testing, pooled over the 3 completed matched pairs (Cases 01, 02 & 03, real external participants on teammates' computers, computed directly from slides/data/user-testing.js): mean work to verify 4.0 -> 2.0 (1-7, lower is better), probe questions right 6 of 9 (67%) -> 9 of 9 (100%). Small n: direction, not a rate. The checks behind the page help too, so it's interface plus verification, not interface alone.
3 = cost of the checks. Wrong claims on the test listings 17 of 70 (24%) -> 0 of 168; on the real listings 22 of 109 (20%) -> 1 of 161. On 100 real listings ours took 15.1 vs 1.7 min per run (~9x) and opened 25.3 vs 5.4 pages (up to 64-65 in long runs) on a shared 16 GB Mac mini at 16k context. On the 24 test listings the two are close (2.0 vs 2.3 min), so the cost grows with the pool: paging or narrower search filters before the full-page checks is the next step.

Q&A caveats (folded from the cut Limitations slide):
- Latency: 15.1 vs 1.7 min (~9x) on 100 listings because full-page checks open 25.3 vs 5.4 pages/run.
- Eval size & sim user: 5 runs/case per agent per pool, 3 cases, one 4B model (counts, not rates; a stronger model might need fewer checks). Simulated user is Qwen3.5-4B (same build, temp 0.7, max 3 turns — easier to please than a real renter); grader is deterministic Python code (final shortlist message only; address-only lists parse empty; ±$10 total / ±2 min commute tolerance; per-person math unchecked).
- Frozen snapshot: 100 real NYC listings frozen Dec 11 (23 Dec 9 + 77 Craigslist/Corcoran/Equity/UDR), our own answer key, Transitous commutes (Wed 2026-12-16 08:30 to Bryant Park). Test-pool runs span PR #4/#5/#6 (looped runs stopped/replaced); all 15 real-pool runs are on one version.
- User study: n=3 completed matched pairs (Cases 01, 02 & 03), real external participants on teammates' computers; baseline ran first (Nov 16), ours second (Dec 13); Case 01's two sessions were different participants.
- Live demo deployment (PR #8): if anyone asks to try it live, the repo includes a Render + Mixlayer public demo mode (`DEPLOY.md`, `render.yaml`, `qwen/qwen3.5-4b-free` via an opt-in local proxy in `base/harness/llm.py` so the agent never sees the API key; single shared session with a "Start over" reset; local Ollama runs unchanged).
-->

<style>
.tk { display: flex; flex-direction: column; margin-top: 2px; }
.tk-row { display: grid; grid-template-columns: 44px 1fr 312px; column-gap: 20px; align-items: center; padding: 16px 0; border-top: 1.5px solid var(--line); }
.tk-row:first-child { border-top: 0; padding-top: 4px; }
.tk-n { width: 42px; height: 42px; border-radius: 50%; background: var(--accent); color: #fff; font-size: 21px; font-weight: 700; display: flex; align-items: center; justify-content: center; align-self: start; margin-top: 2px; }
.tk-body b { display: block; font-size: 23px; font-weight: 750; line-height: 1.18; color: var(--ink); letter-spacing: -0.005em; }
.tk-body span { display: block; font-size: 17px; line-height: 1.35; color: var(--muted); margin-top: 6px; }
.tk-proof { background: var(--accent-soft); border-radius: 8px; padding: 10px 14px; box-sizing: border-box; width: 100%; display: flex; flex-direction: column; gap: 4px; }
.tk-proof div { font-size: 15px; line-height: 1.3; color: var(--ink); white-space: nowrap; }
.tk-proof strong { font-size: 18px; font-weight: 800; color: var(--accent); font-variant-numeric: tabular-nums; }
</style>

---
layout: cover
names: Aahil Nishad  ·  Benjamin Tso  ·  Sean May
---

# Questions?

<!--
If asked to try the agent live: the repo supports a hosted Render + Mixlayer live demo mode (PR #8, DEPLOY.md / render.yaml, opt-in remote backend via MIXLAYER_API_KEY, single shared session with "Start over" reset; local Ollama runs remain the default).
-->

---

<div class="app-kicker">Appendix</div>

# The model’s prose slipped; the checked shortlist didn’t

<div class="ui-wrap">
  <div class="ui-shot">
    <img src="/agent-web-ui.png" alt="Case 03 web UI: Verified Shortlist on the left shows L21 at $5,800 (Upper East Side, $200 under budget) and L24 at $5,995 (Fort Greene, Brooklyn, $5 under budget) among 5 verified units; chat prose on the right wrongly calls L21 and L24 slightly over budget and implies Manhattan" />
    <div class="hl hl-bad" style="left:57.7%; top:76.9%; width:38.4%; height:7.7%">
      <i class="badge bad">1</i>
    </div>
    <div class="hl hl-ok" style="left:1.0%; top:44.8%; width:54.8%; height:20.5%">
      <i class="badge ok">2</i>
    </div>
  </div>
  <div class="ui-notes">
    <div class="cmp-card bad">
      <div class="cmp-head"><i class="badge bad">1</i><span>Model’s chat prose</span></div>
      <p class="cmp-quote">“…true Manhattan proximity despite being slightly over your budget threshold, L21 and L24…”</p>
      <ul class="cmp-list">
        <li>Calls L21 &amp; L24 <b>over budget</b></li>
        <li>Lumps <b>L24</b> into Manhattan</li>
        <li>Mentions only <b>3 of 5</b> units</li>
      </ul>
    </div>
    <div class="cmp-card ok">
      <div class="cmp-head"><i class="badge ok">2</i><span>Code-checked shortlist</span></div>
      <div class="cmp-rows">
        <div class="cmp-row"><b>L21</b><span>Upper East Side, Manhattan<br/><b>$5,800</b> · <em>$200 under budget</em></span></div>
        <div class="cmp-row"><b>L24</b><span>Fort Greene, <b>Brooklyn</b><br/><b>$5,995</b> · <em>$5 under budget</em></span></div>
      </div>
      <div class="cmp-foot">All <b>5</b> verified units, fees &amp; commutes</div>
    </div>
  </div>
</div>

<p class="ui-truth"><b>The code-checked shortlist is the source of truth</b> — numbers and locations come from code, not the model.</p>

<!--
Appendix backup (moved from main flow): Web mode, case 03 (<= $6,000/mo total incl. fees, < 40 min to Bryant Park, 3+ BR, Feb 1), after the first search on the simplified web UI (base/ui, served by base/harness/web.py). The page puts editable hard limits, map pins, the code-checked Verified Shortlist, and chat side by side.
Even in this real case-03 run, the 4B model's closing chat line slipped: it calls L21 and L24 "slightly over your budget threshold" and implies Manhattan proximity for both, while mentioning only 3 of the 5 shortlisted units (leaving out L10 and L20).
Right beside it, the Verified Shortlist written by code has the facts straight: L21 is $5,800/mo ($200 under the $6,000 limit, Upper East Side, Manhattan) and L24 is $5,995/mo ($5 under, Fort Greene, Brooklyn), alongside all 5 verified matches with their fee breakdowns, commutes, and resolved price conflict on L10.
Why this matters: the harness strips unbacked dollar and minute figures from chat prose, but it can't stop qualitative prose slips ("over your budget threshold", wrong borough, omitting units). That is the point of the harness and UI: numbers, locations, and limit checks come from code reading the listing pages, so the code-checked shortlist is the source of truth and the chat is just commentary.
-->

<style>
.app-kicker {
  display: inline-block;
  font-size: 11.5px;
  font-weight: 750;
  text-transform: uppercase;
  letter-spacing: 0.09em;
  color: var(--accent);
  background: var(--accent-soft);
  border: 1px solid #c9daf2;
  border-radius: 999px;
  padding: 2px 10px;
  line-height: 1.3;
  margin: -10px 0 4px;
}
h1 { font-size: 31px !important; margin-bottom: 10px !important; white-space: nowrap; }
.ui-wrap { display: grid; grid-template-columns: 560px 1fr; gap: 18px; height: 350px; align-items: stretch; }
.ui-shot { position: relative; width: 560px; height: 350px; }
.ui-shot img { display: block; width: 100%; height: 100%; object-fit: fill; border: 1px solid var(--line); border-radius: 5px; }
.hl { position: absolute; border-radius: 4px; pointer-events: none; box-sizing: border-box; }
.hl-bad { border: 2.5px solid #b42318; background: rgba(180, 35, 24, 0.12); }
.hl-ok { border: 2.5px solid var(--accent); background: rgba(23, 87, 172, 0.08); }
.badge { display: inline-flex; align-items: center; justify-content: center; width: 22px; height: 22px; border-radius: 50%; font-style: normal; font-size: 13px; font-weight: 750; color: #fff; flex: none; }
.badge.bad { background: #b42318; }
.badge.ok { background: var(--accent); }
.hl .badge { position: absolute; box-shadow: 0 0 0 2px #fff; }
.hl-bad .badge { right: 10px; bottom: -17px; }
.hl-ok .badge { left: 72.5%; top: -11px; }
.ui-notes { display: flex; flex-direction: column; gap: 10px; height: 350px; min-width: 0; }
.cmp-card { border-radius: 9px; padding: 9px 12px; display: flex; flex-direction: column; justify-content: center; gap: 6px; box-sizing: border-box; }
.cmp-card.bad { background: #fdf2f2; border: 1.5px solid #f0b7b2; flex: 1; }
.cmp-card.ok { background: var(--accent-soft); border: 1.5px solid #c3d6f0; flex: 1; }
.cmp-head { display: flex; align-items: center; gap: 7px; font-size: 14.5px; font-weight: 700; line-height: 1.2; }
.cmp-card.bad .cmp-head { color: #9c2017; }
.cmp-card.ok .cmp-head { color: var(--accent); }
.cmp-quote { font-size: 11.8px; line-height: 1.28; color: #7a271f; font-style: italic; margin: 0 !important; background: #fff; border: 1px solid #f5c9c6; border-radius: 6px; padding: 5px 8px; }
.cmp-list { margin: 0 !important; padding-left: 1.1em !important; }
.cmp-list li { font-size: 13.5px; line-height: 1.28; margin: 0 0 2px !important; color: var(--ink); }
.cmp-list li:last-child { margin-bottom: 0 !important; }
.cmp-list li::marker { color: #b42318; }
.cmp-rows { display: flex; flex-direction: column; gap: 5px; }
.cmp-row { display: grid; grid-template-columns: 30px 1fr; gap: 6px; align-items: baseline; background: #fff; border: 1px solid #cedcf0; border-radius: 6px; padding: 5px 8px; font-size: 12.5px; line-height: 1.3; color: var(--ink); }
.cmp-row > b { color: var(--accent); font-weight: 750; }
.cmp-row em { font-style: normal; color: #166534; font-weight: 650; white-space: nowrap; }
.cmp-foot { font-size: 12.5px; line-height: 1.2; color: var(--ink); }
.ui-truth { margin: 12px 0 0 !important; padding: 8px 14px; background: #f5f7fa; border-left: 4px solid var(--accent); border-radius: 0 6px 6px 0; font-size: 15.5px; line-height: 1.3; color: var(--ink); white-space: nowrap; }
</style>

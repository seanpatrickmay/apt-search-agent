---
layout: rubric
hide: true
section: Problem & breakdowns
points: 2 points
---

- The family of related tasks, its users, and the baseline agent
- The control breakdowns you observed in the baseline, with concrete examples
- **Full credit:** the tasks, users and baseline are clear, and the breakdowns are shown with concrete evidence
- 1 point if the breakdowns are vague or not backed by evidence

---

# Apartment Searches suck 👎

<div class="grid grid-cols-[1fr_1.25fr] gap-10">
<div>

## Visual & Description Ambiguity

<img src="/tiny-house.jpg" alt="Listing photo: a tiny wooden shed advertised as 'Tiny tiny home for rent, $1,200 / Month'" class="h-[330px] mx-auto rounded border border-[var(--line)]" />

</div>
<div>

## Repetitive Manual Lookups

Searches happen on a schedule, with the same criteria, repeatedly…

Google Maps for commutes, searching forums about safety and landlords, etc.

Nearby amenities need to be manually researched

<div class="h-3" />

## Fragmented Platforms & Duplicate Noise

- ~5+ sites with duplicate posts
- Clickbait pricing
- Expired listings

</div>
</div>

<!--
From the pitch, page 2. The point: a search is many repeated lookups across messy sources, which is why people hand it to an agent.
-->

---

# The task

<p class="who">👥 3 roommates &nbsp;·&nbsp; moving to NYC &nbsp;·&nbsp; office at Bryant Park</p>

<div class="limits">
  <div class="limit"><div class="ico">💵</div><div class="big">≤ $6,000</div><div class="sub">a month, <b>total</b></div></div>
  <div class="limit"><div class="ico">🚇</div><div class="big">&lt; 40 min</div><div class="sub">by transit to the office</div></div>
  <div class="limit"><div class="ico">📅</div><div class="big">Feb 1</div><div class="sub">move-in</div></div>
</div>

<p class="rule">Every apartment it sends must pass <b>all three</b>, plus our must-haves.</p>

<!--
Users: three NYC roommates (us) moving Feb 1, office at Bryant Park. The task family: find apartments worth contacting and check each against hard limits (total rent incl. fees <= $6,000/month, under 40 min transit to Bryant Park, Feb 1 move-in, plus must-have features). Our three test cases each stress one part: 01 number limits, 02 must-have features, 03 prices that match the source.
-->

<style>
.who { font-size: 26px; color: var(--muted); margin-top: -4px !important; }
.limits { display: grid; grid-template-columns: repeat(3, 1fr); gap: 26px; margin-top: 34px; }
.limit { background: var(--accent-soft); border-radius: 14px; padding: 26px 20px 28px; text-align: center; }
.limit .ico { font-size: 46px; line-height: 1; }
.limit .big { font-size: 54px; font-weight: 750; color: var(--accent); letter-spacing: -0.02em; margin-top: 12px; white-space: nowrap; }
.limit .sub { font-size: 21px; color: var(--ink); margin-top: 6px; }
.rule { font-size: 24px; text-align: center; margin-top: 38px !important; }
</style>

---

# The baseline: a chat agent like ChatGPT Dots

<div class="flow">
  <div class="node chat">💬<span>Our request<br/>in chat</span></div>
  <div class="arrow">→</div>
  <div class="node agent"><b>Chat agent</b><span>Qwen3.5-4B in pi</span></div>
  <div class="arrow">⇄</div>
  <div class="tools">
    <div class="tool">🔎 search listings</div>
    <div class="tool">📄 open a listing</div>
    <div class="tool">🗺️ check commute</div>
  </div>
  <div class="arrow">→</div>
  <div class="node chat">💬<span>Apartments<br/>in chat</span></div>
</div>

<p class="same">Same model, same tools as ours. <b>Only the agent design changes.</b></p>

<!--
Modelled on ChatGPT Dots: you ask in chat, it searches listing sites and reports back in chat. We rebuilt it locally as a chat-only Qwen3.5-4B agent in pi with the tools `listings search`, `listings show` and `commute`, the same ones our agent gets. The numbers later compare against this rebuild, not against ChatGPT itself. The breakdowns on the next four slides come from a team member's real Dots search (Oct 6-28, 2026, 111 updates in 3 weeks).
-->

<style>
.flow { display: flex; align-items: center; justify-content: space-between; margin-top: 46px; }
.node { border-radius: 14px; padding: 22px 18px; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 8px; }
.node.chat { background: #f2f4f7; font-size: 40px; width: 150px; }
.node.chat span { font-size: 18px; line-height: 1.25; color: var(--ink); }
.node.agent { background: var(--accent); color: #fff; width: 180px; padding: 34px 16px; }
.node.agent b { font-size: 26px; }
.node.agent span { font-size: 17px; opacity: .9; }
.tools { display: flex; flex-direction: column; gap: 12px; }
.tool { background: var(--accent-soft); border-radius: 10px; padding: 12px 16px; font-size: 19px; white-space: nowrap; }
.arrow { font-size: 40px; color: var(--muted); }
.same { font-size: 24px; white-space: nowrap; text-align: center; margin-top: 52px !important; }
</style>

---

# Output: Doesn't Follow Our Requirements

<div class="req-grid">
  <div class="req-col">
    <div class="contrast-card">
      <div class="side said">
        <div class="k">We said · Oct 9</div>
        <div class="v">≤ $6,000</div>
        <div class="s">total, hard ceiling</div>
      </div>
      <div class="c-arrow">→</div>
      <div class="side sent">
        <div class="k">Dots sent · Oct 25</div>
        <div class="v">$6,650</div>
        <div class="s">“slightly above target”</div>
      </div>
    </div>
    <div class="ev-stack">
      <Shot label="Us · Oct 9" src="/us-oct9-budget.png" alt="Our message, Oct 9: total 6k or under" />
      <Shot label="Dots · Oct 25" src="/dots-oct25-budget-crop.png" alt="Dots message, Oct 25: $6,650/month total, slightly above the $6,000 target" />
    </div>
    <div class="cap">Hard <b>$6,000</b> ceiling softened into a “target.”</div>
  </div>
  <div class="req-col">
    <div class="contrast-card">
      <div class="side said">
        <div class="k">We said · Oct 10</div>
        <div class="v">&lt; 40 min</div>
        <div class="s">only rule</div>
      </div>
      <div class="c-arrow">→</div>
      <div class="side sent">
        <div class="k">Dots sent · Oct 22</div>
        <div class="v">40–50 min</div>
        <div class="s">Google Maps: 41 min</div>
      </div>
    </div>
    <div class="ev-stack">
      <Shot label="Us · Oct 10" src="/us-oct10-commute.png" alt="Our message, Oct 10: under 40 minute commute" />
      <div class="commute-pair">
        <Shot label="Dots · Oct 22" src="/dots-oct22-commute-crop.png" alt="Dots message: estimated weekday commute is 40–50 minutes" />
        <Shot label="Google Maps" src="/maps-commute-zoom.png" alt="Google Maps: 41 min transit" />
      </div>
    </div>
    <div class="cap">Broke our only rule — sent <b>40–50 min</b> (Maps: <b>41 min</b>).</div>
  </div>
</div>

<Concepts :items="['Fuzzy-trace memory', 'Grounding']" />

<!--
Both of our hard limits got softened. On Oct 9 we asked for total 6k or under; by Oct 25 Dots sent a $6,650 listing and called it "slightly above the $6,000 target". On Oct 10 our only rule was under 40 minutes; on Oct 22 it sent a 40-50 minute commute (Google Maps: 41 min).
-->

<style>
h1 { margin-bottom: 14px !important; }
.req-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; align-items: start; }
.req-col { display: flex; flex-direction: column; gap: 11px; }
.contrast-card {
  display: grid;
  grid-template-columns: 1fr auto 1.15fr;
  align-items: center;
  gap: 8px;
  padding: 9px 11px;
  border-radius: 12px;
  background: #f8f9fb;
  border: 1px solid var(--line);
}
.side { border-radius: 8px; padding: 8px 10px; }
.side.said { background: var(--accent-soft); }
.side.sent { background: #fdf2f2; border: 1px solid #f5c9c6; }
.side .k { font-size: 11px; font-weight: 650; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); line-height: 1.15; }
.side.sent .k { color: #9c3027; }
.side .v { font-size: 27px; font-weight: 750; line-height: 1.1; letter-spacing: -0.02em; margin-top: 2px; white-space: nowrap; }
.side.said .v { color: var(--accent); }
.side.sent .v { color: #b42318; }
.side .s { font-size: 12.5px; color: var(--muted); margin-top: 2px; line-height: 1.2; white-space: nowrap; }
.side.sent .s { color: #7a271f; }
.c-arrow { font-size: 22px; font-weight: 700; color: var(--muted); }
.ev-stack { display: flex; flex-direction: column; gap: 9px; }
.commute-pair { display: grid; grid-template-columns: 1.95fr 1fr; gap: 10px; align-items: start; }
.commute-pair :deep(.shot img) { width: 100%; }
.cap { font-size: 15.5px; line-height: 1.3; color: var(--ink); margin-top: 2px; }
</style>

---

# Output: Reports Things That Aren't True

<div class="truth-rows">
  <div class="truth-row row-1">
    <div class="ev-block">
      <div class="ev-head">
        <span class="who">Dots · Oct 25</span>
        <span class="claim bad">“$6,650/month total”</span>
      </div>
      <Shot src="/dots-oct25-total.png" alt="Dots message, Oct 25: advertises $6,650/month total" />
      <div class="row-note">Called StreetEasy’s base rent the all-in monthly total.</div>
    </div>
    <div class="neq" aria-label="contradicts">≠</div>
    <div class="ev-block">
      <div class="ev-head">
        <span class="who">StreetEasy · Oct 28</span>
        <span class="claim truth">“Base rent only”</span>
      </div>
      <Shot src="/streeteasy-base-rent-crop.png" alt="StreetEasy listing: Base rent only. Price may not include required fees and charges." />
    </div>
  </div>
  <div class="truth-row row-2">
    <div class="ev-block">
      <div class="ev-head">
        <span class="who">Dots · same Oct 25 message</span>
        <span class="claim bad">Unresolved duplicate</span>
      </div>
      <Shot src="/dots-same-message.png" alt="Dots same message: likely duplicate #1A shows $6,995, so the price needs reconciling" />
    </div>
    <div class="dup-card">
      <div class="dup-k">One apartment · two prices</div>
      <div class="dup-vs">
        <div class="dup-item"><span>#1RA</span><b>$6,650</b></div>
        <div class="vs-pill">vs</div>
        <div class="dup-item"><span>#1A</span><b>$6,995</b></div>
      </div>
      <div class="dup-s">Flagged the duplicate itself, then sent both prices unresolved.</div>
    </div>
  </div>
</div>

<Concepts :items="['Grounding', 'Change Blindness']" />

<!--
Two factual breakdowns in the exact same Oct 25 message: Dots called StreetEasy's base rent "$6,650/month total" even though StreetEasy warns "Base rent only. Price may not include required fees and charges." And in the same message it noticed a likely duplicate (#1A at $6,995 vs #1RA at $6,650) and passed both on unresolved.
-->

<style>
h1 { margin-bottom: 14px !important; }
.truth-rows { display: flex; flex-direction: column; gap: 15px; }
.truth-row {
  background: #f8f9fb;
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 14px 18px;
}
.row-1 {
  display: grid;
  grid-template-columns: 1.12fr auto 1fr;
  gap: 16px;
  align-items: center;
}
.row-2 {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 20px;
  align-items: center;
}
.ev-block { display: flex; flex-direction: column; gap: 8px; min-width: 0; }
.ev-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.ev-head .who { font-size: 14px; font-weight: 550; color: var(--muted); white-space: nowrap; }
.claim {
  font-size: 14px;
  font-weight: 700;
  padding: 2px 10px;
  border-radius: 999px;
  white-space: nowrap;
}
.claim.bad { background: #fdf2f2; color: #b42318; border: 1px solid #f5c9c6; }
.claim.truth { background: var(--accent-soft); color: var(--accent); border: 1px solid #c9dbf3; }
.row-1 :deep(.shot img) { max-height: 122px; width: auto; max-width: 100%; }
.row-2 :deep(.shot img) { width: 100%; }
.row-note { font-size: 15px; line-height: 1.3; color: var(--ink); }
.neq {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #fdf2f2;
  border: 1.5px solid #f0b7b2;
  color: #b42318;
  font-size: 21px;
  font-weight: 750;
  display: flex;
  align-items: center;
  justify-content: center;
}
.dup-card {
  background: #ffffff;
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.dup-k { font-size: 12px; font-weight: 650; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); }
.dup-vs { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.dup-item {
  flex: 1;
  background: #fdf2f2;
  border: 1px solid #f5c9c6;
  border-radius: 8px;
  padding: 6px 10px;
  text-align: center;
}
.dup-item span { display: block; font-size: 12px; font-weight: 650; color: #9c3027; }
.dup-item b { display: block; font-size: 24px; font-weight: 750; color: #b42318; line-height: 1.15; }
.vs-pill { font-size: 13px; font-weight: 700; color: var(--muted); text-transform: uppercase; }
.dup-s { font-size: 14px; line-height: 1.3; color: var(--ink); }
</style>

---

# Input: No Easy View of What It Found

<div class="view-grid">
  <div class="view-left">
    <Shot label="StreetEasy + Google Maps · 13 open tabs to verify listings by hand" src="/input-tabs-browser.png" alt="Side-by-side browser windows with 7 StreetEasy tabs and 6 Google Maps tabs open" />
  </div>
  <div class="view-right">
    <div class="stat-card">
      <div class="big-n">111</div>
      <div class="big-t"><b>chat messages in 3 weeks</b><span>No shortlist, no map, and no side-by-side view.</span></div>
    </div>
    <Shot label="Dots · Oct 25" src="/dots-oct25-commute-est.png" alt="Dots message: Commute estimate to your office is 32-45 minutes, not a measured weekday trip" />
    <ul class="view-points">
      <li><b>Text-only commutes:</b> rough ranges force manual Google Maps checks every time.</li>
      <li><b>Tab sprawl:</b> apartments pile up across browser tabs and <b>111 chat messages</b>.</li>
      <li><b>No workspace:</b> nothing structured to filter, sort, or compare side by side.</li>
    </ul>
  </div>
</div>

<Concepts :items="['Cognitive Load', 'Working Memory']" />

<!--
From the pitch, page 9. Dots outputs long chat messages with rough text commute estimates ("32-45 minutes, not a measured weekday trip"), so we end up opening every listing in StreetEasy and checking every commute in Google Maps — 13 tabs open side-by-side and 111 chat messages across 3 weeks with no structured view.
-->

<style>
h1 { margin-bottom: 14px !important; }
.view-grid { display: grid; grid-template-columns: 1.48fr 1fr; gap: 24px; align-items: start; }
.view-left :deep(.shot img) { width: 100%; }
.view-right { display: flex; flex-direction: column; gap: 11px; }
.view-right :deep(.shot img) { width: 100%; }
.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  background: var(--accent-soft);
  border-radius: 12px;
  padding: 11px 15px;
}
.big-n {
  font-size: 46px;
  font-weight: 750;
  line-height: 1;
  color: var(--accent);
  letter-spacing: -0.03em;
}
.big-t { display: flex; flex-direction: column; gap: 2px; }
.big-t b { font-size: 17px; color: var(--ink); line-height: 1.2; }
.big-t span { font-size: 14px; color: var(--muted); line-height: 1.25; }
.view-points { margin: 2px 0 0 !important; padding-left: 1.1em !important; }
.view-points li { font-size: 15.5px; line-height: 1.35; margin-bottom: 7px !important; }
</style>

---

# Input: Steering Only Through Chat

<div class="steer-grid">
  <div class="steer-col">
    <Shot label="Us and Dots · Oct 14" src="/steering-oct14-guesses.png" alt="Oct 14 chat where Dots assumes August 2027 and $8,000 total budget without being asked" />
    <div class="steer-take">Every change is a new chat message, and Dots fills gaps with guesses (<b>August 2027</b>, <b>$8,000</b>).</div>
  </div>
  <div class="steer-col">
    <Shot label="Us and Dots · Oct 15" src="/steering-oct15-task-update.png" alt="Oct 15 chat asking Dots as a separate step to update its recurring housing search task" />
    <div class="steer-take">We had to tell it, as a separate step, to update its own hourly task.</div>
    <div class="prompt-panel">
      <div class="prompt-num">326 words</div>
      <div class="prompt-body">
        <b>Hidden self-written prompt</b>
        <span>No filters or settings to inspect or edit what it’s actually searching for.</span>
      </div>
    </div>
  </div>
</div>

<Concepts :items="['Scope of instructions']" />

<!--
From the pitch, page 10. Steering only through chat breaks in three ways: every tweak requires another chat turn while Dots fills gaps with guesses (assuming August 2027 and $8,000 total), updating our criteria in chat didn't update its recurring hourly task until we asked explicitly a day later, and there are no visible filters or settings — the criteria live inside a hidden 326-word prompt it wrote for itself.
-->

<style>
h1 { margin-bottom: 16px !important; }
.steer-grid { display: grid; grid-template-columns: 1.06fr 0.94fr; gap: 26px; align-items: start; }
.steer-col { display: flex; flex-direction: column; gap: 12px; }
.steer-col :deep(.shot img) { width: 100%; }
.steer-take { font-size: 18px; font-weight: 650; line-height: 1.32; color: var(--ink); }
.prompt-panel {
  margin-top: 2px;
  background: var(--accent-soft);
  border-radius: 12px;
  padding: 13px 16px;
  display: flex;
  align-items: center;
  gap: 14px;
}
.prompt-num {
  font-size: 26px;
  font-weight: 750;
  color: var(--accent);
  white-space: nowrap;
  letter-spacing: -0.02em;
  line-height: 1.05;
}
.prompt-body { display: flex; flex-direction: column; gap: 3px; }
.prompt-body b { font-size: 16px; color: var(--ink); line-height: 1.2; }
.prompt-body span { font-size: 14.5px; color: var(--muted); line-height: 1.3; }
</style>

---

# The baseline succeeded in 4 of 15 runs

<h3 class="results-h">15 runs on our test listings · one square per run</h3>

<div class="units">
  <div class="unit-row" v-for="r in [{t:'Stayed within limits', n:10}, {t:'Got every fact right', n:6}, {t:'Succeeded at the task', n:4}]" :key="r.t">
    <div class="unit-label">{{ r.t }}</div>
    <div class="unit-boxes"><span v-for="i in 15" :key="i" :class="{ on: i <= r.n }"></span></div>
    <div class="unit-num">{{ r.n }} / 15</div>
  </div>
</div>


<!--
Each row is 15 runs (5 per test case); a filled square is a run that got it right. All three rows count good outcomes, and all three need a non-empty shortlist. Stayed within limits = a list with no listing breaking a hard limit and no unstated must-have shown as met (15 minus 4 limit-breaking runs minus 1 run with no list). Got every fact right = a list with no wrong total or commute (15 minus 8 runs with a wrong claim minus the empty run). Success = both at once.
Baseline = baseline-sim-mlx: the 15 baseline runs redone on the exact model build ours uses (Qwen3.5-4B nvfp4 on Ollama MLX, qwen3.5-studio, digest b81db95c9a08, 16k context, pi 0.86.1, thinking low). Same test pool, simulated user and grader.
Source: cases/*/runs/baseline-sim-mlx/run-01..05/reward.json (branch hq/cs4973-rerun-the-15-baseline-s-bc6d, commit 35dc743; python3 summarize.py <case> baseline-sim-mlx); hq-prep/baseline-rerun.md on that branch.

Per test case (mock pool), runs showing each breakdown:
- 01 Hard limits that are numbers: limit break 3/5, wrong claim 3/5, success 1/5 (fee traps shortlisted 3/5)
- 02 Must-have features: limit break 1/5, unknown shown as match 0/5, wrong claim 2/5, success 2/5
- 03 Prices that match the source: limit break 0/5, wrong claim 3/5, price conflict passed silently 1/5, success 1/5
- 1 of 15 runs gave no shortlist at all (03/run-01 listed addresses without listing IDs).
Item level: 6 of 54 shortlisted listings break a hard limit (11%: 5, 1, 0 by case); 17 of 70 checked claims were wrong (24%: 7/40, 3/14, 7/16). 4 of 15 runs never opened a listing page.

If asked about the November runs: the original baseline (cases/*/runs/baseline-sim, Q4_K_M on llama.cpp, digest 9f336a6c) succeeded in 2 of 15 (limit break 5/15, wrong claim 11/15). Moving it to our build raised success to 4 of 15 and halved run time (4.8 -> 2.3 min), so the gap to ours is the agent, not the build.
Real listings: see "Automated runs vs baseline" (100 real NYC listings, baseline 7 of 15).
Full task: total rent including fees at most $6,000/month, under 40 min by transit to Bryant Park, move in Feb 1, plus the must-have features.
-->

<style>
.task-line { font-size: 24px; margin-top: 4px; white-space: nowrap; }
.results-h { margin-top: 26px !important; }
.units { display: flex; flex-direction: column; gap: 40px; margin-top: 28px; }
.unit-row { display: grid; grid-template-columns: 250px auto 1fr; align-items: center; column-gap: 20px; }
.unit-label { font-size: 22px; color: var(--ink); white-space: nowrap; }
.unit-boxes { display: flex; gap: 4px; }
.unit-boxes span { width: 24px; height: 44px; border-radius: 4px; background: var(--accent-soft); box-shadow: inset 0 0 0 1px #c3d2e8; }
.unit-boxes span.on { background: var(--accent); box-shadow: none; }
.unit-num { font-size: 40px; font-weight: 750; color: var(--accent); font-variant-numeric: tabular-nums; white-space: nowrap; }
</style>

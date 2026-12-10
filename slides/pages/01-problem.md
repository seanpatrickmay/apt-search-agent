---
layout: rubric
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

# Task, users and baseline

<div class="grid grid-cols-2 gap-10">
<div>

### Task

Find NYC apartments worth contacting, and check each one against our hard limits:

- **≤ $6,000/month total**, including fees
- **Under 40 min** by transit to the office
- Move in **Feb 1**, plus must-have features

<div class="h-4" />

### Users

**3 NYC roommates moving Feb 1.** Office at **Bryant Park.**

</div>
<div>

### Baseline

Modelled on **ChatGPT Dots**: you ask in chat, it searches listing sites on a schedule and reports back in chat.

Run here as a **chat-only Qwen3.5-4B agent in pi**, with the same tools we give our agent: `listings search`, `listings show` and `commute`.

<div class="panel mt-5">
We compare our agent against <strong>this baseline</strong>, not against ChatGPT itself.
</div>

</div>
</div>

<!--
The breakdowns on the next two slides come from a team member's real Dots search (Oct 6–28, 2026, 111 updates in 3 weeks). The baseline we measure against is our local rebuild of that agent, so the numbers later are for that rebuild, not for ChatGPT.
-->

---

# Output: Doesn't Follow Our Requirements

<div class="grid grid-cols-2 gap-9">
<div>
  <Shot src="/us-oct9-budget.png" alt="Our message, Oct 9: total 6k or under" />
  <div class="h-3" />
  <Shot src="/dots-oct25-message.png" alt="Dots message, Oct 25" />
  <div class="takeaway">Oct 9 “6k or under” became “slightly above the $6,000 target” by Oct 25.</div>
</div>
<div>
  <Shot src="/us-oct10-commute.png" alt="Our message, Oct 10: under 40 minute commute" />
  <div class="h-3" />
  <div class="flex gap-2 items-start">
    <img src="/dots-oct22-commute.png" alt="Dots message: estimated weekday commute is 40–50 minutes" class="w-[72%] border border-[var(--line)] rounded-sm" />
    <img src="/maps-commute.png" alt="Google Maps: 41 min transit" class="w-[26%] border border-[var(--line)] rounded-sm" />
  </div>
  <div class="takeaway">“Under 40” was our only rule (Oct 10). On Oct 22 it sent a 40–50 min commute (Google Maps: 41).</div>
</div>
</div>

<div class="mt-2 ml-[42%]">
  <Concepts :items="['Fuzzy-trace memory', 'Grounding']" />
</div>

<!--
Both of our hard limits got softened. The budget turned into a "target", and the commute limit was broken while the message admitted 40–50 minutes.
-->

---

# Output: Reports Things That Aren't True

<div class="grid grid-cols-[1.15fr_1fr] gap-x-9 gap-y-5">
<div>
  <Shot src="/dots-oct25-total.png" alt="Dots message, Oct 25" />
  <div class="takeaway">Dots, Oct 25: “$6,650/month total”</div>
</div>
<div>
  <Shot src="/streeteasy-listing.png" alt="StreetEasy listing, checked Oct 28" :h="140" />
  <div class="takeaway">StreetEasy listing, Oct 28: “Base rent only. Price may not include required fees.”</div>
</div>
<div>
  <Shot src="/dots-same-message.png" alt="Dots, same Oct 25 message" />
  <div class="takeaway">Same message: one apartment, two prices ($6,650 vs $6,995), sent to us unresolved.</div>
</div>
<div class="flex items-end justify-end">
  <Concepts :items="['Grounding', 'Change Blindness']" />
</div>
</div>

<!--
It called base rent the "total", and it passed on a duplicate with a different price without resolving it.
-->

---

# Baseline: what the runs show

<h3>The task</h3>
<p class="task-line">Find apartments for 3 roommates: ≤ $6,000 a month, ≤ 40 min to the office.</p>

<h3 class="results-h">The results: 15 runs on our test listings</h3>

<div class="units">
  <div class="unit-row" v-for="r in [{t:'Broke a hard limit', n:5}, {t:'Got a total or commute wrong', n:11}, {t:'Succeeded at the task', n:2}]" :key="r.t">
    <div class="unit-label">{{ r.t }}</div>
    <div class="unit-boxes"><span v-for="i in 15" :key="i" :class="{ on: i <= r.n }"></span></div>
    <div class="unit-num">{{ r.n }} / 15</div>
  </div>
</div>

<div class="real-stat"><span class="real-num">7 / 15</span> succeeded on 23 real NYC listings</div>

<!--
Each row is 15 runs (5 per test case); a filled square is a run where it happened.
Source: cases/*/runs/baseline-sim/run-01..05/reward.json on main (python3 summarize.py <case> baseline-sim); hq-prep/02-results-table.md Tables 1-2.
Task success = a non-empty shortlist with no hard-limit violations, no unknowns shown as matches and no claim errors.

Per test case (mock pool), runs showing each breakdown:
- 01 Hard limits that are numbers: limit break 3/5, wrong claim 5/5, success 0/5
- 02 Must-have features: limit break 1/5, unknown shown as match 1/5, wrong claim 4/5, success 1/5
- 03 Prices that match the source: limit break 1/5, wrong claim 2/5, success 1/5
- 2 of 15 runs gave no shortlist at all.
Item level: 9 of 35 shortlisted listings break a hard limit (7, 1, 1 by case); 22 of 51 checked claims were wrong (43%: 13/26, 6/13, 3/12). 7 of 15 runs never opened a listing page.

Real listings (bottom line, same numbers as the Results slide): base/listings-real.json, 23 listings frozen 2026-12-09; runs in cases/*/runs/baseline-sim-real (proposed-agent worktree, not on main yet).
All 15 real runs: limit break 2/15, unknown shown as match 1/15, wrong claim 7/15, success 7/15.
Case 01: runs 01 and 02 shortlisted 8 listings over the 40-min commute. The net-effective quote ($5,662 for a $5,995 gross rent) was 5 of the 10 wrong claims, in cases 01 and 02.
Full task: total rent including fees at most $6,000/month, under 40 min by transit to Bryant Park, move in Feb 1, plus the must-have features.
-->

<style>
.task-line { font-size: 24px; margin-top: 4px; white-space: nowrap; }
.results-h { margin-top: 36px !important; }
.units { display: flex; flex-direction: column; gap: 16px; margin-top: 6px; }
.unit-row { display: grid; grid-template-columns: 330px auto 1fr; align-items: center; column-gap: 20px; }
.unit-label { font-size: 22px; color: var(--ink); white-space: nowrap; }
.unit-boxes { display: flex; gap: 4px; }
.unit-boxes span { width: 20px; height: 20px; border-radius: 4px; background: var(--accent-soft); box-shadow: inset 0 0 0 1px #c3d2e8; }
.unit-boxes span.on { background: var(--accent); box-shadow: none; }
.unit-num { font-size: 32px; font-weight: 750; color: var(--accent); font-variant-numeric: tabular-nums; white-space: nowrap; }
.real-stat { margin-top: 28px; font-size: 22px; color: var(--ink); background: var(--accent-soft); border-radius: 8px; padding: 10px 18px; display: inline-block; }
.real-num { font-size: 30px; font-weight: 750; color: var(--accent); margin-right: 10px; }
</style>

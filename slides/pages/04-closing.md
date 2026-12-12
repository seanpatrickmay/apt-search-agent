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

<div class="tk">
  <div class="tk-row">
    <div class="tk-n">1</div>
    <div><b>The baseline bent our limits and got numbers wrong</b><span>4 of 15 runs broke a hard limit; 8 of 15 got a total or commute wrong</span></div>
  </div>
  <div class="tk-row">
    <div class="tk-n">2</div>
    <div><b>Our fix: the model judges, generic code checks</b><span>Limits re-read each message, every listing re-opened, shortlist written by code</span></div>
  </div>
  <div class="tk-row">
    <div class="tk-n">3</div>
    <div><b>Task success: 4 → 15 of 15 runs on our test listings</b><span>And 7 → 14 of 15 on 100 real NYC listings. 0 limit breaks on either</span></div>
  </div>
</div>

<!--
One line each, then go to questions.
1 = the Baseline slide (cases/*/runs/baseline-sim-mlx, 15 runs on the test listings, same model build as ours).
2 = "Each breakdown → one change" and "One turn, end to end". The checks read only what the agent reads; no listing IDs or case names in the prompt or code.
3 = "Automated runs vs baseline" (test pool: baseline-sim-mlx vs proposed-sim, PR #6; real pool: baseline-real100 vs proposed-real100). Caveats if asked (Limitations slide): ours is slower on the real pool (15 vs 1.7 min per run), 3 harness versions across our test runs, one real snapshot with our own answer key, simulated user is the same 4B model, small n, grader blind spots.
-->

<style>
.tk { display: flex; flex-direction: column; gap: 22px; margin-top: 8px; }
.tk-row { display: grid; grid-template-columns: 52px 1fr; column-gap: 22px; align-items: start; padding-bottom: 20px; border-bottom: 1.5px solid var(--line); }
.tk-row:last-child { border-bottom: 0; padding-bottom: 0; }
.tk-n { width: 48px; height: 48px; border-radius: 50%; background: var(--accent); color: #fff; font-size: 24px; font-weight: 700; display: flex; align-items: center; justify-content: center; }
.tk-row b { display: block; font-size: 27px; font-weight: 700; line-height: 1.2; color: var(--ink); }
.tk-row span { display: block; font-size: 20px; line-height: 1.35; color: var(--ink); margin-top: 5px; }
</style>

---
layout: cover
names: Aahil Nishad  ·  Benjamin Tso  ·  Sean May
---

# Questions?

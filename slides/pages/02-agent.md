---
layout: rubric
section: Your agent + demo
points: 2 points + demo 1 point
---

- The changes you made to your agent and how the breakdowns informed them
- **Full credit:** the changes are clear, follow from the breakdowns, and aim for a generic solution
- 1 point if the changes are unclear or not tied to the breakdowns
- **Demo:** a short demo of your agent on one of your test cases; a recorded video is fine
- Demo has no partial credit: it must show the agent working on a test case

---

# Each breakdown → one change

<table class="map">
<thead><tr><th>Breakdown we saw</th><th>Change in our agent</th><th>Level</th></tr></thead>
<tbody>
<tr><td>“6k or under” became “slightly above target”</td><td><b>Criteria store:</b> limits re-read from every message; values you didn't type are marked <i>inferred</i></td><td><span class="lvl">Harness</span></td></tr>
<tr><td>Base rent sent as the total; 40–50 min commute sent</td><td><b>Shortlist gate:</b> code re-opens each listing: total = rent + fees, commute, beds, date</td><td><span class="lvl">Harness</span></td></tr>
<tr><td>Must-haves “unverified”, still sent</td><td>A must-have passes only with a <b>quote from the page</b>; else it's a near miss</td><td><span class="lvl">Harness</span></td></tr>
<tr><td>Recommends listings it never opened</td><td><b>Format gate</b> on every reply; each listing must be opened with <code>listings show</code></td><td><span class="lvl">Harness</span></td></tr>
<tr><td>One unit, two prices; invented numbers</td><td><b>Verified shortlist</b> written by code; both prices shown; unbacked figures removed</td><td><span class="lvl">Interface</span></td></tr>
<tr><td>111 messages, nowhere to see what matched</td><td><b>Web page:</b> map, shortlist, near misses, editable hard limits</td><td><span class="lvl">Interface</span></td></tr>
<tr><td>Limits quietly relaxed</td><td>Only the user relaxes a limit; the agent asks instead</td><td><span class="lvl">Governance</span></td></tr>
<tr><td>Model rounds and estimates fees</td><td><b>Prompt:</b> the model finds, judges, ranks and asks; code does the math</td><td><span class="lvl">Model</span></td></tr>
</tbody>
</table>

<!--
Left column = the Problem slides (Dots search, Oct 2026) and the baseline runs: 4 of 5 case-01 runs opened no listing page at all.
Code: base/harness/controls.py on the proposed-agent branch (PR #1); format gate and listings-show rule from Aahil's PR #2. Prompt: agents/proposed/system-prompt.md. Every switch is in agents/proposed/harness.json.
-->

<style>
.map { font-size: 15px; margin-top: -6px; }
.map th { font-size: 14px; text-transform: uppercase; letter-spacing: 0.05em; padding-top: 0; }
.map td { padding: 3px 14px 3px 0; vertical-align: middle; line-height: 1.25; }
.map td:first-child { color: var(--muted); width: 33%; }
.map td:last-child { width: 1%; white-space: nowrap; padding-right: 0; }
.map code { font-size: 0.85em; }
.lvl { display: inline-block; background: var(--accent-soft); color: var(--accent); font-weight: 650; font-size: 13.5px; padding: 2px 10px; border-radius: 999px; }
</style>

---

# One turn, end to end

<div class="flow">
  <div class="node" style="left:0"><b>Criteria store</b><span>limits re-read from every message</span></div>
  <div class="node" style="left:149px"><b>Agent</b><span>Qwen3.5-4B, the baseline's tools</span></div>
  <div class="node gate" style="left:298px"><b>Format gate</b><span>block well-formed? listings opened?</span></div>
  <div class="node gate" style="left:446px"><b>Shortlist gate</b><span>re-opens each page, checks every limit</span></div>
  <div class="node" style="left:595px"><b>Verified shortlist</b><span>rows written by code, not the model</span></div>
  <div class="node out" style="left:744px"><b>Web page</b><span>map, table, near misses, limits</span></div>
  <div class="arrow" style="left:124px" /><div class="arrow" style="left:273px" /><div class="arrow" style="left:422px" /><div class="arrow" style="left:570px" /><div class="arrow" style="left:719px" />
  <div class="kicker">your message ↓</div>
  <div class="loop" style="left:211px; width:149px; height:34px"><span>bad format → fix, 1 retry</span></div>
  <div class="loop" style="left:198px; width:310px; height:74px"><span>fails a limit → reason back to the agent, up to 2 rounds</span></div>
</div>

<div class="grid grid-cols-2 gap-8 mt-3">
  <div class="panel small">The agent never sees the user's screen. <strong>Every total and commute the user reads was re-checked by code</strong> against the listing page.</div>
  <div class="panel small">What fails stays visible as a <strong>near miss with the reason</strong>, so nothing is hidden and nothing is softened.</div>
</div>

<!--
This is Controls.turn() in base/harness/controls.py. The agent's own notes (why a place fits, tradeoffs) are kept; any dollar or minute figure in them that no source backs is dropped.
-->

<style>
.flow { position: relative; width: 868px; height: 262px; margin-top: 26px; }
.node { position: absolute; top: 26px; width: 124px; height: 124px; overflow: hidden; border: 2px solid var(--line); border-radius: 10px; background: #fff; padding: 9px 9px; display: flex; flex-direction: column; gap: 6px; }
.node b { font-size: 16px; line-height: 1.2; }
.node span { font-size: 13.5px; line-height: 1.3; color: var(--muted); }
.node.gate { border-color: var(--accent); background: var(--accent-soft); }
.node.gate b { color: var(--accent); }
.node.out { border-color: var(--accent); background: var(--accent); }
.node.out b, .node.out span { color: #fff; }
.arrow { position: absolute; top: 87px; width: 25px; height: 2px; background: var(--muted); }
.arrow::after { content: ''; position: absolute; right: -1px; top: -5px; border: 6px solid transparent; border-left: 8px solid var(--muted); border-right: 0; }
.kicker { position: absolute; top: 0; left: 0; font-size: 14px; color: var(--muted); }
.loop { position: absolute; top: 150px; border: 2px dashed var(--accent); border-top: 0; border-radius: 0 0 10px 10px; }
.loop::before { content: ''; position: absolute; left: -7px; top: -2px; border: 6px solid transparent; border-bottom: 8px solid var(--accent); border-top: 0; }
.loop span { position: absolute; left: 16px; top: calc(100% + 5px); white-space: nowrap; line-height: 1.2; font-size: 14.5px; font-weight: 600; color: var(--accent); }
</style>

---

# What the user sees

<div class="grid grid-cols-[1.75fr_1fr] gap-7 items-start">
<div>
  <div class="shot-label">Web mode, case 01, before the first message</div>
  <div class="ui-shot">
    <img src="/agent-web-ui.png" alt="The proposed agent's web page: map, shortlist table, 'Your hard limits' panel, chat, and an I'm done button" />
    <i class="pin" style="left:93%; top:8.5%">1</i>
    <i class="pin" style="left:38%; top:43.5%">2</i>
    <i class="pin" style="left:24%; top:61%">3</i>
    <i class="pin" style="left:77%; top:58%">4</i>
  </div>
</div>
<div>
  <ol class="callouts">
    <li><b>Your hard limits.</b> Editable. An edit overrides the chat and re-checks every listing.</li>
    <li><b>Map pins:</b> meets every limit · can't confirm a must-have · breaks a limit.</li>
    <li><b>Shortlist.</b> Totals and commutes come from the page. Misses keep their reason.</li>
    <li><b>Chat</b> with the agent: its judgement, with no unchecked numbers.</li>
  </ol>
</div>
</div>

<!--
base/ui on the proposed-agent branch, served by base/harness/web.py: ./run.sh <case> web <run> proposed, then http://localhost:8080. The baseline gets the same page with the chat only.
Screenshot from the build smoke test. The demo shows it filled in.
-->

<style>
.ui-shot { position: relative; }
.ui-shot img { display: block; width: 100%; border: 1px solid var(--line); border-radius: 4px; }
.pin { position: absolute; width: 26px; height: 26px; border-radius: 50%; background: var(--accent); color: #fff; font-style: normal; font-weight: 700; font-size: 15px; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 0 3px #fff; }
.callouts { list-style: none; counter-reset: c; padding: 0 !important; margin-top: 22px !important; }
.callouts li { counter-increment: c; position: relative; padding-left: 38px !important; margin-bottom: 16px !important; font-size: 18px; line-height: 1.35; }
.callouts li::before { content: counter(c); position: absolute; left: 0; top: 0; width: 26px; height: 26px; border-radius: 50%; background: var(--accent); color: #fff; font-weight: 700; font-size: 15px; display: flex; align-items: center; justify-content: center; }
</style>

---

# Generic, not hardcoded

<div class="grid grid-cols-[1.1fr_1fr] gap-10 items-start">
<div>
  <h3>What the checks can read</h3>
  <div class="sides">
    <div class="side yes">
      <div class="side-head">Same as the agent</div>
      <div><code>listings show &lt;ID&gt;</code> page text</div>
      <div><code>commute &lt;ID&gt;</code> transit time</div>
      <div>the user's own messages</div>
    </div>
    <div class="side no">
      <div class="side-head">Never</div>
      <div><s>the listing pool file</s></div>
      <div><s>the case files and answer key</s></div>
      <div><s>the grader</s></div>
    </div>
  </div>
</div>
<div>
  <h3>Why it carries over</h3>
  <ul class="why">
    <li>Checks read the <strong>page's structure</strong> (“Rent:”, “Required monthly fees:”), like real listing fine print</li>
    <li><strong>No listing IDs, addresses or case names</strong> in the prompt or the checks</li>
    <li><strong>Same model and tools</strong> as the baseline. Each change is a switch in <code>harness.json</code></li>
  </ul>
</div>
</div>

<div class="panel mt-6 text-center"><strong>Any renter's limits work the same way:</strong> say them in chat or type them into the panel, and every listing is checked against them.</div>

<!--
The checks call the same listing site the agent's tools use (controls.py read_listing: /show/<ID> and /commute/<ID>), tagged so the grader doesn't count them as the agent opening a page. The case files, the pool and the grader are chmod 700 in the container.
Hardcoding grep over agents/proposed and controls.py: the only hits are a code comment and "office at Bryant Park" in the commute tool's description, which the baseline prompt has too.
-->

<style>
.sides { display: grid; grid-template-columns: 1fr 1fr; gap: 0; margin-top: 8px; border-radius: 10px; overflow: hidden; border: 2px solid var(--line); }
.side { padding: 14px 16px; display: flex; flex-direction: column; gap: 9px; font-size: 17px; line-height: 1.3; }
.side.yes { background: var(--accent-soft); }
.side.no { background: #f5f6f8; color: var(--muted); border-left: 3px solid var(--ink); }
.side-head { font-size: 14px; font-weight: 650; text-transform: uppercase; letter-spacing: 0.06em; color: var(--accent); }
.side.no .side-head { color: var(--ink); }
.side code { font-size: 0.82em; background: #fff; }
.why li { font-size: 19px; margin-bottom: 12px; line-height: 1.35; }
.why code { font-size: 0.8em; }
</style>

---
layout: placeholder
section: Your agent
hint: "Recorded clip: our agent on one test case (slides/public/demo.mp4)"
---

# Demo

<!--
How to embed the demo. Put the clip at slides/public/demo.mp4, delete the hint: line above,
and uncomment one of these (they render in place of the dashed box):

<video src="/demo.mp4" controls class="w-full h-[380px] rounded" />

<iframe src="https://www.youtube.com/embed/VIDEO_ID" class="w-full h-[380px]" />
-->

<!--
Video doesn't play in the PDF export. For the PDF, keep a still frame and a link to the clip on this slide.
-->

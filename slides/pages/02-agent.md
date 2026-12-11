---
layout: rubric
hide: true
section: Your agent + demo
points: 2 points + demo 1 point
---

- The changes you made to your agent and how the breakdowns informed them
- **Full credit:** the changes are clear, follow from the breakdowns, and aim for a generic solution
- 1 point if the changes are unclear or not tied to the breakdowns
- **Demo:** a short demo of your agent on one of your test cases; a recorded video is fine
- Demo has no partial credit: it must show the agent working on a test case

---

# Eight breakdowns

<div class="board">
  <div class="col">
    <div class="group">
      <div class="ghead">Model</div>
      <div class="notes one">
        <div class="note">Rounded rents, guessed fees</div>
      </div>
    </div>
    <div class="group">
      <div class="ghead">Harness</div>
      <div class="notes two">
        <div class="note">“Under 6k” drifted upward</div>
        <div class="note">Base rent sent as the total</div>
        <div class="note">Unverified must&#8209;haves sent</div>
        <div class="note">Recommended unopened listings</div>
      </div>
    </div>
  </div>
  <div class="col">
    <div class="group">
      <div class="ghead">Interface</div>
      <div class="notes one">
        <div class="note">One unit, two prices</div>
        <div class="note">111 messages, no overview</div>
      </div>
    </div>
    <div class="group">
      <div class="ghead">Governance</div>
      <div class="notes one">
        <div class="note">Limits quietly relaxed</div>
      </div>
    </div>
  </div>
</div>

<!--
Breakdowns = the Problem slides (Dots search, Oct 2026) and the baseline runs: 4 of 5 case-01 runs opened no listing page at all.
Grouped by the four control-plane layers (Model, Harness, Interface, Governance) so each breakdown maps directly to the layer that can fix it.
-->

<style>
.board { display: grid; grid-template-columns: 1.55fr 1fr; gap: 30px; margin-top: 4px; }
.board .col { display: flex; flex-direction: column; gap: 24px; }
.ghead { font-size: 15px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.07em; color: var(--accent); margin-bottom: 10px; line-height: 1.2; }
.notes { display: grid; gap: 16px; grid-auto-rows: 98px; }
.notes.two { grid-template-columns: 1fr 1fr; }
.note {
  background: #fff6c9;
  border-radius: 3px;
  padding: 14px 18px;
  box-shadow: 0 1px 2px rgba(0,0,0,.13), 0 4px 10px rgba(0,0,0,.07);
  display: flex;
  align-items: center;
  font-size: 21px;
  font-weight: 650;
  color: var(--ink);
  line-height: 1.25;
}
.note:nth-child(odd) { transform: rotate(-0.6deg); }
.note:nth-child(even) { transform: rotate(0.5deg); }
</style>

---

# Each breakdown → one change

<div class="board">
  <div class="col">
    <div class="group">
      <div class="ghead">Model</div>
      <div class="notes one">
        <div class="change"><b>Model judges; code does the math</b></div>
      </div>
    </div>
    <div class="group">
      <div class="ghead">Harness</div>
      <div class="notes two">
        <div class="change"><b>Limits re-read every message</b></div>
        <div class="change"><b>Code re-checks every listing</b></div>
        <div class="change"><b>Must-haves need a quote from the&nbsp;page</b></div>
        <div class="change"><b>Every listing must be opened</b></div>
      </div>
    </div>
  </div>
  <div class="col">
    <div class="group">
      <div class="ghead">Interface</div>
      <div class="notes one">
        <div class="change"><b>Shortlist written by code</b></div>
        <div class="change"><b>Web page: map, shortlist,&nbsp;limits</b></div>
      </div>
    </div>
    <div class="group">
      <div class="ghead">Governance</div>
      <div class="notes one">
        <div class="change"><b>Only the user relaxes a&nbsp;limit</b></div>
      </div>
    </div>
  </div>
</div>

<!--
Code: base/harness/controls.py on the proposed-agent branch (PR #1); format gate and listings-show rule from Aahil's PR #2. Prompt: agents/proposed/system-prompt.md. Every switch is in agents/proposed/harness.json.
If asked whether it's overfit: the checks read only what the agent reads (listings show / commute pages, the user's messages), never the pool, case files, answer key or grader (chmod 700 in the container). No listing IDs, addresses or case names in the prompt or checks. Same model (Qwen3.5-4B) and tools as the baseline, but not the same build: the baseline ran Q4_K_M on llama.cpp, ours nvfp4 on MLX (see Limitations).
-->

<style>
.board { display: grid; grid-template-columns: 1.55fr 1fr; gap: 30px; margin-top: 4px; }
.board .col { display: flex; flex-direction: column; gap: 24px; }
.ghead { font-size: 15px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.07em; color: var(--accent); margin-bottom: 10px; line-height: 1.2; }
.notes { display: grid; gap: 16px; grid-auto-rows: 98px; }
.notes.two { grid-template-columns: 1fr 1fr; }
.change {
  background: var(--accent-soft);
  border: 1px solid #c9daf2;
  border-left: 4px solid var(--accent);
  border-radius: 5px;
  padding: 14px 18px 14px 16px;
  box-shadow: 0 1px 2px rgba(23,87,172,.08), 0 3px 8px rgba(23,87,172,.05);
  display: flex;
  align-items: center;
  gap: 10px;
  line-height: 1.24;
}
.change::before {
  content: '→';
  color: var(--accent);
  font-size: 21px;
  font-weight: 700;
  flex: none;
}
.change b {
  font-size: 20.5px;
  font-weight: 650;
  color: var(--ink);
}
</style>

---

# One turn, end to end

<svg class="turn" viewBox="0 0 868 400" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#3b4350"/></marker>
    <marker id="ahb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#1757ac"/></marker>
  </defs>
  <rect class="zone" x="96" y="0" width="580" height="130" rx="12"/>
  <text class="zlabel" x="112" y="24">MODEL</text>
  <rect class="zone" x="96" y="200" width="580" height="200" rx="12"/>
  <text class="zlabel" x="112" y="380">HARNESS · CODE CHECKS</text>
  <rect class="box" x="108" y="36" width="556" height="82" rx="10"/>
  <text class="t" x="126" y="65">Agent · Qwen3.5-4B</text>
  <text class="s" x="126" y="89">Searches and opens listings with the baseline's tools,</text>
  <text class="s" x="126" y="109">then writes its picks and why they fit.</text>
  <rect class="box user" x="0" y="230" width="86" height="100" rx="10"/>
  <text class="t c u" x="43" y="276">User</text>
  <text class="t c u" x="43" y="296">message</text>
  <rect class="box" x="108" y="216" width="124" height="128" rx="10"/>
  <text class="t" x="120" y="244">Criteria</text><text class="t" x="120" y="265">store</text>
  <text class="s" x="120" y="292">re-reads your</text><text class="s" x="120" y="310">limits from</text><text class="s" x="120" y="328">every message</text>
  <rect class="box" x="252" y="216" width="124" height="128" rx="10"/>
  <text class="t" x="264" y="244">Format</text><text class="t" x="264" y="265">gate</text>
  <text class="s" x="264" y="292">is the reply</text><text class="s" x="264" y="310">well-formed?</text><text class="s" x="264" y="328">picks opened?</text>
  <rect class="box" x="396" y="216" width="124" height="128" rx="10"/>
  <text class="t" x="408" y="244">Shortlist</text><text class="t" x="408" y="265">gate</text>
  <text class="s" x="408" y="292">re-opens each</text><text class="s" x="408" y="310">page, checks</text><text class="s" x="408" y="328">every limit</text>
  <rect class="box" x="540" y="216" width="124" height="128" rx="10"/>
  <text class="t" x="552" y="244">Verified</text><text class="t" x="552" y="265">shortlist</text>
  <text class="s" x="552" y="292">rows written</text><text class="s" x="552" y="310">by code, not</text><text class="s" x="552" y="328">the model</text>
  <rect class="box out" x="692" y="0" width="176" height="400" rx="12"/>
  <text class="zlabel" x="708" y="24">INTERFACE</text>
  <text class="t big" x="708" y="58">Web page</text>
  <text class="s" x="708" y="82">map, shortlist,</text><text class="s" x="708" y="100">near misses, limits</text>
  <line class="rule" x1="708" y1="122" x2="852" y2="122"/>
  <text class="k" x="708" y="160">Every total and</text><text class="k" x="708" y="184">commute shown</text><text class="k" x="708" y="208">was re-checked</text><text class="k" x="708" y="232">by code.</text>
  <text class="k" x="708" y="292">Failures stay</text><text class="k" x="708" y="316">visible as near</text><text class="k" x="708" y="340">misses, with</text><text class="k" x="708" y="364">the reason.</text>
  <line class="fwd" x1="86" y1="280" x2="106" y2="280"/>
  <line class="fwd" x1="232" y1="280" x2="250" y2="280"/>
  <line class="fwd" x1="376" y1="280" x2="394" y2="280"/>
  <line class="fwd" x1="520" y1="280" x2="538" y2="280"/>
  <line class="fwd" x1="664" y1="280" x2="690" y2="280"/>
  <line class="fwd" x1="170" y1="216" x2="170" y2="120"/>
  <text class="a" x="178" y="162">limits +</text><text class="a" x="178" y="180">message</text>
  <line class="fwd" x1="282" y1="118" x2="282" y2="214"/>
  <text class="a" x="290" y="162">reply</text>
  <line class="back" x1="346" y1="216" x2="346" y2="120"/>
  <text class="b" x="354" y="160">bad format:</text><text class="b" x="354" y="178">fix it, 1 retry</text>
  <line class="back" x1="490" y1="216" x2="490" y2="120"/>
  <text class="b" x="498" y="152">under 3 pass:</text><text class="b" x="498" y="169">reasons back,</text><text class="b" x="498" y="186">up to 2 rounds</text>
</svg>

<!--
This is Controls.turn() in base/harness/controls.py (proposed-agent branch); the numbers are agents/proposed/harness.json.
The user's message goes to the criteria store first: the hard limits are re-extracted from every user message (a later message wins), and the agent gets them attached to the message.
Format gate: if the reply's SHORTLIST block is malformed, or it recommends a listing it never opened with listings show, the agent is asked to fix it once (format_retries = 1), with a 90 s time limit on that retry (retry_timeout_s; on a timeout the turn carries on with the earlier reply). The gate only checks replies that recommend listings (looks_like_recommendation(), PR #5): a SHORTLIST line, a pipe row starting with a listing ID, or an ID with a $ amount or "N min" within three lines. Answers like "what's the next step?" are left alone. The user never sees the rejected draft.
Shortlist gate: code re-opens each proposed listing and checks total (rent + required fees), commute, beds, move-in and must-haves. If fewer than 3 listings pass (min_matches), the pass/fail reasons go back to the agent to find more, up to 2 rounds (revise_rounds).
Then code writes the shortlist rows and the near-miss list. The agent's own notes (why a place fits, tradeoffs) are kept; any dollar or minute figure in them that no source backs is dropped.
Model vs code, if asked: the agent is the only part that searches and decides. The criteria extraction and the must-have judge use the same base model with structured output (the judge's quote must appear on the page word for word); every limit comparison and all the math is code.
-->

<style>
.turn { display: block; width: 100%; height: auto; margin-top: -2px; font-family: var(--font); }
.turn .zone { fill: #f5f7fa; stroke: var(--line); stroke-width: 1.5; }
.turn .zlabel { font-size: 13px; font-weight: 700; letter-spacing: 0.07em; fill: var(--accent); }
.turn .box { fill: #fff; stroke: #aeb8c6; stroke-width: 1.5; }
.turn .box.user { stroke: var(--ink); stroke-width: 2; }
.turn .box.out { stroke: var(--accent); stroke-width: 2.5; }
.turn .t { font-size: 17.5px; font-weight: 650; fill: var(--ink); }
.turn .t.big { font-size: 21px; }
.turn .c { text-anchor: middle; }
.turn .u { font-size: 15.5px; }
.turn .s { font-size: 14.5px; fill: var(--ink); }
.turn .k { font-size: 16.5px; font-weight: 650; fill: var(--ink); }
.turn .rule { stroke: var(--line); stroke-width: 1.5; }
.turn .fwd { stroke: #3b4350; stroke-width: 2; marker-end: url(#ah); }
.turn .back { stroke: var(--accent); stroke-width: 2.2; stroke-dasharray: 6 4; marker-end: url(#ahb); }
.turn .a { font-size: 14px; font-weight: 600; fill: #3b4350; }
.turn .b { font-size: 14.5px; font-weight: 650; fill: var(--accent); }
</style>

---

# What the user sees

<div class="ui-wrap">
  <div class="ui-shot">
    <img src="/agent-web-ui.png" alt="The proposed agent's simplified web UI in web mode, case 03: map with pass and office pins, Verified Shortlist with rent and fee breakdowns and resolved price conflict, Hard Limits panel, quiet tool activity bar, and chat" />
    <i class="pin" style="left:71.5%; top:2.2%">1</i>
    <i class="pin" style="left:33.5%; top:18%">2</i>
    <i class="pin" style="left:33%; top:31.5%">3</i>
    <i class="pin" style="left:60%; top:41%">4</i>
  </div>
  <ol class="callouts">
    <li><b>Your hard limits</b></li>
    <li><b>Map pins</b></li>
    <li><b>Shortlist</b></li>
    <li><b>Chat</b></li>
  </ol>
</div>

<!--
Web mode, case 03, after the first search on the simplified web UI (base/ui).
Served by base/harness/web.py: ./run.sh <case> web <run> proposed, then http://localhost:8080. The baseline gets the same page with the chat only.
1 Your hard limits: editable; an edit overrides the chat and re-checks every listing.
2 Map pins: meets every limit / can't confirm a must-have / breaks a limit.
3 Shortlist: totals and commutes come from the page; misses keep their reason.
4 Chat: the agent's judgement, with no unchecked numbers.
-->

<style>
.ui-wrap { display: grid; grid-template-columns: 632px 1fr; gap: 24px; height: 395px; margin-top: -4px; }
.ui-shot { position: relative; height: 395px; }
.ui-shot img { display: block; height: 100%; width: 100%; object-fit: contain; object-position: left top; border: 1px solid var(--line); border-radius: 4px; }
.pin { position: absolute; width: 30px; height: 30px; border-radius: 50%; background: var(--accent); color: #fff; font-style: normal; font-weight: 700; font-size: 17px; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 0 3px #fff; }
.callouts { list-style: none; counter-reset: c; padding: 0 !important; margin: 0 !important; display: flex; flex-direction: column; justify-content: space-around; height: 100%; }
.callouts li { counter-increment: c; position: relative; padding-left: 44px !important; margin: 0 !important; font-size: 22px; white-space: nowrap; line-height: 1.25; }
.callouts li::before { content: counter(c); position: absolute; left: 0; top: 50%; transform: translateY(-50%); width: 34px; height: 34px; border-radius: 50%; background: var(--accent); color: #fff; font-weight: 700; font-size: 18px; display: flex; align-items: center; justify-content: center; }
</style>

---

# Demo

<video src="/demo.mp4" controls poster="/demo-still.png" class="block mx-auto h-[370px] rounded-[10px] shadow-lg" />

<p class="text-center text-[18px] opacity-70 mt-2">Our agent on test case 03 (prices match the source) · waits sped up 41×</p>

<!--
Clip is in public/demo.mp4 (75.8 s, H.264 1440x900, recorded 2026-12-11 on the simplified web UI with Case 03: <= $6,000/mo total incl. fees, < 40 min commute to Bryant Park, 3+ BR, Feb 1, plus live budget edit $6,000 -> $5,500). Old instructions kept for reference:
1. Save the clip as slides/public/demo.mp4 and a frame from it as slides/public/demo-still.png.
2. Add src="/demo-still.png" to the DemoFrame above, so the PDF shows the real frame under the play button.
3. For the live talk, swap the DemoFrame for the clip (same size):
   <video src="/demo.mp4" controls poster="/demo-still.png" class="block mx-auto h-[360px] rounded-[10px]" />
   or a YouTube embed: <iframe src="https://www.youtube.com/embed/VIDEO_ID" class="block mx-auto w-[640px] h-[360px]" />
Then change the caption to the case it shows (01, 02 or 03).
-->

<!--
Demo: our agent on one test case (rubric: a recorded video is fine, no partial credit; it must show the agent working on a test case). Video doesn't play in the PDF export, so the PDF shows the still frame; keep a link to the clip handy.
-->

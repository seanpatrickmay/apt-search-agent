#!/usr/bin/env python3
"""Offline checks for the format gate in base/harness/controls.py. No Ollama, no mock site.

  python3 tests/check_format_gate.py        # from the repo root

Also replays the assistant replies saved in cases/*/runs/*/transcript.jsonl through the gate and prints how many
it would have sent back (information only: those runs predate the gate).
"""
import glob
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "base", "harness"))
import controls as C  # noqa: E402

failures = []


def expect(name, ok, detail=""):
    print(f"{'ok  ' if ok else 'FAIL'} {name}{'' if ok else '  ' + str(detail)}")
    if not ok:
        failures.append(name)


def block(*rows, start="SHORTLIST", end="END SHORTLIST"):
    return "\n".join([start, *rows, end])


GOOD = block("L07 | $4,300 | 25 min | Bright corner unit with a new kitchen, a bit far from the park",
             "L12 | $4,550 | 31 min | Quiet street and in-unit laundry, but the second bedroom is small")
PROSE = "I found two that fit.\n\n"

# --- 1. what passes -------------------------------------------------------------------------------------------
expect("well-formed block passes", C.format_problems(PROSE + GOOD) == [], C.format_problems(PROSE + GOOD))
expect("no listing ID: exempt (clarifying question)", C.format_problems("What is your budget, all in?") == [])
expect("no listing ID: exempt (empty SHORTLIST not needed)", C.format_problems("Nothing matched. Want to raise the budget?") == [])
variants = {
    "bold row": block("**L07** | **$4,300** | **25 min** | Bright corner unit with a new kitchen"),
    "bullet row": block("- L07 | $4,300 | 25 min | Bright corner unit with a new kitchen"),
    "table row": block("| L07 | $4,300 | 25 min | Bright corner unit with a new kitchen |"),
    "table with header": block("| ID | Total | Commute | Note |", "|---|---|---|---|",
                               "| L07 | $4,300 | 25 min | Bright corner unit with a new kitchen |"),
    "bold markers": block("L07 | $4,300 | 25 min | Bright corner unit with a new kitchen",
                          start="**SHORTLIST**", end="**END SHORTLIST**"),
    "lowercase markers": block("L07 | $4,300 | 25 min | Bright corner unit with a new kitchen",
                               start="shortlist", end="end shortlist"),
    "no space after $": block("L07 | $4300 | 25min | Bright corner unit with a new kitchen"),
    "total with breakdown": block("L07 | $4,300 total (rent $4,000 + fee $300) | 25 min | Bright corner unit with a new kitchen"),
}
for name, text in variants.items():
    expect(f"accepted variant: {name}", C.format_problems(PROSE + text) == [], C.format_problems(PROSE + text))

# --- 2. what is rejected, with a specific reason ----------------------------------------------------------------
bad = {
    "no SHORTLIST line": ("L07 | $4,300 | 25 min | Bright corner unit with a new kitchen", "no SHORTLIST line"),
    "no END SHORTLIST": ("SHORTLIST\nL07 | $4,300 | 25 min | Bright corner unit with a new kitchen", "no END SHORTLIST"),
    "SHORTLIST inside a sentence": ("My shortlist: L07 | $4,300 | 25 min | Bright corner unit with a new kitchen\n"
                                   "END SHORTLIST", "no SHORTLIST line"),
    "empty block": ("L07 looks good to me.\n" + block(), "no rows"),
    "row without $": (block("L07 | 25 min | Bright corner unit with a new kitchen"), "L07: missing a $ monthly total"),
    "row without min": (block("L07 | $4,300 | Bright corner unit with a new kitchen"), "L07: missing the commute"),
    "row with short note": (block("L07 | $4,300 | 25 min | nice"), "L07: missing a note"),
    "row without pipes": (block("L07 looks great at $4,300 and 25 min with a lovely kitchen"), "must start with the listing ID"),
    "numbered row": (block("1. L07 | $4,300 | 25 min | Bright corner unit with a new kitchen"), "must start with the listing ID"),
}
for name, (text, want) in bad.items():
    got = C.format_problems(PROSE + text)
    expect(f"rejected: {name}", any(want in p for p in got), got)
two = C.format_problems(block("L07 | $4,300 | 25 min | nice", "L12 | 25 min | Quiet street and in-unit laundry, small bedroom"))
expect("every bad row is named", any(p.startswith("L07") for p in two) and any(p.startswith("L12") for p in two), two)
expect("feedback names the problem and restates the template",
       "L07" in C.format_feedback(["L07: missing a $ monthly total"]) and "END SHORTLIST" in C.format_feedback(["x"]))

# --- 3. the web page renders every accepted reply as before ------------------------------------------------------
# The page shows keep_prose() in the chat and agent_notes() in the table's Note column. For every accepted reply:
# the block and rows are gone from the chat text, each listing has a note, and candidates() finds exactly the rows.
accepted = {"standard": PROSE + GOOD, **{k: PROSE + v for k, v in variants.items()}}
for name, text in accepted.items():
    ids = C.ID_RE.findall(text)
    results = {i: {"status": "pass", "id": i} for i in ids}
    shown, _ = C.keep_prose(text, results, {})
    notes = C.agent_notes(text)
    ok = (not C.ID_RE.search(shown) and "SHORTLIST" not in shown.upper() and "|" not in shown
          and set(notes) == set(dict.fromkeys(ids)) and C.candidates(text) == list(dict.fromkeys(ids)))
    expect(f"page parses it like a normal reply: {name}", ok, {"shown": shown, "notes": notes, "cands": C.candidates(text)})

# --- 4. speed ------------------------------------------------------------------------------------------------------
long_reply = ("Long prose about the neighbourhood and the tradeoffs here. " * 400) + "\n" + GOOD
t = time.perf_counter()
for _ in range(200):
    C.format_problems(long_reply)
per_call_ms = (time.perf_counter() - t) / 200 * 1000
expect(f"fast on a {len(long_reply):,}-character reply ({per_call_ms:.3f} ms)", per_call_ms < 5, per_call_ms)

# --- 5. replay of saved runs (information only) ----------------------------------------------------------------------
seen = rejected = 0
for path in sorted(glob.glob(os.path.join(ROOT, "cases", "*", "runs", "*", "*", "transcript.jsonl"))):
    for line in open(path):
        e = json.loads(line)
        if e.get("role") == "assistant" and C.ID_RE.search(e.get("text", "")):
            seen += 1
            rejected += bool(C.format_problems(e["text"]))
print(f"info: {rejected} of {seen} saved replies that name a listing would be sent back by the gate "
      f"(the baseline prompt has no required format, and these runs predate the gate)")

# --- 6. the gate inside Controls.turn(), with a stub agent and the mock site (no model needed) -------------------------
import subprocess  # noqa: E402
import tempfile  # noqa: E402
import urllib.request  # noqa: E402


def site_up():
    try:
        urllib.request.urlopen(C.SITE + "/search?area=__ping__", timeout=1)
        return True
    except Exception:
        return False


site = None
if not site_up():
    site = subprocess.Popen([sys.executable, os.path.join(ROOT, "base", "site", "server.py")], stdout=subprocess.DEVNULL,
                            env={**os.environ, "LISTINGS_POOL": os.path.join(ROOT, "base", "listings.json"),
                                 "TOOL_LOG": os.path.join(tempfile.gettempdir(), "format_gate_tool_log.jsonl")})
    for _ in range(50):
        if site_up():
            break
        time.sleep(0.1)

if not site_up():
    print("skip: mock site not reachable; skipping the Controls.turn() checks")
else:
    C.extract_criteria = lambda texts, prev: ({"max_total_monthly": 9000, "max_commute_min": 60, "min_beds": 1}, {})
    NOTE1, NOTE2 = "Sunny corner unit with a private balcony", "Walk-up near the train with basement laundry"
    GOOD_REPLY = f"Two fit well.\n\nSHORTLIST\nL01 | $5,400 | 34 min | {NOTE1}\nL02 | $6,050 | 12 min | {NOTE2}\nEND SHORTLIST"
    BAD_REPLY = f"Two fit well.\n\nL01 | $5,400 | 34 min\n{NOTE1}\nL02 | $6,050 | 12 min\n{NOTE2}"

    def run(replies, **cfg):
        """Drive one turn with a stub agent that returns `replies` in order. Returns what the page would show."""
        out = tempfile.mkdtemp()
        ctl = C.Controls({"revise_rounds": 2, "min_matches": 1, "format_retries": 1, **cfg}, out, lambda *a: None)
        seen, queue = [], list(replies)
        reply = ctl.turn("3 bedroom under 9k", lambda m: (seen.append(m), queue.pop(0))[1])
        gate = [json.loads(l) for l in open(os.path.join(out, "gate_log.jsonl"))]
        listings = [(r["id"], r["status"], r["total"], r["commute_min"], r["note"]) for r in ctl.state()["listings"]]
        return {"calls": len(seen), "msgs": seen, "reply": reply, "display": ctl.last_display, "listings": listings,
                "gate": gate}

    good = run([GOOD_REPLY])
    expect("turn: a well-formed reply costs one agent call", good["calls"] == 1, good["calls"])
    expect("turn: a well-formed reply logs no format rejection", not any("format_rejected" in g for g in good["gate"]))
    expect("turn: the table has both notes", [x[4] for x in good["listings"]] == [NOTE1, NOTE2], good["listings"])

    fixed = run([BAD_REPLY, GOOD_REPLY])
    expect("turn: a bad reply is sent back exactly once", fixed["calls"] == 2, fixed["calls"])
    expect("turn: the agent is told what was wrong", fixed["msgs"][1].startswith("[Harness format check")
           and "no SHORTLIST line" in fixed["msgs"][1], fixed["msgs"][1][:200])
    expect("turn: the rejection is logged", any(g.get("format_rejected") for g in fixed["gate"]), fixed["gate"])
    expect("turn: the page's chat text is the same as for a reply that was right first time",
           fixed["display"] == good["display"], (fixed["display"], good["display"]))
    expect("turn: the page's table is the same as for a reply that was right first time",
           fixed["listings"] == good["listings"], (fixed["listings"], good["listings"]))

    stubborn = run([BAD_REPLY, BAD_REPLY])
    expect("turn: a stubborn model gets one retry, then the turn continues", stubborn["calls"] == 2, stubborn["calls"])
    expect("turn: ...and the unfixed reply is logged", any(g.get("format_unfixed") for g in stubborn["gate"]), stubborn["gate"])

    off = run([BAD_REPLY], format_gate=False)
    expect("turn: format_gate=false turns it off", off["calls"] == 1 and not any("format_rejected" in g for g in off["gate"]))

    revise = run([GOOD_REPLY, BAD_REPLY, GOOD_REPLY], min_matches=3)  # 2 pass < 3, so the harness asks for more
    expect("turn: the revise-round reply is gated too", revise["calls"] == 3
           and any(g.get("format_rejected") and g.get("round") == 1 for g in revise["gate"]), (revise["calls"], revise["gate"]))
    expect("turn: a format retry does not use up a revise round", revise["calls"] == 3 and "[Harness check" in revise["msgs"][1]
           and revise["msgs"][2].startswith("[Harness format check"), revise["msgs"][1:])
    if site:
        site.terminate()

print()
print(f"{len(failures)} failure(s)" if failures else "all checks passed")
sys.exit(1 if failures else 0)

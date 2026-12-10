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

# --- 2b. the correction shows the agent its own rows, already in shape (replies the 4B model really sent) ---------------
NO_MARKERS = ("**L07** | $4,300/mo total | 38 min | Crown Heights, best value\n"
              "**L13** | $4,200/mo total | 36 min | Washington Heights, top budget\n"
              "**L03** | $5,900/mo total | 22 min | Long Island City, shortest commute")
NO_END = ("The commute times confirm my assessment.\n\n## SHORTLIST\n"
          "**L07 | $4,300/mo total | 38 min** | Spacious Crown Heights loft with new kitchen; best value by far\n"
          "**L13 | $4,200/mo total | 36 min** | Renovated Washington Heights 3BR with a park-view balcony")
for name, reply in (("no markers", NO_MARKERS), ("no END SHORTLIST", NO_END)):
    rows = C.suggested_rows(reply)
    fixed_reply = "SHORTLIST\n" + "\n".join(rows) + "\nEND SHORTLIST"
    expect(f"suggestion from a reply with {name} passes the gate", C.format_problems(fixed_reply) == [],
           (rows, C.format_problems(fixed_reply)))
    expect(f"suggestion keeps the agent's own figures and note ({name})",
           rows[0].startswith("L07 | $4,300 | 38 min | ") and len(rows) == len(C.candidates(reply)), rows)
    msg = C.format_feedback(C.format_problems(reply), (), rows)
    expect(f"correction ends with the finished block ({name})", msg.endswith("SHORTLIST\n" + "\n".join(rows) + "\nEND SHORTLIST"),
           msg[-300:])
partial = C.suggested_rows("L05 looks fine\nL06 | 21 min | a quiet street near the park")
expect("what the agent didn't give is left as a placeholder", partial[0].startswith("L05 | $<total monthly cost> | <N> min | ")
       and partial[1].startswith("L06 | $<total monthly cost> | 21 min | "), partial)
expect("a copied-over placeholder is rejected",
       any("placeholders" in p for p in C.format_problems(block(*partial))), C.format_problems(block(*partial)))

# The correction must never hand back a row the gate itself would reject for a reason other than an unfilled <...>.
# Real case: case 02 run-03 sent bullets with 3-word quotes as notes; they were suggested back as ready, copied, and rejected.
QUOTES = ('Confirmed. Here is what each listing shows:\n\n* **L01**: "Washer/dryer in unit"\n'
          '* **L03**: "in-unit washer/dryer"\n* **L08**: "In-unit washer/dryer, private terrace"\n'
          '* **L18**: "in-unit washer/dryer and a private balcony"')
for name, reply in (("bullet quotes (case 02 run-03)", QUOTES), ("no markers", NO_MARKERS), ("no END SHORTLIST", NO_END),
                    ("no figures at all", "L05 looks fine\nL06 | 21 min | a quiet street near the park")):
    for row in C.suggested_rows(reply):
        problems = C.format_problems(block(row))
        only_placeholder = all("placeholders" in p for p in problems)
        expect(f"suggested row is ready or says what to fill in ({name}: {row[:40]}...)", only_placeholder, problems)
rows = C.suggested_rows(QUOTES)
expect("a short quote is kept and told to be extended",
       rows[0] == 'L01 | $<total monthly cost> | <N> min | "Washer/dryer in unit" ' + C.NOTE_MORE, rows[0])
expect("a long enough note is handed back as it is", not any(C.NOTE_MORE in r for r in rows[2:]), rows)
filled = [r.replace("$<total monthly cost>", "$5,400").replace("<N> min", "34 min").replace(C.NOTE_MORE, "so it has its own machines")
          for r in rows]
expect("once the agent fills the gaps the block passes", C.format_problems(block(*filled)) == [], C.format_problems(block(*filled)))
expect("the correction says to replace the <...> parts", "Replace any <...> part with real words" in C.format_feedback(["x"], (), rows))

# --- 2c. replies that only mention a listing in passing are not recommendations (case 02, "what's the next step?") ----
NEXT_STEP = ("Great! Here are your options to move forward:\n\n"
             "1. **Schedule viewings** - Contact the property managers directly from each listing to book an appointment.\n"
             "2. **Apply for apartments** - Submit applications and start the screening process (3-5 business days).\n"
             "4. **Start with one building** - Pick the top 2-3 listings (L08, L13, or L06 as options) and focus there.\n\n"
             "Which direction would you like to take?")
NEXT_STEP_2 = ("**My suggestion:** Start with Option 2 or 3 to view the top 2-3 listings (L08, L13, or L06), then "
               "submit applications for whichever ones you like most.")
for name, text in (("next-step advice", NEXT_STEP), ("a suggestion", NEXT_STEP_2),
                   ("a single mention", "L13 is the furthest from your office, but you said that's fine.")):
    expect(f"not a recommendation: {name}", not C.looks_like_recommendation(text) and C.format_problems(text) == [],
           C.format_problems(text))
for name, text in (("a SHORTLIST line", "Here you go.\nSHORTLIST\nL07 | nope"),
                   ("a pipe row", "L07 | looks great"),
                   ("a bold pipe row", "**L07** | looks great"),
                   ("an ID with a price", "I'd go for L07 at $4,300 a month."),
                   ("an ID with a commute", "L07 is a 25 min commute away."),
                   ("a bullet with a price", "- L07: $4,300, bright corner unit"),
                   ("a header line with the figures in the bullets under it (a real case 01 draft)",
                    "**TOP PRIORITY:** L03 in LIC\n- Best commute (22 min) while staying within budget\n- Doorman building\n"
                    "- $5,900 total is close to your max\n\n**VALUE PICKS:** L07 & L13\n- Crown Heights at $4,300")):
    expect(f"is a recommendation: {name}", C.looks_like_recommendation(text), text)
expect("a prose recommendation with a price is still caught",
       any("no SHORTLIST line" in p for p in C.format_problems("L07 looks great at $4,300 and 25 min with a lovely kitchen")))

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

    def tool_log(out, *entries):
        with open(os.path.join(out, "tool_log.jsonl"), "a") as f:
            for tool, lid in entries:
                f.write(json.dumps({"tool": tool, "args": {"id": lid}}) + "\n")

    def run(replies, shows=("L01", "L02"), opens_when_asked=(), **cfg):
        """Drive one turn with a stub agent that returns `replies` in order. `shows` are the listings the agent had
        opened before the turn; `opens_when_asked` are opened when the harness's feedback tells it to run listings show."""
        out = tempfile.mkdtemp()
        tool_log(out, *[("listings show", i) for i in shows])
        ctl = C.Controls({"revise_rounds": 2, "min_matches": 1, "format_retries": 1, **cfg}, out, lambda *a: None)
        seen, timeouts, queue = [], [], list(replies)

        def agent(m, timeout=None):
            seen.append(m)
            timeouts.append(timeout)
            if "Open only these listings" in m:
                tool_log(out, *[("listings show", i) for i in opens_when_asked])
            nxt = queue.pop(0)
            if isinstance(nxt, Exception):
                raise nxt  # the real agent_turn raises TimeoutError when a call runs past its limit
            return nxt
        reply = ctl.turn("3 bedroom under 9k", agent)
        gate_path = os.path.join(out, "gate_log.jsonl")
        gate = [json.loads(l) for l in open(gate_path)] if os.path.exists(gate_path) else []
        listings = [(r["id"], r["status"], r["total"], r["commute_min"], r["note"]) for r in ctl.state()["listings"]]
        return {"calls": len(seen), "msgs": seen, "timeouts": timeouts, "reply": reply, "display": ctl.last_display, "listings": listings,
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
    # --- recommended listings must have been opened by the agent (`listings show`) ---
    unread = run([GOOD_REPLY, GOOD_REPLY], shows=("L01",), opens_when_asked=("L02",))
    expect("show: an unopened recommendation is sent back once", unread["calls"] == 2, unread["calls"])
    expect("show: the agent is told to open only that listing, and not to re-check or run other tools",
           "Open only these listings: run `listings show <ID>` for each of L02, and nothing else" in unread["msgs"][1]
           and "L01" not in unread["msgs"][1].split("nothing else")[0]
           and "do not run `commute` or `listings search`" in unread["msgs"][1]
           and "fixing anything that is wrong" not in unread["msgs"][1] and "END SHORTLIST" in unread["msgs"][1],
           unread["msgs"][1][:400])
    expect("show: a page that contradicts a row is the only reason to change it",
           "changing a row only if a page you just opened contradicts it" in unread["msgs"][1])
    expect("format-only correction says to run no tools",
           "Do not run any tools" in fixed["msgs"][1] and "Open only" not in fixed["msgs"][1], fixed["msgs"][1][:300])
    expect("only the retry has a time limit", unread["timeouts"] == [None, 90] and good["timeouts"] == [None],
           (unread["timeouts"], good["timeouts"]))
    expect("show: it is logged as not_opened", any(g.get("not_opened") == ["L02"] for g in unread["gate"]), unread["gate"])
    expect("show: after opening it, nothing is logged as unfixed", not any("not_opened_unfixed" in g for g in unread["gate"]),
           unread["gate"])
    expect("show: the page output matches a run where it was opened first",
           (unread["display"], unread["listings"]) == (good["display"], good["listings"]))
    skipped = run([GOOD_REPLY, GOOD_REPLY], shows=())
    expect("show: an agent that never opens them gets one retry, then the turn continues", skipped["calls"] == 2, skipped["calls"])
    expect("show: ...and the unopened listings are logged", any(g.get("not_opened_unfixed") == ["L01", "L02"]
                                                              for g in skipped["gate"]), skipped["gate"])
    expect("show: both problems at once cost one retry",
           run([BAD_REPLY, GOOD_REPLY], shows=("L01",), opens_when_asked=("L02",))["calls"] == 2)
    log_dir = tempfile.mkdtemp()
    with open(os.path.join(log_dir, "tool_log.jsonl"), "w") as f:
        f.write(json.dumps({"tool": "harness listings show", "args": {"id": "L01"}}) + "\n")
        f.write(json.dumps({"tool": "listings show", "args": {"id": "l02"}}) + "\n")
        f.write("not json\n")
    expect("show: harness re-checks don't count, ids are case-insensitive, junk lines are skipped",
           C.opened_ids(log_dir) == {"L02"}, C.opened_ids(log_dir))
    expect("show: a missing tool log means nothing was opened", C.opened_ids(tempfile.mkdtemp()) == set())
    expect("show: off switch", run([GOOD_REPLY], shows=(), require_show=False)["calls"] == 1)
    expect("show: no listing named, nothing to open",
           run(["What is your budget, all in?"], shows=())["calls"] == 1)
    # --- a reply that is not recommending anything is left alone, even when the listings it names were never opened ---
    advice = run([NEXT_STEP], shows=())
    expect("next-step reply: no retry, no rejection logged",
           advice["calls"] == 1 and not any("format_rejected" in g or "not_opened" in g for g in advice["gate"]),
           (advice["calls"], advice["gate"]))
    expect("next-step reply: reaches the page as the agent wrote it", "Schedule viewings" in advice["display"], advice["display"][-300:])

    # --- a retry that runs past its time limit is stopped, and the turn carries on with the earlier reply ---
    slow = run([GOOD_REPLY, TimeoutError("the agent did not finish within 7s")], shows=("L01",), retry_timeout_s=7)
    expect("timeout: the retry gets the configured limit", slow["timeouts"] == [None, 7], slow["timeouts"])
    expect("timeout: the turn still completes with the earlier reply",
           slow["calls"] == 2 and "SHORTLIST" in slow["reply"] and [x[0] for x in slow["listings"]] == ["L01", "L02"],
           (slow["calls"], slow["reply"][-200:], slow["listings"]))
    expect("timeout: it is logged, and the unopened listing is logged as unfixed",
           any(g.get("retry_timeout_s") == 7 for g in slow["gate"]) and any(g.get("not_opened_unfixed") == ["L02"] for g in slow["gate"]),
           slow["gate"])
    expect("timeout: the page shows no trace of the retry", "did not finish" not in slow["display"] and "[Harness" not in slow["display"],
           slow["display"])
    if site:
        site.terminate()

print()
print(f"{len(failures)} failure(s)" if failures else "all checks passed")
sys.exit(1 if failures else 0)

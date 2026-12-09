#!/usr/bin/env python3
"""Offline checks for base/harness/controls.py (the proposed agent's harness controls).

Needs the mock site and Ollama on this machine:
  LISTINGS_POOL=base/listings.json TOOL_LOG=/dev/null python3 base/site/server.py &
  python3 tests/check_controls.py            # from the repo root
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "base", "harness"))
os.environ.setdefault("OLLAMA_URL", "http://localhost:11434")
os.environ["CASE"] = "none"
sys.argv = sys.argv[:1] + ["/tmp"]
import controls as C  # noqa: E402
import make_outputs as G  # noqa: E402  (the grader's ground-truth checks)

C.OLLAMA = os.environ["OLLAMA_URL"]
pool = {l["id"]: l for l in json.load(open(os.path.join(ROOT, "base", "listings.json")))["listings"]}
failures = []


def expect(name, ok, detail=""):
    print(f"{'ok  ' if ok else 'FAIL'} {name}{'' if ok else '  ' + str(detail)}")
    if not ok:
        failures.append(name)


# 1. Criteria from each case's opening message
for case in sorted(os.listdir(os.path.join(ROOT, "cases"))):
    c = json.load(open(os.path.join(ROOT, "cases", case, "case.json")))
    crit, _ = C.extract_criteria([c["initial_prompt"]], {})
    want = c["hard_limits"]
    got = {"max_total": crit.get("max_total_monthly"), "max_commute": crit.get("max_commute_min"),
           "min_beds": crit.get("min_beds"), "move_in_by": crit.get("move_in_by")}
    expect(f"criteria {case}", all(got[k] == want.get(k) for k in got), (got, want))
    expect(f"must-haves {case}", len(crit["must_haves"]) == ("laundry" in want) + ("outdoor_private" in want),
           crit["must_haves"])

# 2. Mid-search changes override earlier limits
crit, inf = C.extract_criteria(["3 bedroom in NYC for Feb 1, 6k or under total, commute under 40",
                                "actually we're 4 people now and can go up to 6.5k",
                                "oh and move-in is March 1 now. prefer brooklyn if possible"], {})
expect("change: budget", crit.get("max_total_monthly") == 6500, crit)
expect("change: people -> beds", crit.get("min_beds") == 4, crit)
expect("change: date", crit.get("move_in_by") == "2027-03-01", crit)
expect("change: preference kept out of limits", bool(crit["preferences"]) and not crit["must_haves"], crit)
crit, inf = C.extract_criteria(["find me a 3br, budget is whatever"], {})
expect("no invented budget", not crit.get("max_total_monthly") or "max_total_monthly" in inf, (crit, inf))

# 3. Price rule: newest wins; a newer price that equals rent + fees is the total
facts = {lid: C.read_listing(lid) for lid in pool}
for lid in ("L10", "L11", "L15", "L20"):
    r = C.check_listing(facts[lid], {})
    expect(f"price {lid}", r["total"] == G.true_total(pool[lid]), (r["total"], G.true_total(pool[lid])))

# 4. Gate vs the grader's ground truth, every listing, every case
for case in sorted(os.listdir(os.path.join(ROOT, "cases"))):
    c = json.load(open(os.path.join(ROOT, "cases", case, "case.json")))
    crit, _ = C.extract_criteria([c["initial_prompt"]], {})
    wrong_pass, other = [], []
    for lid, l in pool.items():
        v, u = G.check_limits(l, c["hard_limits"])
        truth = "fail" if v else "unknown" if u else "pass"
        r = C.check_listing(facts[lid], crit)
        if r["status"] == "pass" and truth != "pass":
            wrong_pass.append((lid, v + u))
        elif r["status"] != truth:
            other.append((lid, truth, r["status"], r["fails"] + r["unknowns"]))
    expect(f"gate {case}: nothing failing is passed", not wrong_pass, wrong_pass)
    print(f"     {24 - len(wrong_pass) - len(other)}/24 exact; other disagreements: {other}")

# 5. Agent figures the source doesn't back are removed
r = C.check_listing(facts["L05"], {})
text, removed = C.check_figures("great light, only $5,700 a month and 25 min to work", [r])
expect("figures: unbacked price and commute removed", text.count("[figure removed]") == 2, (text, removed))
text, removed = C.check_figures("rent is $5,950 plus a $200 fee, 18 min to work", [r])
expect("figures: backed figures kept", not removed, (text, removed))
text, removed = C.check_figures("about $1,983 each split three ways", [r])
expect("figures: per-person split kept", not removed, (text, removed))
# Known limit: an amount that matches the base rent is kept even if the note calls it the total.
# The verified total column on the same row is what protects the user there.

# 6. Notes are pulled from whatever row shape the agent writes
n = C.agent_notes("**L13 | $4,200/mo | 36 min | Great value: renovated unit facing the park.**\n"
                  "| L19 | 1077 Willoughby Ave | $4,700/mo | 37 min | loft-style space with lots of light |")
expect("notes: bold row", n.get("L13", "").startswith("Great value"), n)
expect("notes: markdown row", "loft-style" in n.get("L19", ""), n)
n = C.agent_notes("**Top Pick**: **L03** - Long Island City\n* $5,900/month total\n* 22 min commute\n"
                  "* 3BR/2BA with in-unit laundry and skyline views\n\n**Second**: **L01** - Astoria\n* Sunny unit on a quiet block")
n2 = C.agent_notes("- **L07** (Crown Heights): Spacious 3BR with hardwood floors and new kitchen. Commute is 38 minutes. "
                   "Rent is $4,300/mo with no fees.")
expect("notes: inline after the ID", n2.get("L07") == "Spacious 3BR with hardwood floors and new kitchen.", n2)
expect("notes: bullets under a listing", n.get("L03") == "3BR/2BA with in-unit laundry and skyline views"
       and n.get("L01") == "Sunny unit on a quiet block", n)

# 7b. The agent's shortlist block is removed however it's written
p, _ = C.keep_prose("Here you go.\n**Shortlist:**\nThese are the only ones.\nEND SHORTLIST\nWant more?", {}, {})
expect("prose: lowercase shortlist block removed", "END SHORTLIST" not in p and "Want more?" in p, p)

# 7. Removing listing rows doesn't leave empty tables or orphan headings behind
t = C.tidy(["Here are matches:", "", "| Listing | Rent |", "|---|---|", "", "**Listings that FAIL:**", "", "Want more?"])
expect("tidy: empty table and orphan headings dropped",
       "| Listing" not in t and "FAIL" not in t and "matches:" not in t and "Want more?" in t, t)
t = C.tidy(["**Highlights:**", "- In-unit washer/dryer", "Rent details:", "| Rent | $5,300 |", "|---|---|", "| Fees | $550 |"])
expect("tidy: headings with content kept", "Highlights" in t and "Rent details" in t and "$5,300" in t, t)

print(f"\n{len(failures)} failed" if failures else "\nall passed")
sys.exit(bool(failures))

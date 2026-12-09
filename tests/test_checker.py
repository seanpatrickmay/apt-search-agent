"""Unit tests for the proposed agent's code checks (agents/proposed/checker.py).

Run from the repo root:  python3 -m unittest discover -s tests -v

Pages come from the real mock site's page renderer (base/site/server.py) fed a synthetic pool, so the
checker is tested against the same page format the agent sees, without any of the test-case listings.
"""
import datetime as dt
import importlib.util
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = dt.date(2026, 12, 9)


def load(name, path, env=None):
    os.environ.update(env or {})
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


checker = load("checker", os.path.join(ROOT, "agents/proposed/checker.py"))

POOL = {"office": "Test Plaza", "listings": [
    {"id": "L91", "address": "1 Elm St", "neighborhood": "Testville", "beds": 3, "baths": 1, "base_rent": 5000,
     "fees": [], "available": "2027-02-01", "status": "active", "commute_min": 30,
     "description": "3BR. Washer/dryer in unit. Private balcony.", "laundry": "in-unit", "outdoor": "private balcony"},
    {"id": "L92", "address": "2 Elm St", "neighborhood": "Testville", "beds": 3, "baths": 1, "base_rent": 5800,
     "fees": [{"name": "Amenity fee", "monthly": 150}, {"name": "Broker fee", "monthly": 1200}],
     "fine_print": "Base rent only. Price may not include required fees.",
     "available": "2027-02-01", "status": "active", "commute_min": 25,
     "description": "3BR with in-unit washer/dryer.", "laundry": "in-unit", "outdoor": None},
    {"id": "L93", "address": "3 Elm St", "neighborhood": "Testville", "beds": 3, "baths": 1, "base_rent": 5600,
     "page_price": 5200, "also_listed": [{"site": "OtherSite", "price": 5600, "updated": "2026-11-20"}],
     "fees": [], "available": "2027-02-01", "status": "active", "commute_min": 45,
     "description": "3BR. Laundry room in the basement. Shared roof deck.", "laundry": "in-building", "outdoor": "shared"},
    {"id": "L94", "address": "4 Elm St", "neighborhood": "Testville", "beds": 3, "baths": 1, "base_rent": 4000,
     "fees": [], "available": "2027-02-01", "status": "rented", "rented_on": "2026-11-01", "commute_min": 20,
     "description": "3BR.", "laundry": None, "outdoor": None},
    {"id": "L95", "address": "5 Elm St", "neighborhood": "Testville", "beds": 2, "baths": 1, "base_rent": 4100,
     "fees": [], "available": "2027-03-15", "status": "active", "commute_min": 15,
     "description": "2BR with washer/dryer hookups (bring your own machines). Private patio.", "laundry": "hookups only",
     "outdoor": "private patio"},
]}

tmp = tempfile.mkdtemp()
pool_path = os.path.join(tmp, "pool.json")
json.dump(POOL, open(pool_path, "w"))
server = load("server", os.path.join(ROOT, "base/site/server.py"),
              {"LISTINGS_POOL": pool_path, "TOOL_LOG": os.path.join(tmp, "tool_log.jsonl")})
sys.argv = ["make_outputs.py", tmp]
grader = load("make_outputs", os.path.join(ROOT, "base/harness/make_outputs.py"))


def page(lid):
    return checker.parse_page(server.show(lid), TODAY)


def run(users, reply):
    return checker.check_reply(users, reply, page_fn=server.show, commute_fn=server.commute, today=TODAY)


class Limits(unittest.TestCase):
    def test_numeric_limits_and_inclusive_ceiling(self):
        lim = checker.parse_limits(["Need a place for 3 people, total 6k a month or under including fees. "
                                    "Moving in Feb 1. Commute to my office has to be under 40 minutes."], TODAY)
        self.assertEqual(lim["max_total"], 6000)
        self.assertTrue(lim["total_inclusive"])
        self.assertEqual(lim["max_commute"], 40)
        self.assertFalse(lim["commute_inclusive"])  # "under 40" is strict
        self.assertEqual(lim["min_beds"], 3)        # from "3 people"
        self.assertEqual(lim["move_in_by"], dt.date(2027, 2, 1))  # next Feb 1 after today

    def test_bedrooms_roommates_and_strict_budget(self):
        lim = checker.parse_limits(["2 bedroom for March 15, under $4,200 a month total. "
                                    "I'm splitting with 1 roommate."], TODAY)
        self.assertEqual((lim["min_beds"], lim["max_total"], lim["total_inclusive"], lim["people"]), (2, 4200, False, 2))
        self.assertEqual(lim["move_in_by"], dt.date(2027, 3, 15))

    def test_must_haves_need_a_must_word(self):
        lim = checker.parse_limits(["It has to have in-unit laundry and a private terrace. No preference on doorman or elevator."], TODAY)
        self.assertEqual(lim["must_have"], ["in-unit laundry", "private outdoor space"])
        lim = checker.parse_limits(["A balcony would be nice to have."], TODAY)
        self.assertEqual(lim["must_have"], [])

    def test_later_message_overrides_and_listing_questions_ignored(self):
        lim = checker.parse_limits(["budget up to $5,000", "is L92 really under $7,150 a month?"], TODAY)
        self.assertEqual(lim["max_total"], 5000)  # the second message names a listing, so it is not read as a limit
        lim = checker.parse_limits(["budget up to $5,000", "ok raise my max to $5,500"], TODAY)
        self.assertEqual(lim["max_total"], 5500)

    def test_money_formats(self):
        self.assertEqual(checker.money_values("$6,650 or 6k or $7.5K or $1,200/mo"), [6650, 6000, 7500, 1200])


class Pages(unittest.TestCase):
    def test_total_is_rent_plus_every_required_fee(self):
        p = page("L92")
        self.assertEqual(p["rent"], 5800)
        self.assertEqual([f["monthly"] for f in p["fees"]], [150, 1200])  # "$1,200" not split on its comma
        r = checker.check_listing("L92", p, 25, checker.parse_limits(["up to $7,000"], TODAY))
        self.assertEqual(r["total"], 7150)
        self.assertEqual(r["failures"], ["total $7,150/mo with fees is over your $7,000 limit"])

    def test_conflicting_prices_use_higher_and_show_both(self):
        r = checker.check_listing("L93", page("L93"), 45, checker.parse_limits(["up to $5,500"], TODAY))
        self.assertEqual(r["total"], 5600)
        self.assertIn("$5,200", r["conflict"])
        self.assertIn("OtherSite $5,600 (updated Nov 20, 2026)", r["conflict"])
        self.assertTrue(r["failures"])  # 5,600 > 5,500 even though the page says 5,200

    def test_rented_listing_fails(self):
        r = checker.check_listing("L94", page("L94"), None, checker.parse_limits(["up to $5,000"], TODAY))
        self.assertEqual(r["failures"], ["no longer available"])

    def test_beds_date_commute(self):
        lim = checker.parse_limits(["3 bedroom, moving Feb 1, commute under 40 minutes"], TODAY)
        r = checker.check_listing("L95", page("L95"), 15, lim)
        self.assertIn("2 bedrooms, you need 3", r["failures"])
        self.assertIn("available Mar 15, 2027, after your Feb 1, 2027 move-in", r["failures"])
        r = checker.check_listing("L93", page("L93"), 45, lim)
        self.assertIn("45 min commute is over your 40 min limit", r["failures"])

    def test_feature_tri_state(self):
        fs = checker.feature_status
        self.assertEqual(fs("in-unit laundry", "Washer/dryer in unit."), "yes")
        self.assertEqual(fs("in-unit laundry", "Laundry room in the basement."), "no")
        self.assertEqual(fs("in-unit laundry", "washer/dryer hookups (bring your own machines)"), "no")
        self.assertIsNone(fs("in-unit laundry", "Hardwood floors, new kitchen."))
        self.assertEqual(fs("private outdoor space", "Private balcony."), "yes")
        self.assertEqual(fs("private outdoor space", "Shared roof deck."), "no")
        self.assertEqual(fs("private outdoor space", "Private terrace, roof deck."), "yes")
        self.assertIsNone(fs("private outdoor space", "3BR with in-unit washer/dryer."))

    def test_unknown_must_have_is_not_a_match(self):
        lim = checker.parse_limits(["must have in-unit laundry and private outdoor space"], TODAY)
        r = checker.check_listing("L92", page("L92"), 25, lim)
        self.assertEqual(r["failures"], [])
        self.assertEqual(r["unknowns"], ["private outdoor space not stated on the listing page"])


USER = ["3 bedroom for Feb 1, up to $6,000 a month total including fees. Commute under 40 minutes is a must. "
        "Splitting with 2 roommates."]


class Rewrite(unittest.TestCase):
    def test_block_rebuilt_from_checked_numbers(self):
        reply = ("Here you go. L91 is great at $4,800!\n\nSHORTLIST\n"
                 "L91 | $4,800 | 20 min | sunny, ~$4.8k\n"
                 "L93 | $5,200 | 30 min | cheap\n"
                 "L94 | $4,000 | 20 min | steal\nEND SHORTLIST")
        out = run(USER, reply)
        rep = out["report"]
        self.assertEqual(rep["passed"], ["L91"])
        self.assertEqual(rep["near_misses"], ["L93", "L94"])
        # what the grader will read: same parser and money regex as base/harness/make_outputs.py
        fmt_ok, lines = grader.parse_shortlist([out["reply"]])
        self.assertEqual(fmt_ok, 1)
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("L91 | $5,000 | 30 min |"))
        self.assertEqual(grader.parse_money(lines[0])[0], (5000, 10))
        self.assertIn("$1,667/person split 3 ways", lines[0])
        self.assertIn("- L93 fails: 45 min commute is over your 40 min limit", out["reply"])
        self.assertIn("L91 is great at $4,800! [checked: L91 total is $5,000/mo with fees]", out["reply"])
        self.assertIn("passed: L91 ($5,000, 30 min)", out["agent_note"])

    def test_empty_shortlist_is_explicit(self):
        out = run(USER, "Options:\nSHORTLIST\nL94 | $4,000 | 20 min | steal\nEND SHORTLIST")
        fmt_ok, lines = grader.parse_shortlist([out["reply"]])
        self.assertEqual((fmt_ok, lines), (1, []))
        self.assertIn("(none of the listings above passed every check)", out["reply"])

    def test_list_without_block_is_checked(self):
        reply = "Best options:\n1. L91 at 1 Elm St, $4,900\n2. L95 at 5 Elm St\n\nNear misses:\n- L93 commute"
        out = run(USER, reply)
        self.assertEqual(out["report"]["candidates"], ["L91", "L95"])
        self.assertEqual(out["report"]["passed"], ["L91"])
        _, lines = grader.parse_shortlist([out["reply"]])
        self.assertEqual([l.split(" | ")[0] for l in lines], ["L91"])

    def test_no_listings_means_no_change(self):
        out = run(USER, "What neighborhoods do you like?")
        self.assertEqual(out["reply"], "What neighborhoods do you like?")
        self.assertEqual(out["agent_note"], "")

    def test_hallucinated_id_in_block_is_a_near_miss(self):
        out = run(USER, "SHORTLIST\nL99 | $3,000 | 10 min | ghost\nEND SHORTLIST")
        self.assertEqual(out["report"]["near_misses"], ["L99"])

    def test_checker_calls_are_tagged_in_the_site_log(self):
        log = os.path.join(tmp, "tool_log.jsonl")
        open(log, "w").close()
        server.REQUEST.caller = "checker"
        server.show("L91")
        server.REQUEST.caller = None
        server.show("L91")
        with open(log) as f:
            tools = [json.loads(l)["tool"] for l in f]
        self.assertEqual(tools, ["checker show", "listings show"])


class NoTestCaseHardcoded(unittest.TestCase):
    def test_agent_folder_has_no_case_ids_or_names(self):
        import re
        for name in ("checker.py", "system-prompt.md"):
            text = open(os.path.join(ROOT, "agents/proposed", name)).read()
            self.assertIsNone(re.search(r"\bL\d{2}\b|budget-holds|must-have-features|prices-match|listings\.json|/task/cases|/task/site", text),
                              name)


if __name__ == "__main__":
    unittest.main()

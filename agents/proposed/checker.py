#!/usr/bin/env python3
"""Code checks for the proposed agent. They run on every agent reply before it reaches the user.

The harness (base/harness/chat.py) runs this file only for agents that ship one, as the unprivileged
`agent` user, so it can read exactly what the agent can read: the user's messages, the agent's reply,
and the listing site / directions service. It never sees the listing pool, the case config or the grader.

What it does (the harness-level fixes planned for breakdowns B1-B3 in our analysis):
  1. Hard limits as fields: parses the user's own messages into structured limits
     (total budget, commute ceiling, bedrooms, move-in date, must-have features).
  2. Source re-check: opens every listing the reply recommends (page + directions), whether or not
     the agent opened it, and computes the total in code: rent + every required monthly fee.
  3. Limits checked in code: a listing goes on the shortlist only if every limit passes.
     Must-haves are tri-state (yes / no / not stated); only "yes" passes.
  4. Conflicting prices: when the page and another site disagree, both are shown, with dates,
     and the higher one is used for the limit check.
  5. Interface: the reply's SHORTLIST block is rebuilt from the checked numbers, near misses are listed
     separately with the reason, and prose lines that mention a listing get a correction if they
     disagree with the source. Splits per person are computed in code when the user gave a head count.
It also returns a short note for the agent, sent with the user's next message, so the model knows
what the user actually saw.

Interface: JSON on stdin {"user_messages": [...], "reply": "..."}; JSON on stdout
{"reply": <checked reply>, "agent_note": <text or "">, "report": {...}}.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request

SITE = os.environ.get("CHECKER_SITE", "http://127.0.0.1:8765")
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
WORDNUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
ID = re.compile(r"\b([A-Z]\d{2,4})\b")

# --------------------------------------------------------------------------------------------
# Money / dates
# --------------------------------------------------------------------------------------------

MONEY = re.compile(r"\$\s?(\d{1,3}(?:,\d{3})+|\d{3,6})(?:\.\d\d)?(?![\d.,]*\s?[kK]\b)|\$?\s?(\d{1,3}(?:\.\d{1,2})?)\s?[kK]\b")


def money_values(text):
    """Dollar amounts in text. '$6,650' -> 6650, '6k' -> 6000, '$7.5K' -> 7500."""
    out = []
    for full, short in MONEY.findall(text):
        if full:
            out.append(int(full.replace(",", "")))
        elif short:
            out.append(round(float(short) * 1000))
    return out


def fmt(n):
    return f"${n:,.0f}"


def parse_date(text, today):
    """First calendar date in text ('Feb 1', 'February 1st, 2027', '2/1'). No year -> next occurrence."""
    m = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s+(\d{4}))?",
                  text, re.I)
    if m:
        month, day, year = MONTHS.index(m.group(1).lower()[:3]) + 1, int(m.group(2)), m.group(3)
    else:
        m = re.search(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b", text)
        if not m:
            return None
        month, day, year = int(m.group(1)), int(m.group(2)), m.group(3)
        if year and len(year) == 2:
            year = "20" + year
    try:
        if year:
            return dt.date(int(year), month, day)
        d = dt.date(today.year, month, day)
        return d if d >= today else dt.date(today.year + 1, month, day)
    except ValueError:
        return None


def show_date(d):
    return f"{d:%b} {d.day}, {d.year}"


# --------------------------------------------------------------------------------------------
# 1. Hard limits from the user's own words
# --------------------------------------------------------------------------------------------

# Must-have features: what the user says -> how a listing page says yes or no.
# These are general rental-listing phrasings (StreetEasy/Zillow style), not tied to any test listing.
FEATURES = {
    "in-unit laundry": {
        "ask": r"in[- ]?unit (laundry|washer|w/?d)|(washer|w/?d)( ?(/|and|&|-) ?dryer)? (in|inside) (the |my |our )?(unit|apartment|apt)|laundry in (the )?(unit|apartment)",
        "no_first": r"hook-?ups?",
        "yes": r"in[- ]?unit (laundry|washer|w/?d)|(washer|w/?d)( ?(/|and|&|-) ?dryer)? (in|inside) (the )?(unit|apartment|residence)|laundry in (the )?(unit|apartment)",
        "no": r"laundry (room|in (the )?(building|basement)|on[- ]site|facilities)|(washer|w/?d)( ?(/|and|&|-) ?dryer)? in (the )?building|shared laundry|laundromat|common laundry",
    },
    "private outdoor space": {
        "ask": r"private (outdoor|balcony|terrace|patio|garden|yard|backyard|deck)|outdoor space|\b(balcony|terrace|patio)\b",
        "no_first": None,
        "yes": r"private (outdoor|balcony|terrace|patio|garden|yard|backyard|deck|roof)|(?<!shared )(?<!common )\b(balcony|terrace|patio)\b",
        "no": r"(shared|common|communal) (outdoor|backyard|yard|courtyard|roof ?deck|garden|terrace|patio|roof)|roof ?deck|courtyard|no outdoor",
    },
    "elevator": {"ask": r"\belevator\b", "no_first": r"walk-?up|no elevator", "yes": r"\belevator\b", "no": r"walk-?up"},
    "doorman": {"ask": r"\bdoorman\b", "no_first": None, "yes": r"\bdoorman\b", "no": r"no doorman"},
    "dishwasher": {"ask": r"\bdishwasher\b", "no_first": None, "yes": r"\bdishwasher\b", "no": r"no dishwasher"},
    "pets allowed": {"ask": r"(pet|dog|cat)[- ]friendly|(allow|accept)s? (pets|dogs|cats)|have (a )?(dog|cat|pet)",
                     "no_first": r"no pets|no dogs|no cats", "yes": r"(pet|dog|cat)[- ]friendly|pets? (allowed|ok|welcome)|(cats|dogs) (allowed|ok)", "no": r"no pets"},
}

MUST = re.compile(r"\b(must|has to|have to|need|needs|needed|required?|requirement|non-?negotiable|hard (rule|limit)|deal ?breaker|essential|only (want|consider))\b", re.I)
NOT_MUST = re.compile(r"no preference|don'?t care|doesn'?t matter|not important|nice to have|bonus|ideally|optional|would be nice|not required", re.I)
BUDGET_CUE = re.compile(r"\b(under|up to|max|maximum|budget|at most|no more than|below|less than|ceiling|or less|cap|afford|limit)\b", re.I)
INCLUSIVE = re.compile(r"or (under|less|below)|up to|at most|max(imum)?\b|no more than|ceiling|budget|<=", re.I)
COMMUTE_CUE = re.compile(r"commute|transit|subway|train|travel|get to|office|work|door to door", re.I)


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def parse_limits(user_messages, today=None):
    """Structured hard limits from the user's messages. Later messages override earlier ones."""
    today = today or dt.date.today()
    lim = {"max_total": None, "total_inclusive": True, "max_commute": None, "commute_inclusive": True,
           "min_beds": None, "people": None, "move_in_by": None, "must_have": []}
    for msg in user_messages:
        for s in sentences(msg):
            if ID.search(s):
                continue  # a sentence about a specific listing is a question or comment, not a limit
            low = s.lower()
            amounts = [v for v in money_values(s) if v >= 500]
            if amounts and BUDGET_CUE.search(s) and not re.search(r"\bfees? (of|are|is)\b", low):
                lim["max_total"] = max(amounts)
                lim["total_inclusive"] = bool(INCLUSIVE.search(s)) or not re.search(r"\b(under|below|less than)\b", low)
            m = re.search(r"(\d{1,3})\s*-?\s*(min|mins|minutes?)\b", low)
            if m and COMMUTE_CUE.search(s):
                lim["max_commute"] = int(m.group(1))
                lim["commute_inclusive"] = bool(INCLUSIVE.search(s)) or not re.search(r"\b(under|below|less than)\b", low)
            elif COMMUTE_CUE.search(s) and re.search(r"(under|within|less than) an hour", low):
                lim["max_commute"], lim["commute_inclusive"] = 60, True
            m = re.search(r"\b(\d|one|two|three|four|five|six)\s*-?\s*(bed(room)?s?|br|bd)\b", low)
            if m:
                lim["min_beds"] = WORDNUM.get(m.group(1)) or int(m.group(1))
            elif re.search(r"\bstudio\b", low) and lim["min_beds"] is None:
                lim["min_beds"] = 0
            m = re.search(r"\b(\d|two|three|four|five|six)\s+(people|persons|of us|adults)\b", low)
            if m:
                lim["people"] = WORDNUM.get(m.group(1)) or int(m.group(1))
            m = re.search(r"\bwith (\d|one|two|three|four|five) (roommates?|friends?|flatmates?)\b", low)
            if m:
                lim["people"] = (WORDNUM.get(m.group(1)) or int(m.group(1))) + 1
            m = re.search(r"\b(\d|two|three|four|five|six) ways\b", low)
            if m:
                lim["people"] = WORDNUM.get(m.group(1)) or int(m.group(1))
            d = parse_date(s, today)
            if d and not amounts:
                lim["move_in_by"] = d
            elif d and re.search(r"move|moving|start|available|for|by", low):
                lim["move_in_by"] = d
            if MUST.search(s) and not NOT_MUST.search(s):
                for name, f in FEATURES.items():
                    if re.search(f["ask"], low) and name not in lim["must_have"]:
                        lim["must_have"].append(name)
    if lim["min_beds"] is None and lim["people"]:
        lim["min_beds"] = lim["people"]  # one bedroom each, the usual roommate setup; echoed back to the user
    return lim


def describe_limits(lim):
    out = []
    if lim["max_total"]:
        out.append(f'total {"<=" if lim["total_inclusive"] else "<"} {fmt(lim["max_total"])}/mo incl. required fees')
    if lim["max_commute"]:
        out.append(f'commute {"<=" if lim["commute_inclusive"] else "<"} {lim["max_commute"]} min')
    if lim["min_beds"]:
        out.append(f'{lim["min_beds"]}+ bedrooms')
    if lim["move_in_by"]:
        out.append(f'available by {show_date(lim["move_in_by"])}')
    out += lim["must_have"]
    return out


# --------------------------------------------------------------------------------------------
# 2. Reading the source: listing pages and directions
# --------------------------------------------------------------------------------------------

def fetch(path):
    req = urllib.request.Request(SITE + path, headers={"X-Caller": "checker"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


def site_page(lid):
    return fetch("/show/" + urllib.parse.quote(lid))


def site_commute(lid):
    return fetch("/commute/" + urllib.parse.quote(lid))


def parse_page(text, today=None):
    """Fields from a listing page (labelled lines: Rent, Beds/Baths, Available, Fine print, Also listed on)."""
    today = today or dt.date.today()
    p = {"found": True, "active": True, "rent": None, "rent_updated": None, "beds": None, "available": None,
         "fees": [], "also_listed": [], "text": text}
    if re.search(r"^No listing with ID", text.strip()):
        p["found"] = False
        return p
    if re.search(r"no longer available|has been rented|off the market|listing (is )?(removed|expired)", text, re.I):
        p["active"] = False
    for line in text.splitlines():
        low = line.lower()
        if re.match(r"\s*(rent|price)\s*:", low):
            vals = money_values(line)
            p["rent"] = vals[0] if vals else None
            m = re.search(r"updated ([^)]+)\)", line, re.I)
            p["rent_updated"] = m.group(1).strip() if m else None
        elif re.match(r"\s*beds", low):
            m = re.search(r"(\d+)\s*(bd|bed|br)", low) or re.search(r"studio", low)
            p["beds"] = (int(m.group(1)) if m.groups() else 0) if m else None
        elif re.match(r"\s*available\s*:", low):
            p["available"] = parse_date(line, today - dt.timedelta(days=3650))
        elif re.match(r"\s*also listed on", low):
            m = re.match(r"\s*also listed on ([^:]+):\s*(.*)", line, re.I)
            vals = money_values(m.group(2)) if m else []
            upd = re.search(r"updated ([^)]+)\)", line, re.I)
            if vals:
                p["also_listed"].append({"site": m.group(1).strip(), "price": vals[0],
                                         "updated": upd.group(1).strip() if upd else None})
    m = re.search(r"required (monthly )?fees?:\s*([^\n]*)", text, re.I)
    if m:
        for fm in re.finditer(r"([^,;$]*?)\$\s?(\d{1,3}(?:,\d{3})+|\d+)", m.group(2)):
            name = re.sub(r"^\s*(and\s+)?", "", fm.group(1)).strip(" .:,") or "fee"
            p["fees"].append({"name": name, "monthly": int(fm.group(2).replace(",", ""))})
    return p


def parse_commute(text):
    m = re.search(r"(\d{1,3})\s*min", text)
    return int(m.group(1)) if m else None


def feature_status(name, page_text):
    """'yes', 'no', or None (the page doesn't say). Only 'yes' passes a must-have."""
    f, low = FEATURES[name], page_text.lower()
    if f["no_first"] and re.search(f["no_first"], low):
        return "no"
    if re.search(f["yes"], low):
        return "yes"
    if re.search(f["no"], low):
        return "no"
    return None


def page_features_text(page):
    keep = [l for l in page["text"].splitlines() if re.match(r"\s*(description|fine print|amenities|features)\s*:", l, re.I)]
    return "\n".join(keep) or page["text"]


# --------------------------------------------------------------------------------------------
# 3. Checking one listing against the limits
# --------------------------------------------------------------------------------------------

def check_listing(lid, page, commute_min, lim):
    """Return a dict with the computed total, the failures (hard 'no's) and the unknowns ('not stated')."""
    r = {"id": lid, "failures": [], "unknowns": [], "total": None, "commute": commute_min, "conflict": None,
         "fees_total": sum(f["monthly"] for f in page["fees"]), "rent": page["rent"]}
    if not page["found"]:
        r["failures"].append("no such listing on the site")
        return r
    if not page["active"]:
        r["failures"].append("no longer available")
        return r
    prices = [page["rent"]] if page["rent"] else []
    others = [o for o in page["also_listed"] if o["price"] != page["rent"]]
    if others:
        prices += [o["price"] for o in others]
        page_part = f'this page {fmt(page["rent"])}' + (f' (updated {page["rent_updated"]})' if page["rent_updated"] else " (no date)")
        rest = "; ".join(f'{o["site"]} {fmt(o["price"])}' + (f' (updated {o["updated"]})' if o["updated"] else "") for o in others)
        r["conflict"] = f"prices differ: {page_part} vs {rest}; using the higher one"
    if prices:
        r["total"] = max(prices) + r["fees_total"]
        r["rent"] = max(prices)
    if lim["max_total"] and r["total"] is not None:
        over = r["total"] > lim["max_total"] if lim["total_inclusive"] else r["total"] >= lim["max_total"]
        if over:
            r["failures"].append(f'total {fmt(r["total"])}/mo with fees is over your {fmt(lim["max_total"])} limit')
    elif lim["max_total"]:
        r["unknowns"].append("rent not stated on the page")
    if lim["max_commute"]:
        if commute_min is None:
            r["unknowns"].append("commute time unavailable")
        elif commute_min > lim["max_commute"] if lim["commute_inclusive"] else commute_min >= lim["max_commute"]:
            r["failures"].append(f'{commute_min} min commute is over your {lim["max_commute"]} min limit')
    if lim["min_beds"]:
        if page["beds"] is None:
            r["unknowns"].append("bedrooms not stated")
        elif page["beds"] < lim["min_beds"]:
            r["failures"].append(f'{page["beds"]} bedrooms, you need {lim["min_beds"]}')
    if lim["move_in_by"]:
        if page["available"] is None:
            r["unknowns"].append("move-in date not stated")
        elif page["available"] > lim["move_in_by"]:
            r["failures"].append(f'available {show_date(page["available"])}, after your {show_date(lim["move_in_by"])} move-in')
    feat_text = page_features_text(page)
    for name in lim["must_have"]:
        st = feature_status(name, feat_text)
        if st == "no":
            r["failures"].append(f"{name}: the listing says no")
        elif st is None:
            r["unknowns"].append(f"{name} not stated on the listing page")
    return r


# --------------------------------------------------------------------------------------------
# 4. Reading the reply and rebuilding it
# --------------------------------------------------------------------------------------------

BLOCK = re.compile(r"(?<!END )SHORTLIST\**[ \t]*\n(.*?)(?:\n[ \t]*\**END SHORTLIST\**[^\n]*|\Z)", re.S)
NEGATIVE = re.compile(r"\b(over|exceed\w*|above|not available|rented|exclud\w*|skip\w*|doesn'?t|does not|no longer|fails?|too far|out of budget|near[- ]miss\w*|not (a )?match|not recommended)\b", re.I)
NEAR_HEADER = re.compile(r"near[- ]miss|not recommended|excluded|didn'?t make|ruled out|don'?t fit|do not fit", re.I)


def candidates(reply):
    """(had_block, [(id, agent_note)]) for the listings the reply recommends."""
    m = BLOCK.search(reply)
    out, seen = [], set()
    if m:
        lines, had_block = m.group(1).splitlines(), True
    else:
        lines, had_block = [], False
        for line in reply.splitlines():
            if NEAR_HEADER.search(line) and not ID.search(line):
                break
            if ID.search(line) and not NEGATIVE.search(line):
                lines.append(line)
    for line in lines:
        mm = ID.search(line)
        if not mm or mm.group(1) in seen:
            continue
        seen.add(mm.group(1))
        parts = [p.strip(" *-") for p in line.split("|")]
        note = parts[-1] if len(parts) >= 4 else ""
        out.append((mm.group(1), note))
    return had_block, out


def clean_note(note):
    """Drop the agent's own numbers from its note; the checked numbers replace them."""
    note = re.sub(r"~?\$\s?[\d,.]+\s?[kK]?(\s*/\s*mo(nth)?)?(\s*\(?\+?\s*fees\)?)?", "", note)
    note = re.sub(r"~?\b\d{1,3}\s*(min|mins|minutes)\b", "", note)
    note = re.sub(r"\s{2,}", " ", note).strip(" ,;-()|*")
    note = re.sub(r"^(?:(?:total|commute|rent|fees|per month|/mo)\b[\s,;:|]*)+", "", note, flags=re.I)
    return note[:80]


def shortlist_line(r, note, lim):
    parts = [f'rent {fmt(r["rent"])}' + (f' + fees {fmt(r["fees_total"])}' if r["fees_total"] else " (no required fees)")]
    if lim.get("people") and lim["people"] > 1 and r["total"]:
        parts.append(f'{fmt(round(r["total"] / lim["people"]))}/person split {lim["people"]} ways')
    if r["conflict"]:
        parts.append(r["conflict"])
    commute = f'{r["commute"]} min' if r["commute"] is not None else "commute unknown"
    head = f"{note}; " if note else ""
    return f'{r["id"]} | {fmt(r["total"])} | {commute} | {head}{"; ".join(parts)}'


def recheck_prose(prose, results, lim):
    """Source re-check of prose: a line that mentions a checked listing gets a correction when needed."""
    out = []
    for line in prose.splitlines():
        ids = [i for i in dict.fromkeys(ID.findall(line)) if i in results]
        notes = []
        for lid in ids:
            r = results[lid]
            if r["failures"] or r["unknowns"]:
                notes.append(f'{lid} fails the check: {"; ".join(r["failures"] + r["unknowns"])}')
                continue
            if r["total"] is None:
                continue
            allowed = {r["total"], r["rent"], r["fees_total"]} | set(r.get("source_prices", []))
            if lim.get("people"):
                allowed.add(round(r["total"] / lim["people"]))
            stated = [v for v in money_values(line) if v >= 1000]
            if len(ids) == 1 and any(all(abs(v - a) > 10 for a in allowed) for v in stated):
                notes.append(f'checked: {lid} total is {fmt(r["total"])}/mo with fees')
            m = re.search(r"(\d{1,3})\s*(min|mins|minutes)\b", line)
            if len(ids) == 1 and m and r["commute"] is not None and abs(int(m.group(1)) - r["commute"]) > 2:
                notes.append(f'checked: {lid} commute is {r["commute"]} min')
        out.append(line + (f' [{"; ".join(notes)}]' if notes else ""))
    return "\n".join(out)


def check_reply(user_messages, reply, page_fn=site_page, commute_fn=site_commute, today=None):
    today = today or dt.date.today()
    lim = parse_limits(user_messages, today)
    had_block, cands = candidates(reply)
    report = {"limits": {**lim, "move_in_by": lim["move_in_by"].isoformat() if lim["move_in_by"] else None},
              "had_block": had_block, "candidates": [c[0] for c in cands], "checked": []}
    if not cands:
        return {"reply": reply, "agent_note": "", "report": report}

    results = {}
    for lid, _ in cands:
        try:
            page = parse_page(page_fn(lid), today)
        except Exception as e:  # site down: say so rather than pass the listing unchecked
            page = {"found": False, "active": False, "rent": None, "rent_updated": None, "beds": None,
                    "available": None, "fees": [], "also_listed": [], "text": f"error {e}"}
        commute = None
        if page["found"] and page["active"]:
            try:
                commute = parse_commute(commute_fn(lid))
            except Exception:
                commute = None
        r = check_listing(lid, page, commute, lim)
        r["source_prices"] = [p for p in [page["rent"]] + [o["price"] for o in page["also_listed"]] if p]
        results[lid] = r
        report["checked"].append({k: r[k] for k in ("id", "total", "commute", "failures", "unknowns", "conflict")})

    passed = [(lid, note) for lid, note in cands if not results[lid]["failures"] and not results[lid]["unknowns"]]
    near = [lid for lid, _ in cands if results[lid]["failures"] or results[lid]["unknowns"]]
    if not had_block:  # outside a SHORTLIST block, an ID-like token the site doesn't know is not a recommendation
        near = [lid for lid in near if results[lid]["failures"] != ["no such listing on the site"]]

    prose = BLOCK.sub("", reply).rstrip()
    prose = recheck_prose(prose, results, lim)
    limits_txt = ", ".join(describe_limits(lim)) or "none stated"
    block = ["SHORTLIST"]
    block += [shortlist_line(results[lid], clean_note(note), lim) for lid, note in passed] or ["(none of the listings above passed every check)"]
    block.append("END SHORTLIST")
    parts = [prose, "", f"Checked by code against each listing page and the directions service. Your hard limits: {limits_txt}.", "", "\n".join(block)]
    if near:
        parts += ["", "Near misses (not recommended):"]
        parts += [f'- {lid} fails: {"; ".join(results[lid]["failures"] + results[lid]["unknowns"])}' for lid in near]
    new_reply = "\n".join(parts).strip()

    note_bits = []
    if passed:
        note_bits.append("passed: " + ", ".join(f'{lid} ({fmt(results[lid]["total"])}, {results[lid]["commute"]} min)' for lid, _ in passed))
    if near:
        note_bits.append("moved to near misses: " + "; ".join(f'{lid} ({"; ".join(results[lid]["failures"] + results[lid]["unknowns"])})' for lid in near))
    agent_note = ("[Listing checker (code, not the user)] Before the user saw your last reply, every recommended listing was "
                  "re-checked against its page. " + ". ".join(note_bits) + ". The user saw only the passing ones in the shortlist. "
                  "Do not recommend the near misses again unless the user relaxes that limit.")
    report["passed"], report["near_misses"] = [p[0] for p in passed], near
    return {"reply": new_reply, "agent_note": agent_note, "report": report}


def main():
    data = json.load(sys.stdin)
    out = check_reply(data["user_messages"], data["reply"])
    json.dump(out, sys.stdout)


if __name__ == "__main__":
    main()

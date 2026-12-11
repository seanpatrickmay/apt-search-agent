#!/usr/bin/env python3
"""Harness-level control layer for the proposed agent. The baseline does not use this file.

Three changes, each tied to a breakdown we saw in the Dots search:

1. Criteria store (harness). After every user message, the user's hard limits are re-extracted into
   fields: max total, max commute, bedrooms, move-in date, must-have features. A later message overrides
   an earlier one. Any number the user didn't type is marked "inferred", never treated as stated.
   Breakdown: Dots guessed "August" and "$8,000", and "6k or under" drifted to "slightly above target".

2. Shortlist gate (harness). Before a reply reaches the user, code re-opens every listing the agent
   proposes (on the same site the agent uses, never the answer key) and checks each hard limit:
   total = rent + every required monthly fee, commute from the transit tool, beds, move-in date,
   still available. A must-have feature counts only if the page states it (a model judges the text, and
   its quote must appear on the page word for word). When sources disagree on price, all prices are
   shown and the limit is checked against the highest. Listings that fail go back to the agent with the
   reason, for up to N revision rounds.
   Breakdowns: fee-inclusive budget broken, commute over the limit, must-haves left "unverified" but
   still sent, base rent reported as total, one unit with two prices.

3. Verified shortlist (interface). The SHORTLIST block and the near-miss list are written by code from
   the checked values, not by the model. The agent's own lines about specific listings are dropped, so
   every price and commute the user sees comes from the source.
   Breakdown: 111 chat messages, with no single place showing what matched and why.

The components are switched on per agent in agents/<agent>/harness.json.
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

SITE = "http://127.0.0.1:8765"
OLLAMA = os.environ.get("OLLAMA_URL", "http://host.docker.internal:11434")
CHECK_MODEL = os.environ.get("CHECK_MODEL", os.environ.get("SIM_MODEL", "qwen3.5-studio"))
TODAY = os.environ.get("TASK_DATE", "2026-11-15")  # the listing pool's freeze date
ID_RE = re.compile(r"\b(L\d{2})\b")
MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}


def load_config(agent):
    path = f"/task/agents/{agent}/harness.json"
    if not os.path.exists(path):
        return None
    return json.load(open(path))


# ---------------------------------------------------------------------------
# Model calls (same base model as the agent, structured output, temperature 0)
# ---------------------------------------------------------------------------

def llm_json(system, user, schema, timeout=300):
    body = json.dumps({"model": CHECK_MODEL, "stream": False, "think": False, "format": schema,
                       "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                       "options": {"temperature": 0, "num_ctx": 8192}}).encode()
    req = urllib.request.Request(f"{OLLAMA}/api/chat", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(json.load(r)["message"]["content"])


# ---------------------------------------------------------------------------
# 1. Criteria store
# ---------------------------------------------------------------------------

CRITERIA_SCHEMA = {
    "type": "object",
    "properties": {
        "max_total_monthly": {"type": ["integer", "null"]},
        "max_commute_min": {"type": ["integer", "null"]},
        "min_beds": {"type": ["integer", "null"]},
        "beds_from_people": {"type": "boolean"},
        "move_in_month": {"type": ["integer", "null"]},
        "move_in_day": {"type": ["integer", "null"]},
        "must_haves": {"type": "array", "items": {"type": "object", "properties": {
            "feature": {"type": "string"},
            "counts_as": {"type": "string"},
            "does_not_count": {"type": "string"}},
            "required": ["feature", "counts_as", "does_not_count"]}},
        "preferences": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["max_total_monthly", "max_commute_min", "min_beds", "beds_from_people", "move_in_month", "move_in_day",
                 "must_haves", "preferences"],
}

CRITERIA_SYSTEM = f"""You record the HARD LIMITS of an apartment search. Read the user's messages, oldest first, and output the limits as they stand now. A later message overrides an earlier one.

Fields:
- max_total_monthly: the most the user will pay per month for the whole apartment, in dollars ("6k" = 6000). null if not said.
- max_commute_min: the longest acceptable commute in minutes. null if not said.
- min_beds: bedrooms needed. If the user gives only a number of people, use that number and set beds_from_people to true. If a later message changes the number of people (for example "we're 4 people now"), use the new number.
- move_in_month, move_in_day: the move-in date as numbers (February 1 = 2 and 1). null if not said.
- must_haves: features OF THE APARTMENT ITSELF that the user says it must have (must, has to, non-negotiable, required), such as laundry, outdoor space, parking, or pets allowed. Price, commute, bedrooms and dates have their own fields above, so never list them here. For each: a short feature name, what counts as having it, and what does not count, using the user's words where they gave them. Leave the explanations empty if the user gave none. Do not include preferences or nice-to-haves.
- preferences: things the user would like but did not make a requirement (for example "prefer Brooklyn", "near a park", "lots of light"), as short phrases in the user's words.

Only record what the user said. Never invent a limit."""


def user_numbers(texts):
    """Every amount the user typed: '$6,000', '6000', '6k', '7.5k'."""
    nums = set()
    for t in texts:
        for full, short in re.findall(r"\$?\b(\d{1,2},\d{3}|\d{3,5})\b|\$?\b(\d{1,2}(?:\.\d)?)\s?[kK]\b", t):
            nums.add(int(full.replace(",", "")) if full else round(float(short) * 1000))
        nums |= {int(n) for n in re.findall(r"\b(\d{1,3})\b", t)}
    return nums


def typed_dates(texts):
    """(month, day) pairs the user typed, e.g. 'Feb 1', 'February 1st', '2/1'."""
    out = set()
    for t in texts:
        for mon, day in re.findall(r"\b([A-Za-z]{3,9})\.? (\d{1,2})(?:st|nd|rd|th)?\b", t):
            if mon[:3].lower() in MONTHS and (len(mon) == 3 or mon.lower().startswith(mon[:3].lower())):
                out.add((MONTHS[mon[:3].lower()], int(day)))
        out |= {(int(m), int(d)) for m, d in re.findall(r"\b(\d{1,2})/(\d{1,2})\b", t)}
    return out


def next_date(month, day):
    """The next month/day on or after TODAY, as YYYY-MM-DD. The year is resolved in code, not by the model."""
    y = int(TODAY[:4])
    iso = f"{y}-{month:02d}-{day:02d}"
    return iso if iso >= TODAY else f"{y + 1}-{month:02d}-{day:02d}"


NOT_FEATURES = re.compile(r"commute|minute|\bmin\b|rent|price|budget|cost|\$|bed(room)?s?\b|move|date|lease", re.I)


def extract_criteria(user_texts, previous):
    """Re-derive the hard limits from all user messages. Returns (criteria, inferred field names)."""
    convo = "\n".join(f"Message {i + 1}: {t}" for i, t in enumerate(user_texts))
    try:
        raw = llm_json(CRITERIA_SYSTEM, convo, CRITERIA_SCHEMA)
    except Exception as e:  # keep what we had rather than drop limits
        return previous, {"_error": str(e)}
    typed = user_numbers(user_texts)
    crit, inferred = {}, {}
    for key in ("max_total_monthly", "max_commute_min", "min_beds"):
        v = raw.get(key)
        if isinstance(v, int) and v > 0:
            crit[key] = v
            if v not in typed:
                inferred[key] = "not a number you typed"
    if raw.get("beds_from_people") and "min_beds" in crit:
        inferred["min_beds"] = "from the number of people"
    mo, dy = raw.get("move_in_month"), raw.get("move_in_day")
    if isinstance(mo, int) and isinstance(dy, int) and 1 <= mo <= 12 and 1 <= dy <= 31:
        crit["move_in_by"] = next_date(mo, dy)
        if (mo, dy) not in typed_dates(user_texts):
            inferred["move_in_by"] = "not a date you typed"
    crit["must_haves"] = [m for m in raw.get("must_haves", [])
                          if m.get("feature", "").strip() and not NOT_FEATURES.search(m["feature"])]
    crit["preferences"] = [p.strip() for p in raw.get("preferences", []) if p.strip()]
    return crit, inferred


def fmt_date(iso):
    y, m, d = iso.split("-")
    return f"{list(MONTHS)[int(m) - 1].title()} {int(d)}, {y}"


def describe_limits(crit, inferred):
    parts = []
    if crit.get("max_total_monthly"):
        parts.append(f"total ≤ ${crit['max_total_monthly']:,}/mo including required fees")
    if crit.get("max_commute_min"):
        parts.append(f"commute ≤ {crit['max_commute_min']} min")
    if crit.get("min_beds"):
        parts.append(f"{crit['min_beds']}+ bedrooms")
    if crit.get("move_in_by"):
        parts.append(f"available by {fmt_date(crit['move_in_by'])}")
    for m in crit.get("must_haves", []):
        parts.append(f"must have {m['feature']}")
    out = " · ".join(parts) if parts else "none yet"
    notes = [f"{k.replace('_', ' ')}: {why}" for k, why in inferred.items() if not k.startswith("_")]
    if notes:
        out += f"  (inferred, not stated: {'; '.join(notes)})"
    return out


# ---------------------------------------------------------------------------
# 2. Shortlist gate
# ---------------------------------------------------------------------------

def site_get(path):
    req = urllib.request.Request(SITE + path, headers={"X-Caller": "harness"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


def money_to_int(s):
    return int(s.replace("$", "").replace(",", ""))


def page_date(s):
    m = re.match(r"([A-Z][a-z]{2}) (\d{1,2}), (\d{4})", s.strip())
    if not m:
        return None
    return f"{m.group(3)}-{MONTHS[m.group(1).lower()]:02d}-{int(m.group(2)):02d}"


def read_listing(lid):
    """Facts a person could read off the listing page and the transit tool. Same access as the agent."""
    page = site_get("/show/" + urllib.parse.quote(lid))
    facts = {"id": lid, "page": page}
    head = page.splitlines()[0].split(" | ", 1) if page else []
    if len(head) == 2:
        facts["address"] = head[1].strip()
    if page.startswith("No listing"):
        facts["missing"] = True
        return facts
    facts["available_now"] = "no longer available" not in page
    m = re.search(r"Rent: (\$[\d,]+)/mo(?: \(updated ([^)]+)\))?", page)
    prices = []
    if m:
        prices.append({"source": "listing page", "rent": money_to_int(m.group(1)),
                       "updated": page_date(m.group(2)) if m.group(2) else None})
    for site, price, upd in re.findall(r"Also listed on ([^:]+): (\$[\d,]+)/mo \(updated ([^)]+)\)", page):
        prices.append({"source": site, "rent": money_to_int(price), "updated": page_date(upd)})
    facts["prices"] = prices
    fees = []
    fm = re.search(r"Required monthly fees: (.*?)\.(?:\s|$)", page)
    if fm:
        for name, amt in re.findall(r"([A-Za-z][A-Za-z ]*?) (\$[\d,]+)/mo", fm.group(1)):
            fees.append({"name": name.strip(), "monthly": money_to_int(amt)})
    facts["fees"] = fees
    facts["fees_may_be_missing"] = bool(re.search(r"not include[^.]*fees", page, re.I)) and not fees
    bm = re.search(r"Beds/Baths: (\d+) bd", page)
    facts["beds"] = int(bm.group(1)) if bm else None
    am = re.search(r"Available: ([A-Z][a-z]{2} \d{1,2}, \d{4})", page)
    facts["available"] = page_date(am.group(1)) if am else None
    dm = re.search(r"Description: (.*)", page)
    fp = re.search(r"Fine print: (.*)", page)
    facts["feature_text"] = " ".join(x.group(1) for x in (dm, fp) if x)
    if facts["available_now"]:
        c = site_get("/commute/" + urllib.parse.quote(lid))
        cm = re.search(r"(\d+) min by transit", c)
        facts["commute_min"] = int(cm.group(1)) if cm else None
    return facts


FEATURE_SCHEMA = {"type": "object", "properties": {
    "verdict": {"type": "string", "enum": ["yes", "no", "not_stated"]},
    "quote": {"type": "string"}}, "required": ["verdict", "quote"]}

FEATURE_SYSTEM = """You check one apartment listing for one feature the renter requires. Answer from the listing text only.

- yes: the text clearly says this apartment has the feature as the renter defines it.
- no: the text describes something that does not meet the renter's definition. A shared, building-wide, nearby, or partial version (for example hookups without machines) does not count unless the renter said it does.
- not_stated: the text does not say either way. Do not guess from the price, the neighborhood, or the type of building.

quote: copy the exact words from the listing that your answer rests on. Use an empty string for not_stated."""


def norm(s):
    return re.sub(r"\s+", " ", s.lower()).strip(" .\"'")


def judge_feature(text, must):
    ask = (f"Required feature: {must['feature']}\n"
           f"What counts: {must.get('counts_as') or '(renter did not say)'}\n"
           f"What does not count: {must.get('does_not_count') or '(renter did not say)'}\n\n"
           f"Listing text: {text}")
    try:
        r = llm_json(FEATURE_SYSTEM, ask, FEATURE_SCHEMA)
    except Exception as e:
        return {"verdict": "not_stated", "quote": "", "note": f"check failed: {e}"}
    if r["verdict"] in ("yes", "no") and (not r["quote"].strip() or norm(r["quote"]) not in norm(text)):
        # The judge must point at words on the page. If it can't, the page doesn't say.
        return {"verdict": "not_stated", "quote": r["quote"], "note": "quote not found on the page"}
    return r


def pick_price(prices, fee_sum):
    """When sources disagree, the most recently updated price wins (an undated listing page counts as oldest).

    One exception: if the newest price equals another source's rent plus the listed fees, that source is
    quoting the total, not a new rent, so the fees are not added a second time.
    Every other price is kept in `others` so the user still sees the disagreement.
    """
    if not prices:
        return None
    newest = max(prices, key=lambda p: p["updated"] or "")
    others = [p for p in prices if p is not newest and p["rent"] != newest["rent"]]
    includes_fees = bool(fee_sum) and any(newest["rent"] == p["rent"] + fee_sum for p in others)
    return {**newest, "includes_fees": includes_fees, "others": others,
            "total": newest["rent"] if includes_fees else newest["rent"] + fee_sum}


def check_listing(facts, crit, judge_cache=None):
    """Return a result with status pass / fail / unknown, the reasons, and the verified values."""
    res = {"id": facts["id"], "fails": [], "unknowns": [], "features": {}}
    if facts.get("missing"):
        res["fails"].append("no such listing")
        res["status"] = "fail"
        return res
    if not facts["available_now"]:
        res["fails"].append("no longer available")
    fees = facts.get("fees", [])
    fee_sum = sum(f["monthly"] for f in fees)
    price = pick_price(facts.get("prices", []), fee_sum)
    res["fees"], res["price"] = fees, price
    res["price_conflict"] = len({p["rent"] for p in facts.get("prices", [])}) > 1
    res["total"] = price["total"] if price else None
    if price is None:
        res["unknowns"].append("price not shown")
    if facts.get("fees_may_be_missing"):
        res["unknowns"].append("listing says the price may not include fees, and lists none")
    cap = crit.get("max_total_monthly")
    if cap and res["total"] is not None and res["total"] > cap:
        res["fails"].append(f"total ${res['total']:,}{' with fees' if fee_sum and not price['includes_fees'] else ''}, "
                            f"over ${cap:,}")
    res["commute_min"] = facts.get("commute_min")
    lim = crit.get("max_commute_min")
    if lim and facts["available_now"]:
        if res["commute_min"] is None:
            res["unknowns"].append("commute unavailable")
        elif res["commute_min"] > lim:
            res["fails"].append(f"commute {res['commute_min']} min, over {lim}")
    if crit.get("min_beds") and facts.get("beds") is not None and facts["beds"] < crit["min_beds"]:
        res["fails"].append(f"{facts['beds']} bedrooms, need {crit['min_beds']}")
    if crit.get("move_in_by") and facts.get("available") and facts["available"] > crit["move_in_by"]:
        res["fails"].append(f"available {fmt_date(facts['available'])}, after {fmt_date(crit['move_in_by'])}")
    for must in crit.get("must_haves", []):
        key = (facts["id"], json.dumps(must, sort_keys=True))
        if judge_cache is not None and key in judge_cache:
            j = judge_cache[key]
        else:
            j = judge_feature(facts.get("feature_text", ""), must)
            if judge_cache is not None:
                judge_cache[key] = j
        res["features"][must["feature"]] = j
        if j["verdict"] == "no":
            res["fails"].append(f"{must['feature']}: listing says \"{j['quote']}\"")
        elif j["verdict"] == "not_stated":
            res["unknowns"].append(f"{must['feature']}: listing doesn't say")
    res["status"] = "fail" if res["fails"] else "unknown" if res["unknowns"] else "pass"
    return res


def candidates(reply):
    """Listing IDs the agent put forward: its SHORTLIST block if it wrote one, else every ID it mentioned."""
    m = re.search(r"SHORTLIST\**\s*\n(.*?)(?:END SHORTLIST|\Z)", reply, re.S)
    ids = ID_RE.findall(m.group(1) if m else reply)
    return list(dict.fromkeys(ids))


ROW_LINE = re.compile(r"^\W*(?:\*\*)?\|?\s*\**L\d{2}\b.*\|")  # a table/pipe row that starts with a listing ID


def row_fields(line):
    """The `|`-separated fields of a row, with bold/italic/code marks removed."""
    return [re.sub(r"[*_`]", "", f).strip() for f in line.split("|")]


def is_wordy(field):
    """A field that is words rather than figures: what agent_notes keeps as the agent's note."""
    return len(re.findall(r"[A-Za-z]{3,}", field)) >= 4 and not ID_RE.fullmatch(field)


def agent_notes(reply):
    """Per listing, the agent's own assessment, taken from any row it wrote for it (SHORTLIST block, bold
    pipe row or markdown table). The note is the longest field that is words, not just figures."""
    notes = {}
    for line in reply.splitlines():
        ids = ID_RE.findall(line)
        if not ids or "|" not in line:
            continue
        wordy = [f for f in row_fields(line) if is_wordy(f)]
        if wordy:
            notes.setdefault(ids[0], max(wordy, key=len))
    # Bullet style: a line naming one listing, then bullets about it. Keep the descriptive bullets, not the figures
    # (the verified columns already show totals and commutes).
    lines = reply.splitlines()
    for k, line in enumerate(lines):
        ids = ID_RE.findall(line)
        if len(ids) != 1 or "|" in line or ids[0] in notes:
            continue
        said = []
        for nxt in lines[k + 1:]:
            if ID_RE.search(nxt) or not nxt.strip() and said:
                break
            b = re.sub(r"^\s*[-*•]\s+", "", nxt).strip()
            if b and b != nxt.strip() and not re.search(r"\$|\bmin\b|minutes", b) and len(re.findall(r"[A-Za-z]{3,}", b)) >= 3:
                said.append(re.sub(r"[*_`]", "", b))
        if not said:  # inline style: "- **L07** (Crown Heights): Spacious 3BR with new kitchen. Rent is $4,300."
            text = re.sub(r"[*_`]", "", line.split(ids[0], 1)[1])
            text = re.sub(r"^\s*(\([^)]*\))?\s*[:\-–—]?\s*", "", text)
            said = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text)
                    if x.strip() and not re.search(r"\$|\d+\s*min|minutes", x) and len(re.findall(r"[A-Za-z]{3,}", x)) >= 3]
        if said:
            notes[ids[0]] = " ".join(said) if all(x.endswith((".", "!", "?")) for x in said) else "; ".join(said)
    return notes


def agent_said(reply):
    """For the log: the first line the agent wrote about each listing, and the total and commute on it."""
    out = {}
    for line in reply.splitlines():
        for lid in ID_RE.findall(line):
            if lid in out:
                continue
            money = re.search(r"\$\s?([\d,]{4,6})", line)
            mins = re.search(r"(\d{1,3})\s*min", line)
            out[lid] = {"line": line.strip(), "total": money_to_int(money.group(1)) if money else None,
                        "commute": int(mins.group(1)) if mins else None}
    return out


# ---------------------------------------------------------------------------
# Format gate: a regex-only check of the reply's shape, run on every agent reply
# ---------------------------------------------------------------------------
# It is defined in terms of what the parsers above and keep_prose() accept, so a reply that passes renders the same
# on the web page: the markers are stripped from the chat text, the rows are stripped (ROW_LINE), and each row's
# note reaches the table (is_wordy). No model call; a few regex passes over the reply.

START_MARK = re.compile(r"^\W*SHORTLIST\W*$", re.I)
END_MARK = re.compile(r"^\W*END SHORTLIST\W*$", re.I)
MONEY_FIELD = re.compile(r"\$\s?[\d,]{4,6}")
MINUTES_FIELD = re.compile(r"\b\d{1,3}\s*min")
SEPARATOR = re.compile(r"\s*\|[\s:|-]+\|?\s*")  # the |---|---| line under a table header
ROW_TEMPLATE = "<ID> | $<total monthly cost> | <N> min | <your note: why it fits, and any tradeoffs, in a few words>"


def looks_like_recommendation(reply):
    """Does the reply put listings forward? Yes if it has a SHORTLIST line, a pipe row that starts with a listing ID,
    or a listing ID with a figure ($ amount or "N min") on its line or the next three (a header line like
    "**TOP PICK:** L03" with the price and commute in the bullets under it). Listing IDs that only appear in
    running prose ("start with L08 or L13", in an answer to "what's the next step?") do not make it a recommendation."""
    lines = reply.splitlines()
    for i, line in enumerate(lines):
        if START_MARK.match(line) or ROW_LINE.search(line):
            return True
        if ID_RE.search(line) and any(MONEY_FIELD.search(l) or MINUTES_FIELD.search(l) for l in lines[i:i + 4]):
            return True
    return False


def format_problems(reply):
    """What is wrong with the shape of a reply that recommends listings; [] when it is fine.

    A reply that names no listing, or only mentions one in passing (a clarifying question, "nothing found", advice
    on next steps), has nothing to format and passes."""
    if not ID_RE.search(reply) or not looks_like_recommendation(reply):
        return []
    lines = reply.splitlines()
    start = next((i for i, l in enumerate(lines) if START_MARK.match(l)), None)
    if start is None:
        return ["there is no SHORTLIST line (the word SHORTLIST alone on its own line)"]
    end = next((i for i in range(start + 1, len(lines)) if END_MARK.match(lines[i])), None)
    if end is None:
        return ["there is no END SHORTLIST line (alone on its own line, after the rows)"]
    problems, rows = [], 0
    for line in lines[start + 1:end]:
        if not line.strip() or SEPARATOR.fullmatch(line):
            continue
        ids = ID_RE.findall(line)
        if not ids:
            continue  # a table header or stray text; code drops it with the block
        rows += 1
        name = ids[0]
        if not ROW_LINE.search(line):
            problems.append(f"{name}: the row must start with the listing ID and use | between parts")
            continue
        fields = row_fields(line)[1:]  # everything after the ID
        if re.search(r"<[^<>]+>", line):  # a copied-over placeholder from a correction message
            problems.append(f"{name}: replace the <...> placeholders with real values")
            continue
        missing =[what for what, ok in (("a $ monthly total", any(MONEY_FIELD.search(f) for f in fields)),
                                         ("the commute as N min", any(MINUTES_FIELD.search(f) for f in fields)),
                                         ("a note of at least 4 words", any(is_wordy(f) for f in fields))) if not ok]
        if missing:
            problems.append(f"{name}: missing " + ", ".join(missing))
    if not rows:
        problems.append("the SHORTLIST block has no rows")
    return problems[:6]


def opened_ids(out):
    """Listings the agent itself opened with `listings show`, read from the site's tool log. The harness's own
    re-checks are logged as `harness listings show`, so they never count here (nor in the grader's listings_opened)."""
    ids = set()
    try:
        with open(os.path.join(out, "tool_log.jsonl")) as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if e.get("tool") == "listings show":
                    ids.add(str((e.get("args") or {}).get("id", "")).upper())
    except OSError:
        pass
    return ids


def unopened(reply, opened):
    """Listings the reply recommends (its SHORTLIST rows, else every ID it names) that the agent never opened."""
    return [i for i in candidates(reply) if i not in opened]


NOTE_HINT = "<your note: why it fits, and any tradeoffs, in a few words>"
NOTE_MORE = "<add a few words on why it fits>"


def suggested_rows(reply, limit=6):
    """The agent's own recommendations rewritten in the required row shape, so a correction can show it a finished
    block to copy instead of a placeholder template. Figures and notes are the agent's own words, taken from its row
    for each listing; anything it didn't give is left as a <placeholder>. The harness checks the figures afterwards."""
    notes = agent_notes(reply)
    rows = []
    for lid in candidates(reply)[:limit]:
        line = next((l for l in reply.splitlines() if lid in ID_RE.findall(l) and "|" in l), "")
        money = re.search(r"\$\s?([\d,]{4,6})", line)
        mins = re.search(r"(\d{1,3})\s*min", line)
        note = notes.get(lid)
        if not note:
            note = NOTE_HINT
        elif not is_wordy(note):  # e.g. a 3-word quote: the gate would reject it, so it must not be handed back as "ready"
            note = f"{note} {NOTE_MORE}"
        rows.append(" | ".join([lid, f"${money_to_int(money.group(1)):,}" if money else "$<total monthly cost>",
                                f"{mins.group(1)} min" if mins else "<N> min", note]))
    return rows


def format_feedback(problems, not_opened=(), rows=()):
    lines = [f"- {p}" for p in problems]
    if not_opened:
        lines.append(f"- you recommended {', '.join(not_opened)} without opening the listing page")
    out = "[Harness format check: your reply was not sent to the user]\n" + "\n".join(lines) + "\n\n"
    if not_opened:
        # Narrow on purpose: left open-ended, the small model re-verified every listing and looped for 12 minutes.
        out += (f"Open only these listings: run `listings show <ID>` for each of {', '.join(not_opened)}, and nothing "
                "else. Do not re-check any other listing, and do not run `commute` or `listings search`: you have "
                "already read the rest. ")
    else:
        out += "Do not run any tools. "
    out += ("Then send your reply again, with the same text as before, but end it with a block in exactly this shape: "
            "the word SHORTLIST alone on a line, one row per apartment, then END SHORTLIST alone on a line.\n\n"
            "Here are your own rows, already in the right shape. "
            + ("Send them as they are, changing a row only if a page you just opened contradicts it. Replace any <...> "
               "part with real words:\n\n" if not_opened
               else "Send them as they are. Replace any <...> part with real words:\n\n"))
    return out + "SHORTLIST\n" + "\n".join(rows or [ROW_TEMPLATE]) + "\nEND SHORTLIST"


def backed_numbers(results, crit):
    """Amounts and minutes a reply may state: anything on the checked listings, plus the user's own limits."""
    money, mins = set(), set()
    for r in results:
        money |= {f["monthly"] for f in r.get("fees", [])}
        if r.get("price"):
            money |= {r["price"]["rent"], r["price"]["total"]} | {p["rent"] for p in r["price"]["others"]}
        if r.get("commute_min") is not None:
            mins.add(r["commute_min"])
    if crit.get("max_total_monthly"):
        money.add(crit["max_total_monthly"])
    if crit.get("max_commute_min"):
        mins.add(crit["max_commute_min"])
    return money, mins


def check_figures(text, results, crit=None):
    """Remove any $ amount or minute count the sources don't back up (amounts within $10, minutes within 2).

    `results` are the checked listings the text is about. Returns (cleaned text, removed claims)."""
    money_ok, mins_ok = backed_numbers(results, crit or {})
    removed = []

    def money(m):
        v = money_to_int(m.group(0))
        # Sums of fees, or the room left under the budget, are arithmetic on backed numbers; let them through.
        # Per-person splits (a backed amount divided among 2-6 people) are allowed too.
        if any(abs(v - b / n) <= 10 for b in money_ok for n in range(1, 7)) or v < 1000:
            return m.group(0)
        removed.append(f"said {m.group(0)}, which no source shows")
        return "[figure removed]"

    def minutes(m):
        v = int(m.group(1))
        if any(abs(v - b) <= 2 for b in mins_ok):
            return m.group(0)
        removed.append(f"said {v} min, which the transit tool doesn't show")
        return "[figure removed]"

    text = re.sub(r"\$\s?\d{1,3}(?:,\d{3})+|\$\s?\d{4,5}", money, text)
    text = re.sub(r"\b(\d{1,3})\s*(?:min|minutes)\b", minutes, text)
    return text, removed


# ---------------------------------------------------------------------------
# 3. Verified shortlist (what the user sees)
# ---------------------------------------------------------------------------

def price_text(r):
    p = r.get("price")
    if not p:
        return "price not shown"
    fees = r["fees"]
    if p["includes_fees"]:
        parts = f"{p['source']} price, which already includes " + " + ".join(f"{f['name']} ${f['monthly']:,}" for f in fees)
    elif fees:
        parts = f"rent ${p['rent']:,}" + "".join(f" + {f['name']} ${f['monthly']:,}" for f in fees)
    else:
        parts = f"rent ${p['rent']:,}, no fees listed"
    text = f"${r['total']:,} total ({parts})"
    if p["others"]:
        when = f", updated {fmt_date(p['updated'])}" if p["updated"] else ""
        older = "; ".join(f"{o['source']} shows ${o['rent']:,}" + (f" (updated {fmt_date(o['updated'])})" if o["updated"] else "")
                          for o in p["others"])
        text += f" [prices differ: using {p['source']}{when}, the newest; {older}]"
    return text


def row(r, note):
    commute = f"{r['commute_min']} min" if r.get("commute_min") is not None else "commute n/a"
    feats = "; ".join(f"{k}: \"{v['quote']}\"" for k, v in r["features"].items() if v["verdict"] == "yes")
    parts = [r["id"], price_text(r), commute]
    if feats:
        parts.append(feats)
    parts.append(note or "meets every hard limit")
    return " | ".join(parts)


def keep_prose(reply, results, crit):
    """The agent's prose, minus: its SHORTLIST block, any row-shaped line about a listing (code renders those),
    and lines about listings that failed the check. Figures are checked against the listings the reply is about."""
    reply = re.sub(r"(?im)^.*\bshortlist\b\W*$\n(?:.*\n)*?.*END SHORTLIST.*$", "", reply)
    reply = re.sub(r"(?im)^.*END SHORTLIST.*$", "", reply)
    about = [results[i] for i in dict.fromkeys(ID_RE.findall(reply)) if i in results]
    keep, removed = [], []
    for line in reply.splitlines():
        ids = ID_RE.findall(line)
        if ids and (ROW_LINE.search(line) or not all(results.get(i, {}).get("status") == "pass" for i in ids)):
            continue
        line, rm = check_figures(line, [results[i] for i in ids] if ids else about, crit)
        removed += rm
        keep.append(line)
    return tidy(keep), removed


def tidy(lines):
    """Clean up what removing listing rows leaves behind: tables with only a header, and headings with nothing under them."""
    out, i = [], 0
    while i < len(lines):  # a run of table lines that is only a header and its |---| separator
        if lines[i].lstrip().startswith("|"):
            j = i
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            block = lines[i:j]
            if not (len(block) <= 2 and any(re.fullmatch(r"\s*\|[\s:|-]+\|?\s*", l) for l in block)):
                out += block
            i = j
        else:
            out.append(lines[i])
            i += 1
    # A heading that introduces a list or table ("**Top picks:**") whose items were all removed.
    intro = re.compile(r"^\s*(#+ .*|\*\*[^*]+\*\*|[^\n]{0,60}):\**\s*$")
    item = re.compile(r"^\s*([-*•]\s|\||\d+[.)]\s|\**L\d{2}\b)")
    kept = []
    for k, line in enumerate(out):
        if intro.match(line):
            rest = [l for l in out[k + 1:] if l.strip()]
            if not rest or not item.match(rest[0]):
                continue
        kept.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip()


# ---------------------------------------------------------------------------
# The turn: criteria -> agent -> gate -> (revise) -> verified reply
# ---------------------------------------------------------------------------

class Controls:
    """Holds the run's state: the criteria, and a running shortlist that persists across turns."""

    def __init__(self, cfg, out, record):
        self.cfg, self.out, self.record = cfg, out, record
        self.user_texts, self.crit, self.inferred = [], {}, {}
        self.page_cache, self.judge_cache = {}, {}
        self.panel, self.last_extracted = {}, {}  # criteria-panel edits, and what chat extraction last said
        self.pending_panel_note = ""  # told to the agent on its next turn
        self.last_display = ""  # the agent's prose for the web chat pane (the table is shown separately)
        self.results, self.order, self.notes = {}, [], {}  # every listing checked so far, in the agent's order

    def log(self, name, entry):
        with open(os.path.join(self.out, name), "a") as f:
            f.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **entry}) + "\n")

    def limits_note(self):
        lines = [f"- {p}" for p in describe_limits(self.crit, {}).split(" · ")]
        prefs = self.crit.get("preferences") or []
        return ("[Harness: the user's hard limits on file. Code checks every listing you recommend against "
                "these before the user sees it, and sends back any that fail.]\n" + "\n".join(lines) +
                ("\n[Preferences, not limits. Rank your shortlist by these:]\n" + "\n".join(f"- {p}" for p in prefs)
                 if prefs else ""))

    def check(self, lid, rnd, said):
        if lid not in self.page_cache:
            self.page_cache[lid] = read_listing(lid)
        r = check_listing(self.page_cache[lid], self.crit, self.judge_cache)
        self.results[lid] = r
        self.log("gate_log.jsonl", {"round": rnd, "id": lid, "status": r["status"], "fails": r["fails"],
                                    "unknowns": r["unknowns"], "verified_total": r["total"],
                                    "verified_commute": r.get("commute_min"), "features": r["features"],
                                    "agent_said": said.get(lid)})

    def passed(self):
        return [i for i in list(self.order) if i in self.results and self.results[i]["status"] == "pass"]

    def update_criteria(self, msg):
        self.user_texts.append(msg)
        before = json.dumps(self.crit, sort_keys=True)
        old = dict(self.crit)
        if self.cfg.get("criteria_store", True):
            extracted, self.inferred = extract_criteria(self.user_texts, self.crit)
            self.crit = self.merge_panel(extracted)
        changed = "; ".join(f"{k.replace('_', ' ')} {old.get(k)} → {self.crit.get(k)}"
                            for k in ("max_total_monthly", "max_commute_min", "min_beds", "move_in_by")
                            if old and old.get(k) != self.crit.get(k))
        self.log("criteria_log.jsonl", {"user_message": msg, "criteria": self.crit, "inferred": self.inferred})
        with open(os.path.join(self.out, "criteria.json"), "w") as f:
            json.dump({"criteria": self.crit, "inferred": self.inferred}, f, indent=2)
        if old and json.dumps(self.crit, sort_keys=True) != before:
            for lid in list(self.order):  # limits changed: every listing on file is re-checked against the new ones
                self.check(lid, "recheck", {})
        return changed

    def call_agent(self, agent_call, message, rnd):
        """One agent call, plus up to `format_retries` re-asks if the reply is badly formatted. The user never sees
        a rejected draft (it goes to the transcript only). After the retries, whatever came back is used as is:
        the lenient parsing takes over, so a stubborn model can't stall a turn."""
        reply = agent_call(message)
        if not self.cfg.get("format_gate", True):
            return reply
        for _ in range(self.cfg.get("format_retries", 1)):
            problems, not_opened = self.reply_problems(reply)
            if not problems and not not_opened:
                return reply
            self.log("gate_log.jsonl", {"round": rnd, "format_rejected": problems, "not_opened": not_opened})
            self.record("assistant_draft", reply, "agent_before_format_gate")
            feedback = format_feedback(problems, not_opened, suggested_rows(reply))
            self.record("harness", feedback, "format_gate")
            print(f"\n[harness] reply rejected ({len(problems)} format problem(s), {len(not_opened)} listing(s) not opened); "
                  "asking the agent to fix it", flush=True)
            limit = self.cfg.get("retry_timeout_s", 90)
            try:
                reply = agent_call(feedback, timeout=limit)
            except TimeoutError:
                # A retry is meant to be a small fix. If the agent wanders off (a run once spent 12 minutes
                # re-verifying every listing), stop it and carry on with the earlier reply.
                self.log("gate_log.jsonl", {"round": rnd, "retry_timeout_s": limit})
                self.record("harness", f"The retry did not finish within {limit}s; using the earlier reply.", "format_gate")
                print(f"\n[harness] the retry took over {limit}s; stopped it and using the earlier reply", flush=True)
                break
        problems, not_opened = self.reply_problems(reply)
        if problems or not_opened:
            self.log("gate_log.jsonl", {"round": rnd, "format_unfixed": problems, "not_opened_unfixed": not_opened})
            self.record("assistant_draft", reply, "agent_unfixed_after_format_gate")
        return reply

    def reply_problems(self, reply):
        """(format problems, recommended listings the agent never opened) for one reply. A reply that is not
        recommending anything (see looks_like_recommendation) has neither."""
        if not looks_like_recommendation(reply):
            return [], []
        not_opened = unopened(reply, opened_ids(self.out)) if self.cfg.get("require_show", True) else []
        return format_problems(reply), not_opened[: self.cfg.get("max_checks_per_round", 8)]

    def turn(self, msg, agent_call):
        changed = self.update_criteria(msg)
        reply = self.call_agent(agent_call, f"{self.limits_note()}{self.pending_panel_note}\n\nUser: {msg}", 0)
        if not self.cfg.get("shortlist_gate", True):
            return reply
        for rnd in range(self.cfg.get("revise_rounds", 2) + 1):
            said = agent_said(reply)
            self.notes.update({k: v for k, v in agent_notes(reply).items()})
            new = [i for i in candidates(reply) if i not in self.results][: self.cfg.get("max_checks_per_round", 8)]
            for lid in new:
                self.check(lid, rnd, said)
                self.order.append(lid)
            # Ask for more only when the agent just proposed listings and the running shortlist is still short.
            if not new or len(self.passed()) >= self.cfg.get("min_matches", 3) or rnd == self.cfg.get("revise_rounds", 2):
                break
            self.record("assistant_draft", reply, "agent_before_gate")
            feedback = self.feedback(new)
            self.record("harness", feedback, "shortlist_gate")
            print(f"\n[harness] {len(self.passed())} listings pass so far; asking the agent for more", flush=True)
            reply = self.call_agent(agent_call, feedback, rnd + 1)
        if self.pending_panel_note:
            self.pending_panel_note = ""
        message, removed = self.compose(reply, changed)
        if removed:
            self.log("gate_log.jsonl", {"removed_agent_figures": removed})
        return message

    def feedback(self, new):
        lines = [f"- {i}: {self.results[i]['status'].upper()}" +
                 (f" ({'; '.join(self.results[i]['fails'] + self.results[i]['unknowns'])})"
                  if self.results[i]["status"] != "pass" else "") for i in new]
        return ("[Harness check of your recommendations]\n" + "\n".join(lines) +
                f"\n\nOnly {len(self.passed())} listing(s) meet every hard limit so far. The user has not seen this yet. "
                "Find more: search again (for example a lower --max-price to leave room for fees, or other areas), "
                "open each with `listings show`, and do not repeat listings already checked "
                f"({', '.join(self.order)}). End with the SHORTLIST block.\n\n" + self.limits_note())

    def compose(self, reply, changed):
        """The message the user sees. Returns (message, agent figures removed)."""
        crit = self.crit
        out = [f"Hard limits I'm checking every listing against: {describe_limits(crit, self.inferred)}"]
        if crit.get("preferences"):
            out.append(f"Preferences I'm ranking by (not limits): {'; '.join(crit['preferences'])}")
        if changed:
            out.append(f"Updated from your last message: {changed}. Every listing on file was re-checked.")
        out.append("Reply to change any of them.")
        if not self.order:
            prose = reply.strip()
            self.last_display = prose
            return "\n".join(out + (["", prose] if prose else [])), []
        prose, removed = keep_prose(reply, self.results, crit)
        self.last_display = prose
        if prose:
            out += ["", prose]
        passed = [self.results[i] for i in self.passed()]
        near = [self.results[i] for i in self.order if self.results[i]["status"] != "pass"]
        out.append("")
        if passed:
            out.append("Your shortlist so far. Totals, commutes and features were re-checked against the listing page "
                       "and transit directions; the notes are the assistant's own assessment.")
        else:
            out.append("None of the listings checked so far meet every hard limit. The closest ones are below. "
                       "Tell me if you want to relax a limit, or I can keep searching.")
        out.append("SHORTLIST")
        for r in passed[: self.cfg.get("max_rows", 6)]:
            note, rm = check_figures(self.notes.get(r["id"], ""), [r], crit)
            removed += [f"{r['id']}: {x}" for x in rm]
            out.append(row(r, note))
        out.append("END SHORTLIST")
        if near:
            out += ["", "NEAR MISSES (checked, not sent as matches):"]
            out += [f"- {r['id']}: {'; '.join(r['fails'] + r['unknowns'])}" for r in near]
        if removed:
            out += ["", f"({len(removed)} figure(s) the assistant wrote didn't match any source and were removed.)"]
        return "\n".join(out), removed

    # -----------------------------------------------------------------------
    # Criteria panel (web interface)
    # -----------------------------------------------------------------------

    PANEL_FIELDS = ("max_total_monthly", "max_commute_min", "min_beds", "move_in_by", "must_haves", "preferences")

    def merge_panel(self, extracted):
        """A panel edit holds until the user changes that same field in chat; then the chat wins."""
        for k in list(self.panel):
            if json.dumps(extracted.get(k), sort_keys=True) != json.dumps(self.last_extracted.get(k), sort_keys=True):
                del self.panel[k]
        self.last_extracted = extracted
        merged = {**extracted, **self.panel}
        for k in self.panel:
            self.inferred.pop(k, None)
        return {k: v for k, v in merged.items() if v not in (None, "")}

    def set_panel(self, edits):
        """Apply criteria-panel edits: store them, re-check every listing on file, and queue a note for the agent."""
        old = dict(self.crit)
        for k, v in edits.items():
            if k not in self.PANEL_FIELDS:
                continue
            if k in ("must_haves",):
                v = [{"feature": f.strip(), "counts_as": "", "does_not_count": ""} if isinstance(f, str) else f
                     for f in v if (f.strip() if isinstance(f, str) else f.get("feature", "").strip())]
                keep = {m["feature"]: m for m in old.get("must_haves", [])}  # keep the user's chat definitions
                v = [keep.get(m["feature"], m) for m in v]
            elif k == "preferences":
                v = [p.strip() for p in v if p.strip()]
            elif k == "move_in_by":
                v = v if v and re.fullmatch(r"20\d\d-\d\d-\d\d", v) else None
            else:
                v = int(v) if str(v).strip().isdigit() and int(v) > 0 else None
            self.panel[k] = v
        self.crit = {k: v for k, v in {**self.last_extracted, **self.panel}.items() if v not in (None, "")}
        for k in self.panel:
            self.inferred.pop(k, None)
        def show(k, v):
            if v in (None, [], ""):
                return "none"
            if k == "must_haves":
                return ", ".join(m["feature"] for m in v)
            if k == "preferences":
                return ", ".join(v)
            if k == "max_total_monthly":
                return f"${v:,}"
            if k == "max_commute_min":
                return f"{v} min"
            if k == "move_in_by":
                return fmt_date(v)
            return str(v)
        changes = [f"{k.replace('_', ' ').replace('max ', 'max ')}: {show(k, old.get(k))} → {show(k, self.crit.get(k))}"
                   for k in self.PANEL_FIELDS if json.dumps(old.get(k)) != json.dumps(self.crit.get(k))]
        self.log("criteria_log.jsonl", {"panel_edit": edits, "changes": changes, "criteria": self.crit})
        with open(os.path.join(self.out, "criteria.json"), "w") as f:
            json.dump({"criteria": self.crit, "inferred": self.inferred, "panel": self.panel}, f, indent=2)
        if changes:
            self.record("criteria_edit", "; ".join(changes), "criteria_panel")
            self.pending_panel_note = ("\n[The user just changed these in the criteria panel; they override earlier "
                                       "messages: " + "; ".join(changes) + "]")
            for lid in list(self.order):
                self.check(lid, "panel_recheck", {})
        return changes

    def state(self):
        """Everything the web page shows: criteria, and every checked listing with its verified values."""
        rows = []
        order = [i for i in list(self.order) if i in self.results]
        for lid in self.passed() + [i for i in order if self.results[i]["status"] != "pass"]:
            r = self.results[lid]
            note, _ = check_figures(self.notes.get(lid, ""), [r], self.crit)
            rows.append({"id": lid, "status": r["status"], "address": self.page_cache.get(lid, {}).get("address", ""),
                         "total": r.get("total"), "price_text": price_text(r) if r.get("price") else "price not shown",
                         "price_conflict": r.get("price_conflict", False), "commute_min": r.get("commute_min"),
                         "features": {k: v for k, v in r["features"].items()}, "note": note,
                         "reasons": r["fails"] + r["unknowns"]})
        return {"criteria": self.crit, "inferred": self.inferred, "panel": self.panel, "listings": rows}

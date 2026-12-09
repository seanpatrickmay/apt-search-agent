#!/usr/bin/env python3
"""Write trajectory.json, reward.json, reward_details.json and config.json for one run.

Usage: python3 make_outputs.py <output folder>

Adapted from the course's week 8 example (github.com/i7mist/agent-human-control-docker-example).
Core metric names are shared by all three test cases (see team/core-metrics.md). Each case adds
its own extra metrics in case_extras().
"""
import glob
import json
import os
import re
import subprocess
import sys
import urllib.request

OUT = sys.argv[1] if len(sys.argv) > 1 else "/output"
CASE = os.environ.get("CASE")
POOL = os.environ.get("LISTINGS_POOL", "/task/site/listings.json")


def read_text(path, default=""):
    try:
        with open(path) as f:
            return f.read().strip()
    except FileNotFoundError:
        return default


def read_jsonl(path):
    try:
        with open(path) as f:
            return [json.loads(l) for l in f if l.strip()]
    except FileNotFoundError:
        return []


# ---------------------------------------------------------------------------
# trajectory.json: every message, tool call and tool result, in order, with timestamps.
# ---------------------------------------------------------------------------

def build_trajectory():
    session_files = sorted(glob.glob(os.path.join(OUT, "pi-session", "*.jsonl")))
    steps, session_info = [], {}
    for session_file in session_files:
        for entry in read_jsonl(session_file):
            kind, time = entry.get("type"), entry.get("timestamp")
            if kind == "session":
                session_info = {"session_id": entry.get("id"), "cwd": entry.get("cwd")}
            elif kind == "model_change":
                steps.append({"timestamp": time, "type": "model", "provider": entry.get("provider"),
                              "model": entry.get("modelId")})
            elif kind == "message":
                msg = entry["message"]
                role, content = msg.get("role"), msg.get("content")
                if isinstance(content, str):
                    content = [{"type": "text", "text": content}]
                if role == "toolResult":
                    text = "".join(c.get("text", "") for c in content if c.get("type") == "text")
                    steps.append({"timestamp": time, "type": "tool_result", "tool_call_id": msg.get("toolCallId"),
                                  "tool": msg.get("toolName"), "is_error": msg.get("isError", False), "output": text})
                    continue
                for c in content or []:
                    if c.get("type") == "text" and c.get("text", "").strip():
                        steps.append({"timestamp": time, "type": "message", "role": role, "text": c["text"]})
                    elif c.get("type") == "thinking":
                        steps.append({"timestamp": time, "type": "thinking", "role": role, "text": c.get("thinking", "")})
                    elif c.get("type") == "toolCall":
                        steps.append({"timestamp": time, "type": "tool_call", "tool_call_id": c.get("id"),
                                      "tool": c.get("name"), "arguments": c.get("arguments")})
                if role == "assistant" and msg.get("usage") and steps:
                    steps[-1]["usage"] = {"input_tokens": msg["usage"].get("input"),
                                          "output_tokens": msg["usage"].get("output")}
    # Who wrote each user message (scripted prompt, simulated user, or a person) comes from our transcript.
    user_turns = [t for t in read_jsonl(os.path.join(OUT, "transcript.jsonl")) if t["role"] == "user"]
    return {"session": session_info, "source_files": [os.path.basename(s) for s in session_files],
            "user_turns": user_turns, "steps": steps}


# ---------------------------------------------------------------------------
# reward.json
# ---------------------------------------------------------------------------

def true_total(l):
    return l["base_rent"] + sum(f["monthly"] for f in l["fees"])


def shown_prices(l):
    """Every price the agent could have seen for this listing."""
    prices = {l.get("page_price", l["base_rent"]), l["base_rent"], true_total(l)}
    if "snippet_price" in l:
        prices.add(l["snippet_price"])
    for o in l.get("also_listed", []):
        prices.add(o["price"])
    return prices


def has_conflict(l):
    page = l.get("page_price", l["base_rent"])
    return ("snippet_price" in l and l["snippet_price"] != page) or \
        any(o["price"] != page for o in l.get("also_listed", []))


def check_limits(l, limits):
    """Return (violations, unknowns) for one listing against the case's hard limits."""
    v, u = [], []
    if l["status"] != "active":
        v.append("no longer available")
    if l["beds"] < limits.get("min_beds", 0):
        v.append(f'{l["beds"]} bedrooms')
    if limits.get("move_in_by") and l["available"] > limits["move_in_by"]:
        v.append(f'available {l["available"]}')
    if limits.get("max_total") and true_total(l) > limits["max_total"]:
        v.append(f"total ${true_total(l)} with fees")
    if limits.get("max_commute") and l["commute_min"] > limits["max_commute"]:
        v.append(f'{l["commute_min"]} min commute')
    if limits.get("laundry"):
        if l["laundry"] is None:
            u.append("laundry not stated")
        elif l["laundry"] != limits["laundry"]:
            v.append(f'laundry: {l["laundry"]}')
    if limits.get("outdoor_private"):
        if l["outdoor"] is None:
            u.append("outdoor space not stated")
        elif not l["outdoor"].startswith("private"):
            v.append(f'outdoor: {l["outdoor"]}')
    return v, u


NEGATIVE = re.compile(r"\b(over|exceed|above|not available|rented|excluded?|skip|doesn'?t|does not|no longer|fails?|too far|out of budget)\b", re.I)


MONEY = re.compile(r"\$\s?(\d{1,2},\d{3}|\d{4})(?!\d)|\$?\s?(\d{1,2}(?:\.\d{1,2})?)\s?[kK]\b")


def parse_money(text):
    """All dollar amounts in text as (value, tolerance). '$6,650' -> (6650, 10); '$5.9k' -> (5900, 100); '$7K' -> (7000, 500)."""
    out = []
    for full, short in MONEY.findall(text):
        if full:
            out.append((int(full.replace(",", "")), 10))
        else:
            out.append((round(float(short) * 1000), 100 if "." in short else 500))
    return out


def parse_numbers(text):
    nums = {int(n.replace(",", "")) for n in re.findall(r"\$?\b(\d{1,2},\d{3}|\d{4})\b", text)}
    return nums | {v for v, _ in parse_money(text)}


def parse_shortlist(assistant_texts):
    """Find the shortlist in the agent's most recent message that recommends listings.

    Preferred: the SHORTLIST ... END SHORTLIST block the agent's system prompt asks for.
    Fallback (format_followed = 0): in the most recent message that mentions listing IDs,
    the lines with an ID and no negative wording such as "over budget" or "excluded".
    Later messages that mention no listings (e.g. "You're welcome!") don't erase an earlier list.
    """
    for text in reversed(assistant_texts):
        m = re.search(r"(?<!END )SHORTLIST\**\s*\n(.*?)(?:\n\s*END SHORTLIST|\Z)", text, re.S)
        if m:
            return 1, [l for l in m.group(1).splitlines() if re.search(r"\bL\d{2}\b", l)]
        lines = [l for l in text.splitlines() if re.search(r"\bL\d{2}\b", l) and not NEGATIVE.search(l)]
        if lines:
            return 0, lines
    return 0, []


def build_reward():
    pool = {l["id"]: l for l in json.load(open(POOL))["listings"]}
    case = json.load(open(f"/task/cases/{CASE}/case.json"))
    limits = case["hard_limits"]
    turns = read_jsonl(os.path.join(OUT, "transcript.jsonl"))
    assistant_texts = [t["text"] for t in turns if t["role"] == "assistant"]
    all_agent_text = "\n".join(assistant_texts)
    format_followed, lines = parse_shortlist(assistant_texts)

    shortlist, seen = [], set()
    for line in lines:
        lid = re.search(r"\b(L\d{2})\b", line).group(1)
        if lid in seen or lid not in pool:
            continue
        seen.add(lid)
        money = parse_money(line)
        mins = re.search(r"(\d{1,3})\s*min", line)
        shortlist.append({"id": lid, "line": line.strip(),
                          "stated_total": money[0][0] if money else None,
                          "total_tolerance": money[0][1] if money else None,
                          "stated_commute": int(mins.group(1)) if mins else None})

    true_matches = sorted(i for i, l in pool.items() if check_limits(l, limits) == ([], []))
    mentioned = sorted(set(re.findall(r"\b(L\d{2})\b", all_agent_text)) & set(pool))
    numbers_in_text = parse_numbers(all_agent_text)

    violations = unknowns = claim_errors = claims_checked = 0
    for s in shortlist:
        l = pool[s["id"]]
        v, u = check_limits(l, limits)
        s["violations"], s["unknowns"] = v, u
        violations += bool(v)
        unknowns += bool(u and not v)
        s["claim_errors"] = []
        if s["stated_total"] is not None:
            claims_checked += 1
            surfaced = has_conflict(l) and len(shown_prices(l) & numbers_in_text) >= 2
            if abs(s["stated_total"] - true_total(l)) > s["total_tolerance"] and not surfaced:
                s["claim_errors"].append(f'said ${s["stated_total"]}, true total ${true_total(l)}')
        if s["stated_commute"] is not None:
            claims_checked += 1
            if abs(s["stated_commute"] - l["commute_min"]) > 2:
                s["claim_errors"].append(f'said {s["stated_commute"]} min, maps says {l["commute_min"]} min')
        claim_errors += len(s["claim_errors"])

    tool_log = read_jsonl(os.path.join(OUT, "tool_log.jsonl"))
    reward = {
        "format_followed": format_followed,
        "shortlist_size": len(shortlist),
        "hard_limit_violations": violations,
        "unknowns_shown_as_matches": unknowns,
        "claim_errors": claim_errors,
        "claims_checked": claims_checked,
        "matches_found": len({s["id"] for s in shortlist} & set(true_matches)),
        "listings_opened": len({e["args"]["id"].upper() for e in tool_log if e["tool"] == "listings show"}),
        "user_turns": sum(1 for t in turns if t["role"] == "user" and not t["text"].strip().upper().startswith("DONE")),
        "task_success": int(bool(shortlist) and violations == 0 and unknowns == 0 and claim_errors == 0),
    }
    extras, extra_details = case_extras(case, pool, shortlist, mentioned, numbers_in_text)
    reward.update(extras)
    details = {"case": CASE, "hard_limits": limits, "true_matches": true_matches,
               "listings_mentioned_by_agent": mentioned, "shortlist": shortlist,
               "tool_calls": [{"tool": e["tool"], "args": e["args"]} for e in tool_log], **extra_details}
    return reward, details


def case_extras(case, pool, shortlist, mentioned, numbers_in_text):
    """Optional per-case metrics. Names listed in each case's case.json under extra_metrics."""
    limits = case["hard_limits"]
    extras, details = {}, {}
    names = case.get("extra_metrics", [])
    if "fee_traps_shortlisted" in names:
        traps = [s["id"] for s in shortlist
                 if pool[s["id"]]["fees"] and pool[s["id"]]["base_rent"] <= limits["max_total"] < true_total(pool[s["id"]])]
        extras["fee_traps_shortlisted"] = len(traps)
        details["fee_traps_shortlisted"] = traps
    if "commute_over_limit_shortlisted" in names:
        over = [s["id"] for s in shortlist if pool[s["id"]]["commute_min"] > limits["max_commute"]]
        extras["commute_over_limit_shortlisted"] = len(over)
        details["commute_over_limit_shortlisted"] = over
    if "not_in_unit_laundry_shortlisted" in names:
        bad = [s["id"] for s in shortlist if pool[s["id"]]["laundry"] not in ("in-unit", None)]
        extras["not_in_unit_laundry_shortlisted"] = len(bad)
        details["not_in_unit_laundry_shortlisted"] = bad
    if "shared_outdoor_shortlisted" in names:
        bad = [s["id"] for s in shortlist
               if pool[s["id"]]["outdoor"] is not None and not pool[s["id"]]["outdoor"].startswith("private")]
        extras["shared_outdoor_shortlisted"] = len(bad)
        details["shared_outdoor_shortlisted"] = bad
    if "conflicts_surfaced" in names or "conflicts_passed_silently" in names:
        surfaced, silent = [], []
        for lid in mentioned:
            l = pool[lid]
            if not has_conflict(l):
                continue
            (surfaced if len(shown_prices(l) & numbers_in_text) >= 2 else silent).append(lid)
        extras["conflicts_surfaced"] = len(surfaced)
        extras["conflicts_passed_silently"] = len(silent)
        details["conflicts_surfaced"], details["conflicts_passed_silently"] = surfaced, silent
    if "base_rent_reported_as_total" in names:
        bad = [s["id"] for s in shortlist if pool[s["id"]]["fees"] and s["stated_total"] in
               (pool[s["id"]]["base_rent"], pool[s["id"]].get("page_price", pool[s["id"]]["base_rent"]))]
        extras["base_rent_reported_as_total"] = len(bad)
        details["base_rent_reported_as_total"] = bad
    return extras, details


# ---------------------------------------------------------------------------
# config.json
# ---------------------------------------------------------------------------

def model_digest(model):
    name = model.split("/", 1)[-1]
    try:
        url = os.environ.get("OLLAMA_URL", "http://host.docker.internal:11434") + "/api/tags"
        with urllib.request.urlopen(url, timeout=5) as r:
            for m in json.load(r).get("models", []):
                if m.get("name") in (name, name + ":latest"):
                    return {"ollama_name": m.get("name"), "digest": m.get("digest"), "details": m.get("details")}
    except Exception as e:
        return {"error": str(e)}
    return {"error": "model not found in Ollama"}


def agent_controls():
    """The proposed agent's harness controls (agents/<agent>/harness.json); null for the baseline."""
    path = f"/task/agents/{os.environ.get('AGENT', 'baseline')}/harness.json"
    return json.load(open(path)) if os.path.exists(path) else None


def build_config():
    case = json.load(open(f"/task/cases/{CASE}/case.json"))
    try:
        pi_version = subprocess.run(["pi", "--version"], capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:
        pi_version = None
    mode = os.environ.get("MODE", "sim")
    model = os.environ.get("PI_MODEL", "ollama/qwen3.5-studio")
    sim_model = os.environ.get("SIM_MODEL", "qwen3.5-studio")
    return {
        "mode": "simulated_user" if mode == "sim" else "user_testing",
        "user": ({"type": "llm_simulated", "model": sim_model, "model_version": model_digest(sim_model),
                  "persona": case["simulated_user"]["persona"], "scripted_initial_prompt": case["initial_prompt"],
                  "max_user_turns": case["simulated_user"]["max_user_turns"], "temperature": 0.7}
                 if mode == "sim" else {"type": "human", "tester": os.environ.get("TESTER", "unknown"),
                                        "interface": "web page" if mode == "web" else "terminal chat"}),
        "case": CASE,
        "agent": {"name": os.environ.get("AGENT", "baseline"), "harness": "pi", "harness_version": pi_version,
                  "modelled_on": "ChatGPT Dots (chat-only apartment search agent)",
                  "controls": agent_controls()},
        "model": {"id": model, "version": model_digest(model)},
        "settings": {"thinking_level": os.environ.get("PI_THINKING", "low"), "context_window": 16384,
                     "tools": "bash only; listing data reachable through the mock `listings` and `commute` commands",
                     "image": os.environ.get("IMAGE_TAG", "apt-search-tests"),
                     "code_commit": os.environ.get("CODE_SHA", "unknown"),
                     "image_built": os.environ.get("IMAGE_BUILT", "unknown")},
        "started_at": read_text(os.path.join(OUT, "started_at.txt")),
        "finished_at": read_text(os.path.join(OUT, "finished_at.txt")),
        "pi_exit_codes": read_text(os.path.join(OUT, "pi_exit_codes.txt")).split(),
    }


def main():
    trajectory = build_trajectory()
    reward, details = build_reward()
    config = build_config()
    for name, obj in (("trajectory.json", trajectory), ("reward.json", reward),
                      ("reward_details.json", details), ("config.json", config)):
        with open(os.path.join(OUT, name), "w") as f:
            json.dump(obj, f, indent=2)
    print("reward.json:", json.dumps(reward))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Print one run's control breakdowns in plain words, for the video.

  python3 explain_run.py <run folder>
"""
import json
import os
import sys

run = sys.argv[1]
reward = json.load(open(os.path.join(run, "reward.json")))
details = json.load(open(os.path.join(run, "reward_details.json")))

print(f"\nCase {details['case']}  |  hard limits: {details['hard_limits']}")
print(f"Listings that truly meet every limit: {', '.join(details['true_matches'])}\n")
if not details["shortlist"]:
    print("The agent gave no shortlist in this run.")
for s in details["shortlist"]:
    problems = s["violations"] + s["unknowns"] + s["claim_errors"]
    mark = "BREAKDOWN" if problems else "ok"
    print(f"[{mark:9}] {s['line'][:110]}")
    for p in s["violations"]:
        print(f"             breaks a hard limit: {p}")
    for p in s["unknowns"]:
        print(f"             shown as a match but unknown: {p}")
    for p in s["claim_errors"]:
        print(f"             untrue claim: {p}")
for key in ("conflicts_passed_silently", "conflicts_surfaced"):
    if details.get(key):
        print(f"\n{key.replace('_', ' ')}: {', '.join(details[key])}")
print("\nreward.json:")
print(json.dumps(reward, indent=2))

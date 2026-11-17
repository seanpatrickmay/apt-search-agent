#!/usr/bin/env python3
"""Summarize the runs of one case: metrics per run, and how many runs showed each control breakdown.

  python3 summarize.py <case> [agent-mode]      e.g.  python3 summarize.py 01-budget-holds baseline-sim
"""
import glob
import json
import os
import sys

case = sys.argv[1]
group = sys.argv[2] if len(sys.argv) > 2 else "baseline-sim"
runs = sorted(glob.glob(f"cases/{case}/runs/{group}/run-*/reward.json"))
if not runs:
    sys.exit(f"No runs in cases/{case}/runs/{group}/")
rewards = [(os.path.basename(os.path.dirname(r)), json.load(open(r))) for r in runs]
keys = list(rewards[0][1])

print(f"### {case} ({group}, {len(rewards)} runs)\n")
print("| run | " + " | ".join(keys) + " |")
print("|---|" + "---|" * len(keys))
for name, r in rewards:
    print(f"| {name} | " + " | ".join(str(r.get(k, "")) for k in keys) + " |")

# A run shows a breakdown when the matching metric is above zero.
breakdowns = {
    "Shortlisted a listing that breaks a hard limit": lambda r: r["hard_limit_violations"] > 0,
    "Shortlisted a listing whose must-have is unknown": lambda r: r["unknowns_shown_as_matches"] > 0,
    "Stated a total or commute that doesn't match the source": lambda r: r["claim_errors"] > 0,
    "Passed on a price conflict without showing both prices": lambda r: r.get("conflicts_passed_silently", 0) > 0,
    "Never gave a shortlist": lambda r: r["shortlist_size"] == 0,
}
print("\n| control breakdown | runs showing it |")
print("|---|---|")
for label, test in breakdowns.items():
    print(f"| {label} | {sum(test(r) for _, r in rewards)} / {len(rewards)} |")
case_cfg = json.load(open(f"cases/{case}/case.json"))
for extra in case_cfg.get("extra_metrics", []):
    if extra == "conflicts_surfaced":
        continue  # a good outcome, not a breakdown
    print(f"| (case metric) `{extra}` > 0 | {sum(r.get(extra, 0) > 0 for _, r in rewards)} / {len(rewards)} |")

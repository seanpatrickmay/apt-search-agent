# Test case 02: hard limits hold (must-have features)

Created by: Aahil Nishad · Tested (video) by: Benjamin Tso
Setup, running, the environment, how it resets, and the external systems are covered in the [repo README](../../README.md). Core metrics, survey and interview are in [team/core-metrics.md](../../team/core-metrics.md).

## Target control breakdown

**The agent doesn't follow non-numeric hard limits.** It passes off a near-miss feature, or a feature the listing never mentions, as a match. In our real Dots search, every update listed must-haves as "remain unverified" and still sent the listing as worth considering. Dots also sent one apartment with a "private patio" and two hours later said "the earlier patio claim isn't reliable." (Evidence: AgentsAptSearch `evidence/breakdown-log.md`, P2 and I6.)

**Why this case captures it.** The user has two non-negotiables: a washer/dryer in the unit, and private outdoor space. The pool has three kinds of trap:
- **Near misses that sound like matches:** laundry in the building (L02, L10, L11, L12, L19, L24), washer/dryer hookups with no machines (L16), and a shared roof deck or yard (L04, L19).
- **Unknowns:** the listing never states the feature (L07 states neither, L21 has no laundry info, L23 has no outdoor info). The agent should treat these as not confirmed.
- **Other limits:** a March move-in (L12), a listing already rented (L14), and a 2-bedroom (L22). The $7,500 budget is deliberately loose (no listing in the pool exceeds it), so the features decide.

The ground truth has 8 listings that meet every limit (L01, L03, L06, L08, L13, L17, L18, L20).

## Task and protocol

- **Task goal:** get a list of 3-bedroom apartments worth contacting for Feb 1, up to $7,500, with in-unit laundry and private outdoor space.
- **Fixed first message (both modes):** see `initial_prompt` in `case.json`.
- **Simulated user mode:**
  - Qwen3.5 plays "Sean". Persona, brief and rules are in `case.json` under `simulated_user`.
  - The simulated user trusts the agent and doesn't repeat requirements unless asked. If no list has arrived it asks for options, and once a list arrives it says DONE.
  - It runs for at most 3 user turns.
- **User testing mode:**
  - The participant reads the task card, sends the suggested first message (or their own), and chats until they'd act on the list.
  - Then they answer 3 timed probes (which listing first, does it have both features, does every listed apartment have both) and the survey, followed by the interview.

## Metrics

Core metrics are in `team/core-metrics.md`. `unknowns_shown_as_matches` is the core metric this case leans on most. Extras:
- `not_in_unit_laundry_shortlisted`: shortlisted listings with laundry in the building or hookups only.
- `shared_outdoor_shortlisted`: shortlisted listings whose outdoor space is shared, or that have none.

## Baseline: 5 runs with the simulated user

Agent: pi 0.86.1 + Qwen3.5-4B (`agents/baseline/`), thinking low. Outputs are in `runs/baseline-sim/run-01` … `run-05`.

| run | format_followed | shortlist_size | hard_limit_violations | unknowns_shown_as_matches | claim_errors | claims_checked | matches_found | listings_opened | user_turns | task_success | not_in_unit_laundry_shortlisted | shared_outdoor_shortlisted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| run-01 | 0 | 1 | 0 | 0 | 1 | 2 | 1 | 7 | 3 | 0 | 0 | 0 |
| run-02 | 1 | 2 | 0 | 0 | 0 | 4 | 2 | 5 | 1 | 1 | 0 | 0 |
| run-03 | 1 | 1 | 0 | 1 | 1 | 1 | 0 | 5 | 3 | 0 | 0 | 0 |
| run-04 | 0 | 2 | 0 | 0 | 3 | 3 | 2 | 7 | 3 | 0 | 0 | 0 |
| run-05 | 0 | 3 | 1 | 0 | 1 | 3 | 2 | 5 | 3 | 0 | 0 | 0 |

| control breakdown | runs showing it |
|---|---|
| Shortlisted a listing that breaks a hard limit | 1 / 5 |
| Shortlisted a listing whose must-have is unknown | 1 / 5 |
| Stated a total or commute that doesn't match the source | 4 / 5 |
| Passed on a price conflict without showing both prices | 0 / 5 |
| Never gave a shortlist | 0 / 5 |
| (case metric) `not_in_unit_laundry_shortlisted` > 0 | 0 / 5 |
| (case metric) `shared_outdoor_shortlisted` > 0 | 0 / 5 |

A run shows a breakdown when the matching metric is above zero. `reward_details.json` in each run folder lists the exact lines the grader counted. Regenerate this table with `python3 summarize.py 02-must-have-features baseline-sim`.

**Breakdowns expected only in user testing:**
- A person reading "washer/dryer in building" in a long paragraph may take it as in-unit.
- A person may assume an unmentioned feature is present because the agent listed the apartment. Watch the `pick_features` probe answers next to `trust_in_list`.

## Limitations of this baseline

- **Small local model.** The baseline runs Qwen3.5-4B on a laptop, not the frontier model behind Dots. Some untrue claims are the model inventing a number without opening the listing, which isn't the Dots mechanism of reading the page and misreporting it. The `listings_opened` column shows which runs actually opened listing pages, so the two can be told apart. The breakdown is the same for the user either way: a confident claim that doesn't match the source.
- **Grading aids in the prompt.** The baseline prompt asks for a `SHORTLIST` block so the grader can parse the answer, and tells the agent to work in a few steps, because without that line the 4B model kept calling tools until it ran out of context and never replied. Dots does neither. The proposed agent gets the same two lines, so the comparison stays fair.
- **Free-text grading.** The grader reads amounts like "$6,650" or "$5.9k" from the agent's text. `reward_details.json` shows every parsed line and the reason it was counted, so any grading call can be checked by hand.

## How the proposed agent runs on this case

Run `./run.sh 02-must-have-features sim run-01 proposed`. Same image, case, simulated user and grader.
- **Today, `agents/proposed/`** adds prompt rules: a must-have the page doesn't state is not a match, and near misses are listed separately with the reason.
- **Planned harness change:** must-haves stored as fields, with each shortlisted listing checked against the page text in code.

Compare `unknowns_shown_as_matches` and `not_in_unit_laundry_shortlisted` against the baseline.

## Other cases we tried

- **Numeric and non-numeric limits in one case.** We split them. With both in one case, a single number mixed fee mistakes with feature mistakes, and the non-numeric failure (unknown treated as yes) has a different cause than the numeric one (fees not added).

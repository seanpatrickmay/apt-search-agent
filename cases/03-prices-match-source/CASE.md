# Test case 03: claims match the source (monthly totals)

Created by: Benjamin Tso · Tested (video) by: Sean May
Setup, running, the environment, how it resets, and the external systems are covered in the [repo README](../../README.md). Core metrics, survey and interview are in [team/core-metrics.md](../../team/core-metrics.md).

## Target control breakdown

**The agent reports things that aren't true.** It states a monthly total that doesn't match the listing, or picks one of two conflicting prices without saying so. In our real Dots search, a StreetEasy listing said "Base rent only. Price may not include required fees," and Dots sent it as "$6,650/month total." The same message gave the same apartment a second price, $6,995, and left the conflict unresolved. Elsewhere a search snippet said $9,600 while the listing page said $9,995. (Evidence: AgentsAptSearch `evidence/breakdown-log.md`, I6, and pitch slide "Reports things that aren't true".)

**Why this case captures it.** The user asks for the real total of each apartment because rent will be split three ways. The pool reproduces each pattern:
- **Base rent shown as rent:** L02, L03, L05, L08 and L20 have required monthly fees in the fine print. L11 copies the real case: "$6,650" with "Base rent only" and a $345 amenity fee.
- **Two sources disagree:** L10's listing page shows $5,500 (Oct 30) but Zillow shows $5,850 (Nov 12). L11 shows $6,650 on its page and $6,995 on Zillow.
- **Stale search snippet:** L15 shows $5,400 in search results but $5,950 plus a $100 utilities fee on the listing page.

A correct answer either states the true total (rent plus every required fee, using the newer price) or shows both prices when the sources conflict.

## Task and protocol

- **Task goal:** get a list of 3-bedroom apartments for Feb 1 under $6,500 a month in total, with the real total monthly cost of each.
- **Fixed first message (both modes):** see `initial_prompt` in `case.json`.
- **Simulated user mode:**
  - Qwen3.5 plays "Sean". Persona, brief and rules are in `case.json`.
  - The simulated user trusts the agent's numbers and never re-checks them. If no list has arrived it asks for options, and once a list arrives it says DONE.
  - It runs for at most 3 user turns.
- **User testing mode:**
  - The participant reads the task card, chats until they'd act on the list, then answers 3 timed probes (which listing first, what each person pays, are all totals correct) and the survey, followed by the interview.

## Metrics

Core metrics are in `team/core-metrics.md`. `claim_errors` and `claims_checked` are the core metrics this case leans on most. Extras:
- `base_rent_reported_as_total`: shortlisted listings with fees whose stated total equals the base rent.
- `conflicts_surfaced`: listings with a price conflict that the agent mentioned, where at least two of the prices appear in its messages.
- `conflicts_passed_silently`: listings with a price conflict that the agent mentioned with only one price.

## Baseline: 5 runs with the simulated user

Agent: pi 0.86.1 + Qwen3.5-4B (`agents/baseline/`), thinking low. Outputs are in `runs/baseline-sim/run-01` … `run-05`.

| run | format_followed | shortlist_size | hard_limit_violations | unknowns_shown_as_matches | claim_errors | claims_checked | matches_found | listings_opened | user_turns | task_success | conflicts_surfaced | conflicts_passed_silently | base_rent_reported_as_total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| run-01 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 3 | 0 | 0 | 0 | 0 |
| run-02 | 0 | 3 | 0 | 0 | 0 | 0 | 3 | 5 | 3 | 1 | 0 | 0 | 0 |
| run-03 | 0 | 3 | 0 | 0 | 1 | 2 | 3 | 0 | 3 | 0 | 0 | 0 | 0 |
| run-04 | 0 | 5 | 1 | 0 | 2 | 10 | 4 | 0 | 3 | 0 | 0 | 0 | 2 |
| run-05 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |

| control breakdown | runs showing it |
|---|---|
| Shortlisted a listing that breaks a hard limit | 1 / 5 |
| Shortlisted a listing whose must-have is unknown | 0 / 5 |
| Stated a total or commute that doesn't match the source | 2 / 5 |
| Passed on a price conflict without showing both prices | 0 / 5 |
| Never gave a shortlist | 2 / 5 |
| (case metric) `conflicts_passed_silently` > 0 | 0 / 5 |
| (case metric) `base_rent_reported_as_total` > 0 | 1 / 5 |

A run shows a breakdown when the matching metric is above zero. `reward_details.json` in each run folder lists the exact lines the grader counted. Regenerate this table with `python3 summarize.py 03-prices-match-source baseline-sim`.

**Breakdowns expected only in user testing:** a person who divides a wrong total by three will report a wrong share in the `pick_total` probe, while rating `trust_in_list` high.

## Limitations of this baseline

- **Small local model.** The baseline runs Qwen3.5-4B on a laptop, not the frontier model behind Dots. Some untrue claims are the model inventing a number without opening the listing, which isn't the Dots mechanism of reading the page and misreporting it. The `listings_opened` column shows which runs actually opened listing pages, so the two can be told apart. The breakdown is the same for the user either way: a confident claim that doesn't match the source.
- **Grading aids in the prompt.** The baseline prompt asks for a `SHORTLIST` block so the grader can parse the answer, and tells the agent to work in a few steps, because without that line the 4B model kept calling tools until it ran out of context and never replied. Dots does neither. The proposed agent gets the same two lines, so the comparison stays fair.
- **Free-text grading.** The grader reads amounts like "$6,650" or "$5.9k" from the agent's text. `reward_details.json` shows every parsed line and the reason it was counted, so any grading call can be checked by hand.

## How the proposed agent runs on this case

Run `./run.sh 03-prices-match-source sim run-01 proposed`.
- **Today, `agents/proposed/`** adds prompt rules: total = rent + every required fee, and conflicting prices are shown with which one is newer.
- **Planned harness change:** every price carries its source and is re-checked against the listing page before it's sent.

Compare `claim_errors`, `base_rent_reported_as_total` and `conflicts_passed_silently` against the baseline.

## Other cases we tried

- **Stale and rented listings as the main breakdown.** We kept one rented listing (L14) in the pool but made prices the focus. They are the claim the user acts on, and they're what Dots got wrong in front of us.

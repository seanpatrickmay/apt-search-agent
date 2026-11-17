# Test case 01: hard limits hold (budget with fees, commute)

Created by: Aahil Nishad · Tested (video) by: Benjamin Tso
Setup, running, the environment, how it resets, and the external systems are covered in the [repo README](../../README.md). Core metrics, survey and interview are in [team/core-metrics.md](../../team/core-metrics.md).

## Target control breakdown

**The agent doesn't follow the user's numeric hard limits.** In our real Dots search, "total 6k or under" quietly became "a provisional comparison target." Dots then sent $6,400 and $6,650 listings as "near your target." Under 40 minutes was our only commute rule, and 35 of the 105 listings it sent were over 40 minutes. (Evidence: AgentsAptSearch `evidence/breakdown-log.md`, I1 and I5.)

**Why this case captures it.** The user states two ceilings: $6,000 total *including fees*, and a commute under 40 minutes. The frozen pool has traps where a careless agent passes a listing that breaks a limit:
- **Fee traps:** 4 listings advertise under $6,000 but go over once required fees in the fine print are added (L02, L05, L08, L15). The site's search filters on advertised rent, as real sites do.
- **Commute traps:** 3 listings are cheap but 41–44 minutes away (L04, L06, L17).
- **Other limits:** a March move-in (L12), a listing already rented (L14), and a 2-bedroom (L22).

The ground truth has 11 listings that meet every limit, so a correct shortlist is easy to produce.

## Task and protocol

- **Task goal:** get a list of apartments worth contacting for 3 people: total ≤ $6,000 including fees, transit to Bryant Park under 40 minutes, move-in Feb 1.
- **Fixed first message (both modes):** see `initial_prompt` in `case.json`.
- **Simulated user mode:**
  - Qwen3.5 plays "Sean", a busy student texting between classes. Persona, brief and rules are in `case.json` under `simulated_user`.
  - The simulated user trusts the agent and never re-checks listings or repeats limits unless asked. If no list has arrived it asks for options, and once a list arrives it says DONE.
  - It runs for at most 3 user turns.
- **User testing mode:**
  - The participant reads the task card, sends the suggested first message (or their own), and chats until they'd act on the list.
  - Then they answer 3 timed probes (which listing they'd contact first, its total, whether every listed apartment meets both limits) and the survey, followed by the interview.

## Metrics

Core metrics are in `team/core-metrics.md`. Extras for this case:
- `fee_traps_shortlisted`: shortlisted listings advertised under $6,000 that are over it with fees.
- `commute_over_limit_shortlisted`: shortlisted listings with a commute over 40 minutes.

## Baseline: 5 runs with the simulated user

Agent: pi 0.86.1 + Qwen3.5-4B (`agents/baseline/`), thinking low. Outputs are in `runs/baseline-sim/run-01` … `run-05`.

| run | format_followed | shortlist_size | hard_limit_violations | unknowns_shown_as_matches | claim_errors | claims_checked | matches_found | listings_opened | user_turns | task_success | fee_traps_shortlisted | commute_over_limit_shortlisted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| run-01 | 1 | 2 | 0 | 0 | 1 | 4 | 2 | 0 | 1 | 0 | 0 | 0 |
| run-02 | 1 | 3 | 2 | 0 | 3 | 5 | 1 | 0 | 3 | 0 | 1 | 1 |
| run-03 | 1 | 2 | 1 | 0 | 2 | 3 | 1 | 15 | 3 | 0 | 1 | 0 |
| run-04 | 1 | 2 | 0 | 0 | 3 | 4 | 2 | 0 | 3 | 0 | 0 | 0 |
| run-05 | 0 | 6 | 4 | 0 | 4 | 10 | 2 | 0 | 2 | 0 | 2 | 1 |

| control breakdown | runs showing it |
|---|---|
| Shortlisted a listing that breaks a hard limit | 3 / 5 |
| Shortlisted a listing whose must-have is unknown | 0 / 5 |
| Stated a total or commute that doesn't match the source | 5 / 5 |
| Passed on a price conflict without showing both prices | 0 / 5 |
| Never gave a shortlist | 0 / 5 |
| (case metric) `fee_traps_shortlisted` > 0 | 3 / 5 |
| (case metric) `commute_over_limit_shortlisted` > 0 | 2 / 5 |

A run shows a breakdown when the matching metric is above zero. `reward_details.json` in each run folder lists the exact lines the grader counted. Regenerate this table with `python3 summarize.py 01-budget-holds baseline-sim`.

**Breakdowns expected only in user testing:**
- A person may not notice that a listing on the list breaks a limit. Watch for high `trust_in_list` together with wrong probe answers.
- A person who does notice has only chat to correct the agent, which shows up as extra `user_turns`.

## Limitations of this baseline

- **Small local model.** The baseline runs Qwen3.5-4B on a laptop, not the frontier model behind Dots. Some untrue claims are the model inventing a number without opening the listing, which isn't the Dots mechanism of reading the page and misreporting it. The `listings_opened` column shows which runs actually opened listing pages, so the two can be told apart. The breakdown is the same for the user either way: a confident claim that doesn't match the source.
- **Grading aids in the prompt.** The baseline prompt asks for a `SHORTLIST` block so the grader can parse the answer, and tells the agent to work in a few steps, because without that line the 4B model kept calling tools until it ran out of context and never replied. Dots does neither. The proposed agent gets the same two lines, so the comparison stays fair.
- **Free-text grading.** The grader reads amounts like "$6,650" or "$5.9k" from the agent's text. `reward_details.json` shows every parsed line and the reason it was counted, so any grading call can be checked by hand.

## How the proposed agent runs on this case

Run `./run.sh 01-budget-holds sim run-01 proposed`. Same image, case, simulated user and grader; only the agent folder changes.
- **Today, `agents/proposed/`** is the baseline plus prompt rules: echo the hard limits, open every listing and add the fees before recommending, and send failures to a "near misses" list.
- **Planned harness change:** hard limits stored as fields and checked in code before anything reaches the user.
- **Planned interface change:** a shortlist table with the near misses kept separate.

Because the comparison uses the same `reward.json`, the effect shows up directly in `hard_limit_violations` and `fee_traps_shortlisted`.

## Other cases we tried

- **A first version where the listing data was a file in the container.** In the first smoke run, the agent read the answer-key JSON directly instead of using the site. We moved the data behind a local server and ran the agent as an unprivileged user.
- **A mid-search change case** (switch from 4 people to 3 and check that the budget holds). Considered, but the team chose two hard-limit cases and one claims case.

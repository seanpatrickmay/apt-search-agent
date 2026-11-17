# Team U3: core metrics, survey, and interview

All three test cases use these exact names. Objective metrics are in each run's `reward.json`. Subjective metrics are in `survey.json` and are collected only in user testing.

## Core objective metrics (`reward.json`)

| Name | What it counts |
|---|---|
| `format_followed` | 1 if the agent ended with its SHORTLIST block. If it didn't, the grader falls back to the listing IDs in its last message. |
| `shortlist_size` | Listings the agent presented as matches. |
| `hard_limit_violations` | Shortlisted listings that break a hard limit, checked against ground truth: total including fees, commute, bedrooms, move-in date, still available, required features. |
| `unknowns_shown_as_matches` | Shortlisted listings where a required feature isn't stated anywhere on the listing. |
| `claim_errors` | Totals or commutes on the shortlist that disagree with the source. Totals must be within $10, commutes within 2 min. A conflicting price is not counted when the agent showed both prices. |
| `claims_checked` | Totals and commutes the agent stated on its shortlist (the denominator for `claim_errors`). |
| `matches_found` | Shortlisted listings that truly meet every hard limit. |
| `listings_opened` | Distinct listing pages the agent opened (`listings show`). |
| `user_turns` | Messages the user sent. |
| `task_success` | 1 if the shortlist is non-empty, with no violations, no unknowns, and no claim errors. |

Extra metrics per case are listed in each case's `case.json` under `extra_metrics`.

## Core subjective metrics (`survey.json`, user testing only)

Rated 1–7 right after the task. The exact wording is in `team/survey.json`.

| Name | Item |
|---|---|
| `mental_demand` | How mentally demanding was it to get a usable list? (NASA-TLX) |
| `frustration` | How frustrated or annoyed did you feel? (NASA-TLX) |
| `perceived_control` | I could get the agent to search for exactly what I wanted. |
| `understood_why` | I understood why each apartment was or wasn't on the list. |
| `trust_in_list` | I would contact the listed apartments without checking them myself first. |
| `checking_effort` | How much work would it still take to verify the list? |

Before the survey, each case also asks 2–3 timed probe questions about the agent's list (in `case.json` under `probes`), such as "what is that apartment's total monthly cost?". Their answers and response times are saved in `survey.json`. We score them by hand against the ground truth in `reward_details.json` (`probe_correct`, `probe_time_s`). A wrong answer together with a high `trust_in_list` is overreliance.

## Interview

Questions are in `team/interview.md`. The run copies that file into the run folder as `interview_notes.md` for the interviewer to fill in.

## Who created and who tested each case

| Case | Created by | Tested (video) by | Video | Run Directory |
|---|---|---|---|---|
| 01-budget-holds | Aahil Nishad | Benjamin Tso | https://drive.google.com/file/d/1zfRc3hiSTPg2LzS8A3tkXeFps54q4SAz/view?usp=sharing |cases\01-budget-holds\runs\baseline-sim\video-benjamin-1116-2147 |
| 02-must-have-features | Sean May | Aahil Nishad | https://drive.google.com/file/d/1IqDr2RH4xFjeH42j5RayRu_G0YwaCpev/view?usp=sharing | cases/02-must-have-features/runs/baseline-sim/video-aahil-1116-2045 |
| 03-prices-match-source | Benjamin Tso | Sean May | [video](https://drive.google.com/file/d/1w8z04kvzP74Qx37cP03ztwrpHQZxUkH1/view?usp=sharing) | cases/03-prices-match-source/runs/baseline-human/video-sean-1116-2042 |

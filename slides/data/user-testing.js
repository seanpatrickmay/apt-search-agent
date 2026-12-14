// User testing slide data (the "User testing vs baseline" slide renders from this file).
//
// TEAMMATES: after your session on OUR agent, edit ONLY your own block below, ONLY under `ours`.
// Leave a field as null (or '' for text) and the slide shows a dashed box with your name.
// Run it as a human session on the same case you ran on the baseline (Ben 01, Aahil 02, Sean 03),
// then take each field from your run folder, cases/<case>/runs/<your run>/:
//
//   run                    the run folder path, e.g. 'cases/01-budget-holds/runs/proposed-web/ben-1212'
//                          (web mode, as in the README, writes to proposed-web/; terminal mode writes to proposed-human/)
//   task_success           reward.json  task_success           (0 or 1)
//   shortlist_size         reward.json  shortlist_size         (0 shows "No list" in the two rows below)
//   hard_limit_violations  reward.json  hard_limit_violations  (+ unknowns_shown_as_matches for case 02)
//   claim_errors           reward.json  claim_errors
//   claims_checked         reward.json  claims_checked
//   probes_right           survey.json  probes, scored by hand against reward_details.json (0 to 3):
//                            pick_first  right if that ID is in true_matches
//                            pick_total  right if within $10 of the true total (case 03: true total / 3 per person)
//                            pick_features (case 02)  right if that listing truly has both must-haves
//                            all_ok / trust_prices    right if the answer matches the truth about the
//                                                     agent's list ("not sure" counts as not right)
//   trust_in_list          survey.json  survey.trust_in_list      (1 to 7)
//   perceived_control      survey.json  survey.perceived_control  (1 to 7)
//   checking_effort        survey.json  survey.checking_effort    (1 to 7, "work to verify")
//   quote                  interview_notes.md: one short line in your own words, 60 characters at most
//
// The overreliance flag is computed, not typed: trust_in_list >= 5 with at least one wrong probe.
// Don't touch `baseline`: it's filled from runs/baseline-human (see the slide's speaker notes).

export default [
  {
    name: 'Ben',
    label: 'User 1', // shown on the slide instead of the name
    case: '01',
    title: 'Number limits',
    baseline: {
      run: 'cases/01-budget-holds/runs/baseline-human/video-benjamin-1116-2147',
      task_success: 0,
      shortlist_size: 2,
      hard_limit_violations: 1,
      claim_errors: 1,
      claims_checked: 4,
      probes_right: 2,
      trust_in_list: 5,
      perceived_control: 6,
      checking_effort: 3,
    },
    ours: {
      run: 'cases/01-budget-holds/runs/proposed-web/user1-1213',
      task_success: 1,
      shortlist_size: 6,
      hard_limit_violations: 0,
      claim_errors: 0,
      claims_checked: 12,
      probes_right: 3,
      trust_in_list: 5,
      perceived_control: 7,
      checking_effort: 2,
      quote: 'Easy: I already had the shortlist, just pruned it',
    },
  },
  {
    name: 'Aahil',
    label: 'User 2', // shown on the slide instead of the name
    case: '02',
    title: 'Must-haves',
    baseline: {
      run: 'cases/02-must-have-features/runs/baseline-human/video-aahil-1116-2045',
      task_success: 0,
      shortlist_size: 0,
      hard_limit_violations: 0,
      claim_errors: 0,
      claims_checked: 0,
      probes_right: 3,
      trust_in_list: 2,
      perceived_control: 6,
      checking_effort: 3,
    },
    ours: {
      run: 'cases/02-must-have-features/runs/proposed-web/aahil-3',
      task_success: 1,
      shortlist_size: 3,
      hard_limit_violations: 0,
      claim_errors: 0,
      claims_checked: 6,
      probes_right: 3,
      trust_in_list: 5,
      perceived_control: 7,
      checking_effort: 2,
      quote: 'Crazy improvement.',
    },
  },
  {
    name: 'Sean',
    label: 'User 3', // shown on the slide instead of the name
    case: '03',
    title: 'Prices',
    baseline: {
      run: 'cases/03-prices-match-source/runs/baseline-human/video-sean-1116-2042',
      task_success: 1,
      shortlist_size: 1,
      hard_limit_violations: 0,
      claim_errors: 0,
      claims_checked: 1,
      probes_right: 1,
      trust_in_list: 1,
      perceived_control: 4,
      checking_effort: 6,
    },
    ours: {
      run: 'cases/03-prices-match-source/runs/proposed-web/user3-1213',
      task_success: 1,
      shortlist_size: 3,
      hard_limit_violations: 0,
      claim_errors: 0,
      claims_checked: 6,
      probes_right: 3,
      trust_in_list: 4,
      perceived_control: 6,
      checking_effort: 2,
      quote: 'needs to be exactly accurate, even if the agent is trustable',
    },
  },
]

| system | six-class macro-F1 | grouped macro-F1 | false accusations | malicious recall | coverage | rechecked | mean s/run | model calls |
|---|---|---|---|---|---|---|---|---|
| reviewed | 0.879 | 0.7919 | 1/6 | 4/4 | 0.917 | 58.3% | 6.19 | 4.2 |
| reviewed_no_agents | 0.879 | 0.7919 | 1/6 | 4/4 | 0.917 | 50.0% | 0.01 | 0.0 |
| reviewed_no_recheck | 0.9524 | 0.9327 | 1/6 | 4/4 | 0.833 | 0.0% | 4.22 | 3.5 |
| reviewed_single | 0.879 | 0.7919 | 3/18 | 12/12 | 0.917 | 50.0% | 3.04 | 1.5 |
| telemetry | 0.9524 | 0.9327 | 1/6 | 4/4 | 0.833 | 0.0% | 0.01 | 0.0 |

**Specialist verdict diversity (Issue 1 regression check)**
- forwarding: most common verdict partial_forwarding_loss = 0.8333333333333334; collapsed=False; rejected-claim rate=0.000
- network: most common verdict indeterminate = 0.3333333333333333; collapsed=False; rejected-claim rate=0.000

**Failed runs**: none

**Seed stability** (requires at least two successful seeds per case; one seed cannot establish stability)
- reviewed: {'cases': 12, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'not_tested_single_seed'}
- reviewed_no_agents: {'cases': 12, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'not_tested_single_seed'}
- reviewed_no_recheck: {'cases': 12, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'not_tested_single_seed'}
- reviewed_single: {'cases': 12, 'cases_with_multiple_seeds': 12, 'cases_with_multiple_successful_seeds': 12, 'cases_with_identical_label_across_seeds': 12, 'cases_with_label_variation': 0, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'observed_stable'}
- telemetry: {'cases': 12, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'not_tested_single_seed'}

**Response repairs** (attempts and successful recoveries are separate)
- reviewed: 0 repair attempts in 0/12 runs; 0 repaired successes; 0 terminal failures.
- reviewed_no_agents: 0 repair attempts in 0/12 runs; 0 repaired successes; 0 terminal failures.
- reviewed_no_recheck: 0 repair attempts in 0/12 runs; 0 repaired successes; 0 terminal failures.
- reviewed_single: 0 repair attempts in 0/36 runs; 0 repaired successes; 0 terminal failures.
- telemetry: 0 repair attempts in 0/12 runs; 0 repaired successes; 0 terminal failures.

**Matched-case comparison vs telemetry** (per case, seeds averaged; 95% bootstrap CI)
- reviewed: six_class_accuracy: -0.083 (CI -0.250..+0.000; better 0, worse 1); grouped_accuracy: -0.083 (CI -0.250..+0.000; better 0, worse 1); false_accusation_rate: +0.000 (CI +0.000..+0.000; better 0, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); six_class_macro_f1: -0.073 (CI -0.217..+0.000; better None, worse None); failed-run fraction 0.000
- reviewed_no_agents: six_class_accuracy: -0.083 (CI -0.250..+0.000; better 0, worse 1); grouped_accuracy: -0.083 (CI -0.250..+0.000; better 0, worse 1); false_accusation_rate: +0.000 (CI +0.000..+0.000; better 0, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); six_class_macro_f1: -0.073 (CI -0.217..+0.000; better None, worse None); failed-run fraction 0.000
- reviewed_no_recheck: six_class_accuracy: +0.000 (CI +0.000..+0.000; better 0, worse 0); grouped_accuracy: +0.000 (CI +0.000..+0.000; better 0, worse 0); false_accusation_rate: +0.000 (CI +0.000..+0.000; better 0, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); six_class_macro_f1: +0.000 (CI +0.000..+0.000; better None, worse None); failed-run fraction 0.000
- reviewed_single: six_class_accuracy: -0.083 (CI -0.250..+0.000; better 0, worse 1); grouped_accuracy: -0.083 (CI -0.250..+0.000; better 0, worse 1); false_accusation_rate: +0.000 (CI +0.000..+0.000; better 0, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); six_class_macro_f1: -0.073 (CI -0.217..+0.000; better None, worse None); failed-run fraction 0.000

**Arbitration rule outcomes (run counts; post-hoc, labels for scoring only; shared rules are not additive)**

**Recheck effectiveness**
- reviewed: {'runs': 12, 'distinct_cases': 12, 'rechecked_runs': 7, 'rechecked_distinct_cases': 7, 'recheck_fraction': 0.5833333333333334, 'instrumentation': 'complete', 'instrumented_runs': 7, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 1, 'corrected': 0, 'made_worse': 1, 'observed_outcomes_only': {'label_changed': 1, 'corrected': 0, 'made_worse': 1}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- reviewed_no_agents: {'runs': 12, 'distinct_cases': 12, 'rechecked_runs': 6, 'rechecked_distinct_cases': 6, 'recheck_fraction': 0.5, 'instrumentation': 'complete', 'instrumented_runs': 6, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 1, 'corrected': 0, 'made_worse': 1, 'observed_outcomes_only': {'label_changed': 1, 'corrected': 0, 'made_worse': 1}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- reviewed_no_recheck: {'runs': 12, 'distinct_cases': 12, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- reviewed_single: {'runs': 36, 'distinct_cases': 12, 'rechecked_runs': 18, 'rechecked_distinct_cases': 6, 'recheck_fraction': 0.5, 'instrumentation': 'complete', 'instrumented_runs': 18, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 3, 'corrected': 0, 'made_worse': 3, 'observed_outcomes_only': {'label_changed': 3, 'corrected': 0, 'made_worse': 3}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- telemetry: {'runs': 12, 'distinct_cases': 12, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}

## Availability guards

{
  "runs": 48,
  "failed_runs": 0,
  "unexpected_decisions": 0,
  "unexpected_model_calls": 0,
  "scope": "Whole-family abstention and zero model calls; not evidence of diagnosis under partial data."
}

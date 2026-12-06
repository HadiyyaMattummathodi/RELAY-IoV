| system | six-class macro-F1 | grouped macro-F1 | false accusations | malicious recall | coverage | rechecked | mean s/run | model calls |
|---|---|---|---|---|---|---|---|---|
| reviewed | 0.8324 | 0.8270 | 18/282 | 159/219 | 0.750 | 22.0% | 4.65 | 3.4 |
| reviewed_no_agents | 0.8364 | 0.8339 | 6/94 | 53/73 | 0.745 | 8.5% | 0.03 | 0.0 |
| reviewed_no_recheck | 0.8342 | 0.8217 | 15/282 | 159/219 | 0.725 | 0.0% | 3.83 | 3.1 |
| reviewed_single | 0.8364 | 0.8339 | 18/282 | 159/219 | 0.745 | 8.5% | 2.04 | 1.1 |
| telemetry | 0.8342 | 0.8217 | 5/94 | 53/73 | 0.725 | 0.0% | 0.03 | 0.0 |
| telemetry_detail | 0.8324 | 0.8285 | 6/94 | 53/73 | 0.755 | 0.0% | 0.03 | 0.0 |
| threshold | N/A (grouped rule) | 0.4387 | 13/94 | 42/73 | 1.000 | 0.0% | 0.00 | 0.0 |

**Specialist verdict diversity (Issue 1 regression check)**
- forwarding: most common verdict partial_forwarding_loss = 0.65; collapsed=False; rejected-claim rate=0.000
- network: most common verdict indeterminate = 0.39666666666666667; collapsed=False; rejected-claim rate=0.000

**Failed runs**: none

**Seed stability** (requires at least two successful seeds per case; one seed cannot establish stability)
- reviewed: {'cases': 200, 'cases_with_multiple_seeds': 200, 'cases_with_multiple_successful_seeds': 200, 'cases_with_identical_label_across_seeds': 200, 'cases_with_label_variation': 0, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'observed_stable'}
- reviewed_no_agents: {'cases': 200, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'not_tested_single_seed'}
- reviewed_no_recheck: {'cases': 200, 'cases_with_multiple_seeds': 200, 'cases_with_multiple_successful_seeds': 200, 'cases_with_identical_label_across_seeds': 200, 'cases_with_label_variation': 0, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'observed_stable'}
- reviewed_single: {'cases': 200, 'cases_with_multiple_seeds': 200, 'cases_with_multiple_successful_seeds': 200, 'cases_with_identical_label_across_seeds': 200, 'cases_with_label_variation': 0, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'observed_stable'}
- telemetry: {'cases': 200, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'not_tested_single_seed'}
- telemetry_detail: {'cases': 200, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'not_tested_single_seed'}
- threshold: {'cases': 200, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'grouped', 'assessment': 'not_tested_single_seed'}

**Response repairs** (attempts and successful recoveries are separate)
- reviewed: 0 repair attempts in 0/600 runs; 0 repaired successes; 0 terminal failures.
- reviewed_no_agents: 0 repair attempts in 0/200 runs; 0 repaired successes; 0 terminal failures.
- reviewed_no_recheck: 0 repair attempts in 0/600 runs; 0 repaired successes; 0 terminal failures.
- reviewed_single: 0 repair attempts in 0/600 runs; 0 repaired successes; 0 terminal failures.
- telemetry: 0 repair attempts in 0/200 runs; 0 repaired successes; 0 terminal failures.
- telemetry_detail: 0 repair attempts in 0/200 runs; 0 repaired successes; 0 terminal failures.
- threshold: 0 repair attempts in 0/200 runs; 0 repaired successes; 0 terminal failures.

**Matched-case comparison vs telemetry** (per case, seeds averaged; 95% bootstrap CI)
- reviewed: six_class_accuracy: +0.000 (CI -0.025..+0.025; better 3, worse 3); grouped_accuracy: +0.005 (CI -0.020..+0.030; better 4, worse 3); false_accusation_rate: +0.011 (CI +0.000..+0.032; better 0, worse 1); malicious_recall: +0.000 (CI -0.041..+0.041; better 1, worse 1); six_class_macro_f1: -0.002 (CI -0.024..+0.020; better None, worse None); failed-run fraction 0.000
- reviewed_no_agents: six_class_accuracy: +0.005 (CI -0.015..+0.025; better 3, worse 2); grouped_accuracy: +0.010 (CI -0.015..+0.035; better 4, worse 2); false_accusation_rate: +0.011 (CI +0.000..+0.032; better 0, worse 1); malicious_recall: +0.000 (CI -0.041..+0.041; better 1, worse 1); six_class_macro_f1: +0.002 (CI -0.018..+0.022; better None, worse None); failed-run fraction 0.000
- reviewed_no_recheck: six_class_accuracy: +0.000 (CI +0.000..+0.000; better 0, worse 0); grouped_accuracy: +0.000 (CI +0.000..+0.000; better 0, worse 0); false_accusation_rate: +0.000 (CI +0.000..+0.000; better 0, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); six_class_macro_f1: +0.000 (CI +0.000..+0.000; better None, worse None); failed-run fraction 0.000
- reviewed_single: six_class_accuracy: +0.005 (CI -0.015..+0.025; better 3, worse 2); grouped_accuracy: +0.010 (CI -0.015..+0.035; better 4, worse 2); false_accusation_rate: +0.011 (CI +0.000..+0.032; better 0, worse 1); malicious_recall: +0.000 (CI -0.041..+0.041; better 1, worse 1); six_class_macro_f1: +0.002 (CI -0.018..+0.022; better None, worse None); failed-run fraction 0.000
- telemetry_detail: six_class_accuracy: +0.000 (CI -0.025..+0.025; better 3, worse 3); grouped_accuracy: +0.005 (CI -0.020..+0.030; better 4, worse 3); false_accusation_rate: +0.011 (CI +0.000..+0.032; better 0, worse 1); malicious_recall: +0.000 (CI -0.041..+0.041; better 1, worse 1); six_class_macro_f1: -0.002 (CI -0.024..+0.019; better None, worse None); failed-run fraction 0.000
- threshold: grouped_accuracy: -0.225 (CI -0.300..-0.145; better 14, worse 59); false_accusation_rate: +0.085 (CI +0.011..+0.160; better 3, worse 11); malicious_recall: -0.151 (CI -0.260..-0.041; better 4, worse 15); failed-run fraction 0.000

**Arbitration rule outcomes (run counts; post-hoc, labels for scoring only; shared rules are not additive)**

**Recheck effectiveness**
- reviewed: {'runs': 600, 'distinct_cases': 200, 'rechecked_runs': 132, 'rechecked_distinct_cases': 44, 'recheck_fraction': 0.22, 'instrumentation': 'complete', 'instrumented_runs': 132, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 24, 'corrected': 9, 'made_worse': 9, 'observed_outcomes_only': {'label_changed': 24, 'corrected': 9, 'made_worse': 9}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- reviewed_no_agents: {'runs': 200, 'distinct_cases': 200, 'rechecked_runs': 17, 'rechecked_distinct_cases': 17, 'recheck_fraction': 0.085, 'instrumentation': 'complete', 'instrumented_runs': 17, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 7, 'corrected': 3, 'made_worse': 2, 'observed_outcomes_only': {'label_changed': 7, 'corrected': 3, 'made_worse': 2}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- reviewed_no_recheck: {'runs': 600, 'distinct_cases': 200, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- reviewed_single: {'runs': 600, 'distinct_cases': 200, 'rechecked_runs': 51, 'rechecked_distinct_cases': 17, 'recheck_fraction': 0.085, 'instrumentation': 'complete', 'instrumented_runs': 51, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 21, 'corrected': 9, 'made_worse': 6, 'observed_outcomes_only': {'label_changed': 21, 'corrected': 9, 'made_worse': 6}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- telemetry: {'runs': 200, 'distinct_cases': 200, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- telemetry_detail: {'runs': 200, 'distinct_cases': 200, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- threshold: {'runs': 200, 'distinct_cases': 200, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}

## Availability guards

{
  "runs": 160,
  "failed_runs": 0,
  "unexpected_decisions": 0,
  "unexpected_model_calls": 0,
  "scope": "Whole-family abstention and zero model calls; not evidence of diagnosis under partial data."
}

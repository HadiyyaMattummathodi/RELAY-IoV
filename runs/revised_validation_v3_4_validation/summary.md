| system | six-class macro-F1 | grouped macro-F1 | false accusations | malicious recall | coverage | rechecked | mean s/run | model calls |
|---|---|---|---|---|---|---|---|---|
| reviewed | 0.9424 | 0.9348 | 6/180 | 114/120 | 0.858 | 12.5% | 4.23 | 3.2 |
| reviewed_no_agents | 0.9424 | 0.9348 | 2/60 | 38/40 | 0.858 | 4.2% | 0.03 | 0.0 |
| reviewed_no_recheck | 0.9506 | 0.9481 | 6/180 | 114/120 | 0.850 | 0.0% | 3.71 | 3.0 |
| reviewed_single | 0.9424 | 0.9348 | 6/180 | 114/120 | 0.858 | 4.2% | 1.90 | 1.0 |
| telemetry | 0.9506 | 0.9481 | 2/60 | 38/40 | 0.850 | 0.0% | 0.03 | 0.0 |
| telemetry_detail | 0.9183 | 0.9146 | 4/60 | 37/40 | 0.858 | 0.0% | 0.03 | 0.0 |
| threshold | N/A (grouped rule) | 0.4898 | 3/60 | 25/40 | 1.000 | 0.0% | 0.00 | 0.0 |

**Specialist verdict diversity (Issue 1 regression check)**
- forwarding: most common verdict partial_forwarding_loss = 0.65; collapsed=False; rejected-claim rate=0.000
- network: most common verdict indeterminate = 0.3425925925925926; collapsed=False; rejected-claim rate=0.000

**Failed runs**: none

**Seed stability** (requires at least two successful seeds per case; one seed cannot establish stability)
- reviewed: {'cases': 120, 'cases_with_multiple_seeds': 120, 'cases_with_multiple_successful_seeds': 120, 'cases_with_identical_label_across_seeds': 120, 'cases_with_label_variation': 0, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'observed_stable'}
- reviewed_no_agents: {'cases': 120, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'not_tested_single_seed'}
- reviewed_no_recheck: {'cases': 120, 'cases_with_multiple_seeds': 120, 'cases_with_multiple_successful_seeds': 120, 'cases_with_identical_label_across_seeds': 120, 'cases_with_label_variation': 0, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'observed_stable'}
- reviewed_single: {'cases': 120, 'cases_with_multiple_seeds': 120, 'cases_with_multiple_successful_seeds': 120, 'cases_with_identical_label_across_seeds': 120, 'cases_with_label_variation': 0, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'observed_stable'}
- telemetry: {'cases': 120, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'not_tested_single_seed'}
- telemetry_detail: {'cases': 120, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'six_class', 'assessment': 'not_tested_single_seed'}
- threshold: {'cases': 120, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'grouped', 'assessment': 'not_tested_single_seed'}

**Response repairs** (attempts and successful recoveries are separate)
- reviewed: 0 repair attempts in 0/360 runs; 0 repaired successes; 0 terminal failures.
- reviewed_no_agents: 0 repair attempts in 0/120 runs; 0 repaired successes; 0 terminal failures.
- reviewed_no_recheck: 0 repair attempts in 0/360 runs; 0 repaired successes; 0 terminal failures.
- reviewed_single: 0 repair attempts in 0/360 runs; 0 repaired successes; 0 terminal failures.
- telemetry: 0 repair attempts in 0/120 runs; 0 repaired successes; 0 terminal failures.
- telemetry_detail: 0 repair attempts in 0/120 runs; 0 repaired successes; 0 terminal failures.
- threshold: 0 repair attempts in 0/120 runs; 0 repaired successes; 0 terminal failures.

**Matched-case comparison vs telemetry** (per case, seeds averaged; 95% bootstrap CI)
- reviewed: six_class_accuracy: -0.008 (CI -0.025..+0.000; better 0, worse 1); grouped_accuracy: -0.008 (CI -0.025..+0.000; better 0, worse 1); false_accusation_rate: +0.000 (CI +0.000..+0.000; better 0, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); six_class_macro_f1: -0.008 (CI -0.028..+0.000; better None, worse None); failed-run fraction 0.000
- reviewed_no_agents: six_class_accuracy: -0.008 (CI -0.025..+0.000; better 0, worse 1); grouped_accuracy: -0.008 (CI -0.025..+0.000; better 0, worse 1); false_accusation_rate: +0.000 (CI +0.000..+0.000; better 0, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); six_class_macro_f1: -0.008 (CI -0.028..+0.000; better None, worse None); failed-run fraction 0.000
- reviewed_no_recheck: six_class_accuracy: +0.000 (CI +0.000..+0.000; better 0, worse 0); grouped_accuracy: +0.000 (CI +0.000..+0.000; better 0, worse 0); false_accusation_rate: +0.000 (CI +0.000..+0.000; better 0, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); six_class_macro_f1: +0.000 (CI +0.000..+0.000; better None, worse None); failed-run fraction 0.000
- reviewed_single: six_class_accuracy: -0.008 (CI -0.025..+0.000; better 0, worse 1); grouped_accuracy: -0.008 (CI -0.025..+0.000; better 0, worse 1); false_accusation_rate: +0.000 (CI +0.000..+0.000; better 0, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); six_class_macro_f1: -0.008 (CI -0.028..+0.000; better None, worse None); failed-run fraction 0.000
- telemetry_detail: six_class_accuracy: -0.033 (CI -0.067..-0.008; better 0, worse 4); grouped_accuracy: -0.033 (CI -0.067..-0.008; better 0, worse 4); false_accusation_rate: +0.033 (CI +0.000..+0.083; better 0, worse 2); malicious_recall: -0.025 (CI -0.075..+0.000; better 0, worse 1); six_class_macro_f1: -0.032 (CI -0.067..-0.007; better None, worse None); failed-run fraction 0.000
- threshold: grouped_accuracy: -0.267 (CI -0.350..-0.183; better 2, worse 34); false_accusation_rate: +0.017 (CI -0.050..+0.083; better 2, worse 3); malicious_recall: -0.325 (CI -0.475..-0.175; better 0, worse 13); failed-run fraction 0.000

**Arbitration rule outcomes (run counts; post-hoc, labels for scoring only; shared rules are not additive)**

**Recheck effectiveness**
- reviewed: {'runs': 360, 'distinct_cases': 120, 'rechecked_runs': 45, 'rechecked_distinct_cases': 15, 'recheck_fraction': 0.125, 'instrumentation': 'complete', 'instrumented_runs': 45, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 3, 'corrected': 0, 'made_worse': 3, 'observed_outcomes_only': {'label_changed': 3, 'corrected': 0, 'made_worse': 3}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- reviewed_no_agents: {'runs': 120, 'distinct_cases': 120, 'rechecked_runs': 5, 'rechecked_distinct_cases': 5, 'recheck_fraction': 0.041666666666666664, 'instrumentation': 'complete', 'instrumented_runs': 5, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 1, 'corrected': 0, 'made_worse': 1, 'observed_outcomes_only': {'label_changed': 1, 'corrected': 0, 'made_worse': 1}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- reviewed_no_recheck: {'runs': 360, 'distinct_cases': 120, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- reviewed_single: {'runs': 360, 'distinct_cases': 120, 'rechecked_runs': 15, 'rechecked_distinct_cases': 5, 'recheck_fraction': 0.041666666666666664, 'instrumentation': 'complete', 'instrumented_runs': 15, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 3, 'corrected': 0, 'made_worse': 3, 'observed_outcomes_only': {'label_changed': 3, 'corrected': 0, 'made_worse': 3}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- telemetry: {'runs': 120, 'distinct_cases': 120, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- telemetry_detail: {'runs': 120, 'distinct_cases': 120, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- threshold: {'runs': 120, 'distinct_cases': 120, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
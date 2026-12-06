# V3.3 CPU development evaluation

Existing validation data only; not a fresh or untouched test.

Session-cluster bootstrap:1000 validation cases belong to995 sessions. Predictions are unchanged.

| system | macro-F1 | false accusations | malicious recall | coverage | rechecked | mean s/run | model calls |
|---|---|---|---|---|---|---|---|
| reviewed_no_agents | 0.9514 | 14/501 | 319/334 | 0.854 | 5.5% | 0.01 | 0.0 |
| telemetry | 0.9426 | 15/501 | 313/334 | 0.856 | 0.0% | 0.01 | 0.0 |
| telemetry_detail | 0.9445 | 20/501 | 320/334 | 0.854 | 0.0% | 0.01 | 0.0 |

**Specialist verdict diversity (Issue 1 regression check)**
- forwarding: most common verdict None = None; collapsed=False; rejected-claim rate=not observed
- network: most common verdict None = None; collapsed=False; rejected-claim rate=not observed

**Failed runs**: none

**Seed stability** (requires at least two successful seeds per case; one seed cannot establish stability)
- reviewed_no_agents: {'cases': 1000, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'assessment': 'not_tested_single_seed'}
- telemetry: {'cases': 1000, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'assessment': 'not_tested_single_seed'}
- telemetry_detail: {'cases': 1000, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'assessment': 'not_tested_single_seed'}

**Matched-case comparison vs telemetry** (per case, seeds averaged; 95% bootstrap CI)
- reviewed_no_agents: six_class_accuracy: +0.009 (CI +0.002..+0.017; better 12, worse 3); false_accusation_rate: -0.002 (CI -0.012..+0.006; better 3, worse 2); malicious_recall: +0.018 (CI +0.006..+0.033; better 6, worse 0); six_class_macro_f1: +0.009 (CI +0.002..+0.016; better None, worse None); failed-run fraction 0.000
- telemetry_detail: six_class_accuracy: +0.002 (CI -0.008..+0.012; better 15, worse 13); false_accusation_rate: +0.010 (CI -0.004..+0.024; better 3, worse 8); malicious_recall: +0.021 (CI +0.003..+0.039; better 8, worse 1); six_class_macro_f1: +0.002 (CI -0.008..+0.012; better None, worse None); failed-run fraction 0.000

**Arbitration rule outcomes (run counts; post-hoc, labels for scoring only; shared rules are not additive)**

**Recheck effectiveness**
- reviewed_no_agents: {'runs': 1000, 'distinct_cases': 1000, 'rechecked_runs': 55, 'rechecked_distinct_cases': 55, 'recheck_fraction': 0.055, 'instrumentation': 'complete', 'instrumented_runs': 55, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 15, 'corrected': 12, 'made_worse': 3, 'observed_outcomes_only': {'label_changed': 15, 'corrected': 12, 'made_worse': 3}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- telemetry: {'runs': 1000, 'distinct_cases': 1000, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}
- telemetry_detail: {'runs': 1000, 'distinct_cases': 1000, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}

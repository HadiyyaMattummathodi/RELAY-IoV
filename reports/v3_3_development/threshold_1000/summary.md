# Fixed threshold: development validation

Fixed grouped threshold control on existing development validation; no retuning or test data.

| system | six-class macro-F1 | grouped macro-F1 | false accusations | malicious recall | coverage | rechecked | mean s/run | model calls |
|---|---|---|---|---|---|---|---|---|
| threshold | N/A (grouped rule) | 0.4792 | 27/501 | 202/334 | 1.000 | 0.0% | 0.00 | 0.0 |

**Specialist verdict diversity (Issue 1 regression check)**
- forwarding: most common verdict None = None; collapsed=False; rejected-claim rate=not observed
- network: most common verdict None = None; collapsed=False; rejected-claim rate=not observed

**Failed runs**: none

**Seed stability** (requires at least two successful seeds per case; one seed cannot establish stability)
- threshold: {'cases': 1000, 'cases_with_multiple_seeds': 0, 'cases_with_multiple_successful_seeds': 0, 'cases_with_identical_label_across_seeds': None, 'cases_with_label_variation': None, 'cases_with_failed_runs': 0, 'complete_seed_panels': True, 'label_space': 'grouped', 'assessment': 'not_tested_single_seed'}

**Matched-case comparison vs telemetry** (per case, seeds averaged; 95% bootstrap CI)
- threshold: ; failed-run fraction 0.000

**Arbitration rule outcomes (run counts; post-hoc, labels for scoring only; shared rules are not additive)**

**Recheck effectiveness**
- threshold: {'runs': 1000, 'distinct_cases': 1000, 'rechecked_runs': 0, 'rechecked_distinct_cases': 0, 'recheck_fraction': 0.0, 'instrumentation': 'not_used', 'instrumented_runs': 0, 'unobserved_outcome_runs': 0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0, 'observed_outcomes_only': {'label_changed': 0, 'corrected': 0, 'made_worse': 0}, 'scope': 'Before/after diagnostic proposals at raw inspection, not the final arbitration decision. Missing event records do not prove no effect.'}

| system | macro-F1 | false accusations | malicious recall | coverage | rechecked | mean s/case | model calls |
|---|---|---|---|---|---|---|---|
| arb_no_agents | 0.9506 | 2/60 | 38/40 | 0.850 | 4.2% | 0.01 | 0.0 |
| arb_no_recheck | 0.9502 | 3/180 | 114/120 | 0.842 | 0.0% | 3.63 | 3.0 |
| arb_single | 0.9502 | 3/180 | 114/120 | 0.842 | 3.3% | 1.61 | 1.0 |
| arbitrated | 0.9502 | 3/180 | 114/120 | 0.842 | 0.0% | 3.82 | 3.0 |
| collaborative | 0.9183 | 12/180 | 111/120 | 0.858 | 100.0% | 12.26 | 6.0 |
| single | 0.9183 | 12/180 | 111/120 | 0.858 | 86.4% | 3.91 | 1.9 |
| telemetry | 0.9506 | 2/60 | 38/40 | 0.850 | 0.0% | 0.01 | 0.0 |

**Specialist verdict diversity (Issue 1 regression check)**
- forwarding: most common verdict partial_forwarding_loss = 0.65; collapsed=False; rejected-claim rate=0.000
- network: most common verdict none_supported = 0.45; collapsed=False; rejected-claim rate=0.000

**Failed runs**: none

**Seed stability** (label identical across seeds; LLM text may still vary)
- arb_no_agents: {'cases': 120, 'cases_with_identical_label_across_seeds': 120}
- arb_no_recheck: {'cases': 120, 'cases_with_identical_label_across_seeds': 120}
- arb_single: {'cases': 120, 'cases_with_identical_label_across_seeds': 120}
- arbitrated: {'cases': 120, 'cases_with_identical_label_across_seeds': 120}
- collaborative: {'cases': 120, 'cases_with_identical_label_across_seeds': 120}
- single: {'cases': 120, 'cases_with_identical_label_across_seeds': 120}
- telemetry: {'cases': 120, 'cases_with_identical_label_across_seeds': 120}

**Matched-case comparison vs telemetry** (per case, seeds averaged; 95% bootstrap CI)
- arb_no_agents: six_class_accuracy: +0.000 (CI +0.000..+0.000; better 0, worse 0); false_accusation_rate: +0.000 (CI +0.000..+0.000; better 0, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); failed-run fraction 0.000
- arb_no_recheck: six_class_accuracy: +0.000 (CI +0.000..+0.000; better 0, worse 0); false_accusation_rate: -0.017 (CI -0.050..+0.000; better 1, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); failed-run fraction 0.000
- arb_single: six_class_accuracy: +0.000 (CI +0.000..+0.000; better 0, worse 0); false_accusation_rate: -0.017 (CI -0.050..+0.000; better 1, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); failed-run fraction 0.000
- arbitrated: six_class_accuracy: +0.000 (CI +0.000..+0.000; better 0, worse 0); false_accusation_rate: -0.017 (CI -0.050..+0.000; better 1, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); failed-run fraction 0.000
- collaborative: six_class_accuracy: -0.033 (CI -0.067..-0.008; better 0, worse 4); false_accusation_rate: +0.033 (CI +0.000..+0.083; better 0, worse 2); malicious_recall: -0.025 (CI -0.075..+0.000; better 0, worse 1); failed-run fraction 0.000
- single: six_class_accuracy: -0.033 (CI -0.067..-0.008; better 0, worse 4); false_accusation_rate: +0.033 (CI +0.000..+0.083; better 0, worse 2); malicious_recall: -0.025 (CI -0.075..+0.000; better 0, worse 1); failed-run fraction 0.000

**Arbitration rule outcomes (post-hoc, labels for scoring only)**
- arb_no_agents:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation': 1}
- arb_no_recheck:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation_shared_with_other_rule': 3}
- arb_no_recheck:R5_verified_link_degradation_alternative: {'prevented_false_or_unsupported_accusation_shared_with_other_rule': 3}
- arb_single:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation': 3}
- arb_single:R5_verified_link_degradation_alternative: {'prevented_false_or_unsupported_accusation': 3}
- arbitrated:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation_shared_with_other_rule': 3}
- arbitrated:R5_verified_link_degradation_alternative: {'prevented_false_or_unsupported_accusation_shared_with_other_rule': 3}

**Recheck effectiveness**
- arb_no_agents: {'cases': 120, 'recheck_fraction': 0.041666666666666664, 'label_changed_by_recheck': 1, 'corrected': 0, 'made_worse': 1}
- arb_no_recheck: {'cases': 360, 'recheck_fraction': 0.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- arb_single: {'cases': 360, 'recheck_fraction': 0.03333333333333333, 'label_changed_by_recheck': 3, 'corrected': 0, 'made_worse': 3}
- arbitrated: {'cases': 360, 'recheck_fraction': 0.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- collaborative: {'cases': 360, 'recheck_fraction': 1.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- single: {'cases': 360, 'recheck_fraction': 0.8638888888888889, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- telemetry: {'cases': 120, 'recheck_fraction': 0.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
# Fresh untouched-test results (pre-registered, no tuning allowed)

Plan da2077a7248af3fe. H1: arb_no_agents and arbitrated make fewer false accusations than telemetry on matched cases H2: malicious recall of arbitrated/arb_no_agents is within 5 percentage points of telemetry H3: arbitrated and arb_single are not worse than arb_no_agents in macro-F1 rule: No thresholds, prompts or aggregation rules may be changed after these results are inspected.

## A. Matched sample (all systems on the same fresh cases; counts are runs = cases x seeds)
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| arb_no_agents | 0.7686 | 8/95 | 48/64 | 0.695 | 9.5% |
| arb_no_recheck | 0.7477 | 7/95 | 46/64 | 0.670 | 0.0% |
| arb_single | 0.7587 | 8/95 | 47/64 | 0.685 | 4.0% |
| arbitrated | 0.7477 | 7/95 | 46/64 | 0.670 | 0.0% |
| collaborative | 0.7956 | 8/95 | 53/64 | 0.725 | 100.0% |
| single | 0.8009 | 8/95 | 53/64 | 0.725 | 92.5% |
| telemetry | 0.7841 | 9/95 | 51/64 | 0.720 | 0.0% |

### Matched-case comparison vs telemetry (seeds averaged, 95% bootstrap CI)
- arb_no_agents: six_class_accuracy: -0.020 (CI -0.050..+0.010; better 3, worse 7); false_accusation_rate: -0.011 (CI -0.032..+0.000; better 1, worse 0); malicious_recall: -0.047 (CI -0.109..+0.016; better 1, worse 4); failed-run fraction 0.000
- arb_no_recheck: six_class_accuracy: -0.040 (CI -0.070..-0.015; better 0, worse 8); false_accusation_rate: -0.021 (CI -0.053..+0.000; better 2, worse 0); malicious_recall: -0.078 (CI -0.141..-0.016; better 0, worse 5); failed-run fraction 0.000
- arb_single: six_class_accuracy: -0.030 (CI -0.060..-0.005; better 1, worse 7); false_accusation_rate: -0.011 (CI -0.032..+0.000; better 1, worse 0); malicious_recall: -0.062 (CI -0.125..-0.016; better 0, worse 4); failed-run fraction 0.000
- arbitrated: six_class_accuracy: -0.040 (CI -0.070..-0.015; better 0, worse 8); false_accusation_rate: -0.021 (CI -0.053..+0.000; better 2, worse 0); malicious_recall: -0.078 (CI -0.141..-0.016; better 0, worse 5); failed-run fraction 0.000
- collaborative: six_class_accuracy: +0.010 (CI -0.015..+0.035; better 4, worse 2); false_accusation_rate: -0.011 (CI -0.032..+0.000; better 1, worse 0); malicious_recall: +0.031 (CI -0.016..+0.094; better 3, worse 1); failed-run fraction 0.000
- single: six_class_accuracy: +0.015 (CI -0.005..+0.040; better 4, worse 1); false_accusation_rate: -0.011 (CI -0.032..+0.000; better 1, worse 0); malicious_recall: +0.031 (CI -0.016..+0.094; better 3, worse 1); failed-run fraction 0.000

Failed runs: none

### Per test split

**medium_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| arb_no_agents | 0.9126 | 0/25 | 13/14 | 0.820 | 4.0% |
| arb_no_recheck | 0.8873 | 0/25 | 12/14 | 0.800 | 0.0% |
| arb_single | 0.9126 | 0/25 | 13/14 | 0.820 | 2.0% |
| arbitrated | 0.8873 | 0/25 | 12/14 | 0.800 | 0.0% |
| collaborative | 0.9126 | 0/25 | 13/14 | 0.820 | 100.0% |
| single | 0.9126 | 0/25 | 13/14 | 0.820 | 90.0% |
| telemetry | 0.9126 | 0/25 | 13/14 | 0.820 | 0.0% |

**hard_stress_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| arb_no_agents | 0.6862 | 1/22 | 12/15 | 0.540 | 16.0% |
| arb_no_recheck | 0.6616 | 1/22 | 12/15 | 0.520 | 0.0% |
| arb_single | 0.6616 | 1/22 | 12/15 | 0.520 | 6.0% |
| arbitrated | 0.6616 | 1/22 | 12/15 | 0.520 | 0.0% |
| collaborative | 0.7411 | 1/22 | 13/15 | 0.600 | 100.0% |
| single | 0.7411 | 1/22 | 13/15 | 0.600 | 92.0% |
| telemetry | 0.7464 | 1/22 | 14/15 | 0.600 | 0.0% |

**case_heldout_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| arb_no_agents | 0.5176 | 6/23 | 9/19 | 0.580 | 8.0% |
| arb_no_recheck | 0.5171 | 5/23 | 9/19 | 0.540 | 0.0% |
| arb_single | 0.5176 | 6/23 | 9/19 | 0.560 | 4.0% |
| arbitrated | 0.5171 | 5/23 | 9/19 | 0.540 | 0.0% |
| collaborative | 0.5422 | 6/23 | 12/19 | 0.620 | 100.0% |
| single | 0.5755 | 6/23 | 12/19 | 0.620 | 96.0% |
| telemetry | 0.5664 | 6/23 | 10/19 | 0.600 | 0.0% |

**easy_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| arb_no_agents | 0.8984 | 1/25 | 14/16 | 0.840 | 10.0% |
| arb_no_recheck | 0.8582 | 1/25 | 13/16 | 0.820 | 0.0% |
| arb_single | 0.8754 | 1/25 | 13/16 | 0.840 | 4.0% |
| arbitrated | 0.8582 | 1/25 | 13/16 | 0.820 | 0.0% |
| collaborative | 0.9208 | 1/25 | 15/16 | 0.860 | 100.0% |
| single | 0.9208 | 1/25 | 15/16 | 0.860 | 92.0% |
| telemetry | 0.8833 | 2/25 | 14/16 | 0.860 | 0.0% |

### Recheck effectiveness
- arb_no_agents: {'cases': 200, 'recheck_fraction': 0.095, 'label_changed_by_recheck': 5, 'corrected': 3, 'made_worse': 2}
- arb_no_recheck: {'cases': 200, 'recheck_fraction': 0.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- arb_single: {'cases': 200, 'recheck_fraction': 0.04, 'label_changed_by_recheck': 2, 'corrected': 1, 'made_worse': 1}
- arbitrated: {'cases': 200, 'recheck_fraction': 0.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- collaborative: {'cases': 200, 'recheck_fraction': 1.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- single: {'cases': 200, 'recheck_fraction': 0.925, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- telemetry: {'cases': 200, 'recheck_fraction': 0.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}

### Arbitration rule outcomes
- arb_no_agents:R3_blackhole_label_without_near_total_loss: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_no_agents:R4_weak_accusation_without_hard_corroboration: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_no_agents:R6_normal_label_without_normal_forwarding: {'abstained_on_correct_label': 2}
- arb_no_recheck:R3_blackhole_label_without_near_total_loss: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_no_recheck:R4_weak_accusation_without_hard_corroboration: {'lost_true_detection': 2, 'lost_true_detection_shared_with_other_rule': 1, 'prevented_false_or_unsupported_accusation': 2}
- arb_no_recheck:R5_verified_link_degradation_alternative: {'lost_true_detection': 1}
- arb_no_recheck:R6_normal_label_without_normal_forwarding: {'abstained_on_correct_label': 3}
- arb_single:R3_blackhole_label_without_near_total_loss: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_single:R4_weak_accusation_without_hard_corroboration: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_single:R6_normal_label_without_normal_forwarding: {'abstained_on_correct_label': 3}
- arbitrated:R3_blackhole_label_without_near_total_loss: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arbitrated:R4_weak_accusation_without_hard_corroboration: {'lost_true_detection': 2, 'lost_true_detection_shared_with_other_rule': 1, 'prevented_false_or_unsupported_accusation': 2}
- arbitrated:R5_verified_link_degradation_alternative: {'lost_true_detection': 1}
- arbitrated:R6_normal_label_without_normal_forwarding: {'abstained_on_correct_label': 3}

### Specialist verdict diversity
- forwarding: most common partial_forwarding_loss = 0.645; collapsed=False
- network: most common none_supported = 0.4175; collapsed=False

## B. Deterministic expansion (800 fresh cases, no LLM)
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| telemetry | 0.806 | 32/388 | 201/262 | 0.726 | 0.0% |
| arb_no_agents | 0.7914 | 28/388 | 195/262 | 0.718 | 8.2% |

### Matched-case comparison vs telemetry
- arb_no_agents: six_class_accuracy: -0.015 (CI -0.028..-0.004; better 7, worse 19); false_accusation_rate: -0.010 (CI -0.021..-0.003; better 4, worse 0); malicious_recall: -0.023 (CI -0.050..+0.000; better 2, worse 8)

**medium_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| telemetry | 0.9534 | 3/103 | 66/67 | 0.865 | 0.0% |
| arb_no_agents | 0.9527 | 1/103 | 65/67 | 0.855 | 5.0% |

**hard_stress_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| telemetry | 0.689 | 7/91 | 37/60 | 0.570 | 0.0% |
| arb_no_agents | 0.6498 | 7/91 | 34/60 | 0.555 | 11.0% |

**case_heldout_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| telemetry | 0.5887 | 19/92 | 39/70 | 0.605 | 0.0% |
| arb_no_agents | 0.5321 | 19/92 | 38/70 | 0.605 | 10.0% |

**easy_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| telemetry | 0.9247 | 3/102 | 59/65 | 0.865 | 0.0% |
| arb_no_agents | 0.9238 | 1/102 | 58/65 | 0.855 | 7.0% |

### Rule outcomes
- arb_no_agents:R3_blackhole_label_without_near_total_loss: {'lost_true_detection': 4, 'lost_true_detection_shared_with_other_rule': 1}
- arb_no_agents:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation': 2, 'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_no_agents:R6_normal_label_without_normal_forwarding: {'abstained_on_correct_label': 8}

## C. Evidence availability (whole evidence family removed)
- no_external: arb_no_agents: 200 runs, 0 failed, 100% abstained; arbitrated: 200 runs, 0 failed, 100% abstained; telemetry: 200 runs, 0 failed, 100% abstained
- no_conditions: arb_no_agents: 200 runs, 0 failed, 100% abstained; arbitrated: 200 runs, 0 failed, 100% abstained; telemetry: 200 runs, 0 failed, 100% abstained
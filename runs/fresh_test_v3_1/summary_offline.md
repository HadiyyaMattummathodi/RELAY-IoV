# Fresh untouched-test results (pre-registered, no tuning allowed)

Plan da2077a7248af3fe. H1: arb_no_agents and arbitrated make fewer false accusations than telemetry on matched cases H2: malicious recall of arbitrated/arb_no_agents is within 5 percentage points of telemetry H3: arbitrated and arb_single are not worse than arb_no_agents in macro-F1 rule: No thresholds, prompts or aggregation rules may be changed after these results are inspected.

## A. Matched sample (all systems on the same fresh cases; counts are runs = cases x seeds)
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| arb_no_agents | 0.7686 | 8/95 | 48/64 | 0.695 | 9.5% |
| telemetry | 0.7841 | 9/95 | 51/64 | 0.720 | 0.0% |

### Matched-case comparison vs telemetry (seeds averaged, 95% bootstrap CI)
- arb_no_agents: six_class_accuracy: -0.020 (CI -0.050..+0.010; better 3, worse 7); false_accusation_rate: -0.011 (CI -0.032..+0.000; better 1, worse 0); malicious_recall: -0.047 (CI -0.109..+0.016; better 1, worse 4); failed-run fraction 0.000

Failed runs: none

### Per test split

**medium_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| arb_no_agents | 0.9126 | 0/25 | 13/14 | 0.820 | 4.0% |
| telemetry | 0.9126 | 0/25 | 13/14 | 0.820 | 0.0% |

**hard_stress_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| arb_no_agents | 0.6862 | 1/22 | 12/15 | 0.540 | 16.0% |
| telemetry | 0.7464 | 1/22 | 14/15 | 0.600 | 0.0% |

**case_heldout_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| arb_no_agents | 0.5176 | 6/23 | 9/19 | 0.580 | 8.0% |
| telemetry | 0.5664 | 6/23 | 10/19 | 0.600 | 0.0% |

**easy_test_sft.jsonl**
| system | macro-F1 | false accusations | malicious recall | coverage | rechecked |
|---|---|---|---|---|---|
| arb_no_agents | 0.8984 | 1/25 | 14/16 | 0.840 | 10.0% |
| telemetry | 0.8833 | 2/25 | 14/16 | 0.860 | 0.0% |

### Recheck effectiveness
- arb_no_agents: {'cases': 200, 'recheck_fraction': 0.095, 'label_changed_by_recheck': 5, 'corrected': 3, 'made_worse': 2}
- telemetry: {'cases': 200, 'recheck_fraction': 0.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}

### Arbitration rule outcomes
- arb_no_agents:R3_blackhole_label_without_near_total_loss: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_no_agents:R4_weak_accusation_without_hard_corroboration: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_no_agents:R6_normal_label_without_normal_forwarding: {'abstained_on_correct_label': 2}

### Specialist verdict diversity
- forwarding: most common None = None; collapsed=False
- network: most common None = None; collapsed=False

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
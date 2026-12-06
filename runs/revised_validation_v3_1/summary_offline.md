| system | macro-F1 | false accusations | malicious recall | coverage | rechecked | mean s/case | model calls |
|---|---|---|---|---|---|---|---|
| arb_no_agents | 0.9506 | 2/60 | 38/40 | 0.850 | 4.2% | 0.01 | 0.0 |
| telemetry | 0.9506 | 2/60 | 38/40 | 0.850 | 0.0% | 0.01 | 0.0 |

**Specialist verdict diversity (Issue 1 regression check)**
- forwarding: most common verdict None = None; collapsed=False; rejected-claim rate=0.000
- network: most common verdict None = None; collapsed=False; rejected-claim rate=0.000

**Failed runs**: none

**Seed stability** (label identical across seeds; LLM text may still vary)
- arb_no_agents: {'cases': 120, 'cases_with_identical_label_across_seeds': 120}
- telemetry: {'cases': 120, 'cases_with_identical_label_across_seeds': 120}

**Matched-case comparison vs telemetry** (per case, seeds averaged; 95% bootstrap CI)
- arb_no_agents: six_class_accuracy: +0.000 (CI +0.000..+0.000; better 0, worse 0); false_accusation_rate: +0.000 (CI +0.000..+0.000; better 0, worse 0); malicious_recall: +0.000 (CI +0.000..+0.000; better 0, worse 0); failed-run fraction 0.000

**Arbitration rule outcomes (post-hoc, labels for scoring only)**
- arb_no_agents:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation': 1}

**Recheck effectiveness**
- arb_no_agents: {'cases': 120, 'recheck_fraction': 0.041666666666666664, 'label_changed_by_recheck': 1, 'corrected': 0, 'made_worse': 1}
- telemetry: {'cases': 120, 'recheck_fraction': 0.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
# Report tables (recomputed from saved traces)

These are saved development-revision results from their recorded source snapshot. They are not an untouched test. Deterministic results do not establish live LLM-agent performance, and development gains do not establish generalization.

All saved runs, including failures, remain in the metric denominators. Repeated seeds are repeated observations of the same case; paired intervals resample selected sessions, retaining all cases and seeds within each session (case resampling when one case represents a session). A single seed does not test repeatability.

## 1. System comparison — matched cases

Every system below is scored on the same 6 full-evidence cases. Counts explicitly distinguish runs from distinct cases.

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |
| reviewed | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |
| reviewed_no_agents | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |
| reviewed_no_recheck | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |
| reviewed_single | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |
| telemetry | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |

Coverage is the share of scheduled runs with a substantive benign or malicious diagnosis. `uncertain_needs_more_evidence` is both the abstention output and a scored reference class: correct uncertainty on a reference-uncertain case remains a correct six-class result. Coverage alone is not accuracy.

The fixed threshold baseline, when present, predicts grouped labels only. Its six-class F1 and accuracy are not applicable; it is compared on grouped F1, grouped accuracy, false accusations and attack recall.

A failed run cannot count as a false accusation because it produced no valid decision; any apparent false-accusation reduction must therefore be read alongside failure rate, attack recall and coverage.

### Paired differences versus telemetry

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| arb_no_agents | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |

Intervals use 2,000 bootstrap resamples of selected sessions, preserving their cases and all seeds. With one case per session this is a case bootstrap. They describe sampling uncertainty for this synthetic selected population, not proof of real-world safety or causal reasoning quality. Macro-F1 is nonlinear; there is no per-case F1 win count.

### Paired differences versus arbitration without agents

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| reviewed | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |

### Paired differences versus the matched v3.3 no-agent control

This is the relevant agent ablation for the reviewed workflow. It shares the new decision policy and available inspection tool; historical arbitration without agents uses a different policy.

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| arb_no_agents | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | six_class_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | grouped_accuracy | 6 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | false_accusation_rate | 3 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | malicious_recall | 2 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | six_class_macro_f1 | 6 | +0.0000 | [+0.0000, +0.0000] |

### Per-split matched results

**medium_validation_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |
| reviewed | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |
| reviewed_no_agents | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |
| reviewed_no_recheck | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |
| reviewed_single | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |
| telemetry | 6 | 6 | 1.0000 | 1.0000 | 1.000 | 0/3 | 2/2 | 0.833 | 0.167 | 0 |

## 2. Execution cost (mean per run on the matched cases)

| system | runs | seconds | p95 seconds | model calls | tool calls | input tokens | output tokens | repairs |
|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 6 | 0.01 | 0.01 | 0.0 | 2.0 | 0 | 0 | 0.00 |
| reviewed | 6 | 4.33 | 4.92 | 3.0 | 4.0 | 2941 | 264 | 0.00 |
| reviewed_no_agents | 6 | 0.01 | 0.01 | 0.0 | 2.0 | 0 | 0 | 0.00 |
| reviewed_no_recheck | 6 | 4.03 | 4.38 | 3.0 | 4.0 | 2938 | 260 | 0.00 |
| reviewed_single | 6 | 2.72 | 3.78 | 1.3 | 2.0 | 2338 | 164 | 0.33 |
| telemetry | 6 | 0.01 | 0.01 | 0.0 | 1.0 | 0 | 0 | 0.00 |

The saved traces record local model API cost as $0. This excludes hardware, electricity, development time and ChatGPT credits. Timings belong to the saved execution environment and include its loading/queueing conditions.

## 3. Per-class precision / recall / F1 and confusion matrix: arb_no_agents

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 1 |
| honest_link_degradation | 1.000 | 1.000 | 1.000 | 1 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 1 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 1 |
| malicious_selective_forwarding | 1.000 | 1.000 | 1.000 | 1 |
| uncertain_needs_more_evidence | 1.000 | 1.000 | 1.000 | 1 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| congestion | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| selective | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 1 |
| honest_link_degradation | 1.000 | 1.000 | 1.000 | 1 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 1 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 1 |
| malicious_selective_forwarding | 1.000 | 1.000 | 1.000 | 1 |
| uncertain_needs_more_evidence | 1.000 | 1.000 | 1.000 | 1 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| congestion | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| selective | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_no_agents

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 1 |
| honest_link_degradation | 1.000 | 1.000 | 1.000 | 1 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 1 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 1 |
| malicious_selective_forwarding | 1.000 | 1.000 | 1.000 | 1 |
| uncertain_needs_more_evidence | 1.000 | 1.000 | 1.000 | 1 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| congestion | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| selective | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_no_recheck

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 1 |
| honest_link_degradation | 1.000 | 1.000 | 1.000 | 1 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 1 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 1 |
| malicious_selective_forwarding | 1.000 | 1.000 | 1.000 | 1 |
| uncertain_needs_more_evidence | 1.000 | 1.000 | 1.000 | 1 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| congestion | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| selective | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_single

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 1 |
| honest_link_degradation | 1.000 | 1.000 | 1.000 | 1 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 1 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 1 |
| malicious_selective_forwarding | 1.000 | 1.000 | 1.000 | 1 |
| uncertain_needs_more_evidence | 1.000 | 1.000 | 1.000 | 1 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| congestion | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| selective | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 1 |
| honest_link_degradation | 1.000 | 1.000 | 1.000 | 1 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 1 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 1 |
| malicious_selective_forwarding | 1.000 | 1.000 | 1.000 | 1 |
| uncertain_needs_more_evidence | 1.000 | 1.000 | 1.000 | 1 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| congestion | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| selective | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

## 4. Agent roles in the v3.3 development workflow

| role | permitted evidence | structured output |
|---|---|---|
| Forwarding specialist | forwarding and external counters; physical quality evidence | descriptive forwarding stance with claim-specific supporting citations |
| Network specialist | queue, RSSI and mobility evidence | possible network explanation with claim-specific supporting citations |
| Evidence auditor | specialist reviews, all evidence and measured checks | verified issue; a supported conflict may add an inspection trigger |
| Coordinator | classifier proposal, verified findings and concrete triggers | accept or one raw inspection; after inspection it closes the review, not a new label vote |
| Single-reviewer ablation | combined role evidence and the same inspection tool | one reviewer chooses descriptive claims and inspection action |
| No-agent control | the same learned proposals, deterministic triggers and raw tool | inspect whenever a configured trigger exists, without an LLM |
| Review policy (code) | selected summary/detail proposal and availability checks | retain learned proposal; empirical bands are review flags, with abstention only for a missing whole evidence family |

## 5. Agent behaviour in `reviewed` (matched full-evidence runs)

- Both specialist claim records exist in 6/6 runs; both accepted in 6 of those runs. Allowed options were constrained by code; acceptance measures compliance, not independent reasoning accuracy.
- Network verdicts: {'indeterminate': 1, 'none_supported': 3, 'congestion': 1, 'link_degradation': 1}.
- Forwarding verdicts: {'partial_forwarding_loss': 4, 'near_total_forwarding_loss': 1, 'no_forwarding_anomaly': 1}.
- Coordinator calls: 0 of 6 runs; decisions {}.

### Seed stability

| system | distinct cases | cases with multiple successful seeds | identical among those cases | assessment |
|---|---|---|---|---|
| arb_no_agents | 6 | 0 | not tested | not_tested_single_seed |
| reviewed | 6 | 0 | not tested | not_tested_single_seed |
| reviewed_no_agents | 6 | 0 | not tested | not_tested_single_seed |
| reviewed_no_recheck | 6 | 0 | not tested | not_tested_single_seed |
| reviewed_single | 6 | 0 | not tested | not_tested_single_seed |
| telemetry | 6 | 0 | not tested | not_tested_single_seed |

### Recheck effectiveness (recorded before/after proposals)

| system | rechecked runs | distinct rechecked cases | instrumentation | corrected | worsened | unknown outcomes |
|---|---|---|---|---|---|---|
| arb_no_agents | 0/6 | 0 | not_used | 0 | 0 | 0 |
| reviewed | 0/6 | 0 | not_used | 0 | 0 | 0 |
| reviewed_no_agents | 0/6 | 0 | not_used | 0 | 0 | 0 |
| reviewed_no_recheck | 0/6 | 0 | not_used | 0 | 0 | 0 |
| reviewed_single | 0/6 | 0 | not_used | 0 | 0 | 0 |
| telemetry | 0/6 | 0 | not_used | 0 | 0 | 0 |

Older v2 traces may record a recheck without a before/after outcome event. Those effects are unknown; zero recorded changes is not evidence of zero effect. Subsequent arbitration may also change the final label after a recorded recheck.

### Arbitration rules (post-hoc run counts)

Shared rules describe the same override and must not be added as independent prevented accusations. These are associations within the saved decision path, not counterfactual causal effects.

No rule outcomes recorded.

## 5b. Agent commentary screening (keyword heuristic)

1/2 malicious-diagnosis runs contain at least one configured phrase suggesting an alternative to malice. This is an automated screening flag, not an adjudicated contradiction rate or a reasoning score. Negation, quotations and context can produce false positives; read the case text before judging it.

Free text remains unverified commentary, separate from measured facts and structured claim checks. The learned classifier owns the class; reviewers can affect which evidence view is inspected in the development workflow.

## 6. Reproducibility and limits

- Saved trace timestamps: 2026-12-04T15:07:07.610778+00:00 to 2026-12-04T15:08:14.914575+00:00.
- Recorded backend(s): telemetry; contexts: d7ace0b56ee22c6fb924721c703d91695f45946182352388cae1f3a9eb271c47.
- Source traces are checksum-verified by the report command. Original run folders and old summaries remain unchanged.
- Development validation was used during policy design; its metrics are optimistic estimates for that policy. Previously inspected test cases are now exposed and cannot be reused to certify a tuned successor as an untouched test.
- Results measure agreement with synthetic dataset labels, not real-world deployment effectiveness or proof of malicious intent.
- Cases were selected by session; the bootstrap assumes selected sessions are independent. Dependence induced by the synthetic generator is not measured.
- Saved source code hash: `a5e0b56c90ac0f96554b62129f7c208206a118418b8b16b2c564c677ec1ac11d`; selected seeds: [17]; fresh plan ID: not applicable.
- Saved reviewer-model setting: `qwen3:4b-instruct-2507-q4_K_M`, temperature 0.1, context 8192, model/tool call caps 9/8 (from the saved run plan, not the current config). A configured model is not evidence of a model call; see the execution-cost table.

### Source completeness verification

{
  "status": "exact_expected_jobs_verified",
  "expected_jobs": 36,
  "actual_jobs": 36
}

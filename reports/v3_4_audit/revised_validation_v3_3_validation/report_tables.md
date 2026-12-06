# Report tables (recomputed from saved traces)

Saved development results from their recorded source. Development cases were used during design; these scores are not an untouched test. No classifier, rule, prompt or prediction was changed to generate this report.

All saved runs, including failures, remain in the metric denominators. Repeated seeds are repeated observations of the same case; paired intervals resample selected sessions, retaining all cases and seeds within each session (case resampling when one case represents a session). A single seed does not test repeatability.

## 1. System comparison — matched cases

Every system below is scored on the same 120 full-evidence cases. Counts explicitly distinguish runs from distinct cases.

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 120 | 120 | 0.9506 | 0.9481 | 0.950 | 2/60 | 38/40 | 0.850 | 0.150 | 0 |
| reviewed | 120 | 360 | 0.9506 | 0.9481 | 0.950 | 6/180 | 114/120 | 0.850 | 0.150 | 0 |
| reviewed_no_agents | 120 | 120 | 0.9424 | 0.9348 | 0.942 | 2/60 | 38/40 | 0.858 | 0.142 | 0 |
| reviewed_no_recheck | 120 | 360 | 0.9506 | 0.9481 | 0.950 | 6/180 | 114/120 | 0.850 | 0.150 | 0 |
| reviewed_single | 120 | 360 | 0.9404 | 0.9341 | 0.936 | 6/180 | 114/120 | 0.850 | 0.142 | 3 |
| telemetry | 120 | 120 | 0.9506 | 0.9481 | 0.950 | 2/60 | 38/40 | 0.850 | 0.150 | 0 |
| telemetry_detail | 120 | 120 | 0.9183 | 0.9146 | 0.917 | 4/60 | 37/40 | 0.858 | 0.142 | 0 |
| threshold | 120 | 120 | N/A (grouped only) | 0.4898 | N/A | 3/60 | 25/40 | 1.000 | 0.000 | 0 |

Coverage is the share of scheduled runs with a substantive benign or malicious diagnosis. `uncertain_needs_more_evidence` is both the abstention output and a scored reference class: correct uncertainty on a reference-uncertain case remains a correct six-class result. Coverage alone is not accuracy.

The fixed threshold baseline, when present, predicts grouped labels only. Its six-class F1 and accuracy are not applicable; it is compared on grouped F1, grouped accuracy, false accusations and attack recall.

A failed run cannot count as a false accusation because it produced no valid decision; any apparent false-accusation reduction must therefore be read alongside failure rate, attack recall and coverage.

### Paired differences versus telemetry

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| arb_no_agents | six_class_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | grouped_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | six_class_macro_f1 | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | grouped_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_macro_f1 | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | six_class_accuracy | 120 | -0.0083 | [-0.0250, +0.0000] |
| reviewed_no_agents | grouped_accuracy | 120 | -0.0083 | [-0.0250, +0.0000] |
| reviewed_no_agents | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | six_class_macro_f1 | 120 | -0.0082 | [-0.0280, +0.0000] |
| reviewed_no_recheck | six_class_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | grouped_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_macro_f1 | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_accuracy | 120 | -0.0139 | [-0.0389, +0.0000] |
| reviewed_single | grouped_accuracy | 120 | -0.0139 | [-0.0389, +0.0000] |
| reviewed_single | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_macro_f1 | 120 | -0.0102 | [-0.0289, +0.0000] |
| telemetry_detail | six_class_accuracy | 120 | -0.0333 | [-0.0667, -0.0083] |
| telemetry_detail | grouped_accuracy | 120 | -0.0333 | [-0.0667, -0.0083] |
| telemetry_detail | false_accusation_rate | 60 | +0.0333 | [+0.0000, +0.0833] |
| telemetry_detail | malicious_recall | 40 | -0.0250 | [-0.0750, +0.0000] |
| telemetry_detail | six_class_macro_f1 | 120 | -0.0323 | [-0.0675, -0.0070] |
| threshold | grouped_accuracy | 120 | -0.2667 | [-0.3500, -0.1833] |
| threshold | false_accusation_rate | 60 | +0.0167 | [-0.0500, +0.0833] |
| threshold | malicious_recall | 40 | -0.3250 | [-0.4750, -0.1750] |

Intervals use 2,000 bootstrap resamples of selected sessions, preserving their cases and all seeds. With one case per session this is a case bootstrap. They describe sampling uncertainty for this synthetic selected population, not proof of real-world safety or causal reasoning quality. Macro-F1 is nonlinear; there is no per-case F1 win count.

### Paired differences versus arbitration without agents

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| reviewed | six_class_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | grouped_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_macro_f1 | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | six_class_accuracy | 120 | -0.0083 | [-0.0250, +0.0000] |
| reviewed_no_agents | grouped_accuracy | 120 | -0.0083 | [-0.0250, +0.0000] |
| reviewed_no_agents | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | six_class_macro_f1 | 120 | -0.0082 | [-0.0280, +0.0000] |
| reviewed_no_recheck | six_class_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | grouped_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_macro_f1 | 120 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_accuracy | 120 | -0.0139 | [-0.0389, +0.0000] |
| reviewed_single | grouped_accuracy | 120 | -0.0139 | [-0.0389, +0.0000] |
| reviewed_single | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_macro_f1 | 120 | -0.0102 | [-0.0289, +0.0000] |
| telemetry | six_class_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | grouped_accuracy | 120 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | six_class_macro_f1 | 120 | +0.0000 | [+0.0000, +0.0000] |
| telemetry_detail | six_class_accuracy | 120 | -0.0333 | [-0.0667, -0.0083] |
| telemetry_detail | grouped_accuracy | 120 | -0.0333 | [-0.0667, -0.0083] |
| telemetry_detail | false_accusation_rate | 60 | +0.0333 | [+0.0000, +0.0833] |
| telemetry_detail | malicious_recall | 40 | -0.0250 | [-0.0750, +0.0000] |
| telemetry_detail | six_class_macro_f1 | 120 | -0.0323 | [-0.0675, -0.0070] |
| threshold | grouped_accuracy | 120 | -0.2667 | [-0.3500, -0.1833] |
| threshold | false_accusation_rate | 60 | +0.0167 | [-0.0500, +0.0833] |
| threshold | malicious_recall | 40 | -0.3250 | [-0.4750, -0.1750] |

### Paired differences versus the matched deterministic evidence review

This is the relevant agent ablation for the reviewed workflow. It shares the new decision policy and available inspection tool; historical arbitration without agents uses a different policy.

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| arb_no_agents | six_class_accuracy | 120 | +0.0083 | [+0.0000, +0.0250] |
| arb_no_agents | grouped_accuracy | 120 | +0.0083 | [+0.0000, +0.0250] |
| arb_no_agents | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| arb_no_agents | six_class_macro_f1 | 120 | +0.0082 | [+0.0000, +0.0280] |
| reviewed | six_class_accuracy | 120 | +0.0083 | [+0.0000, +0.0250] |
| reviewed | grouped_accuracy | 120 | +0.0083 | [+0.0000, +0.0250] |
| reviewed | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_macro_f1 | 120 | +0.0082 | [+0.0000, +0.0280] |
| reviewed_no_recheck | six_class_accuracy | 120 | +0.0083 | [+0.0000, +0.0250] |
| reviewed_no_recheck | grouped_accuracy | 120 | +0.0083 | [+0.0000, +0.0250] |
| reviewed_no_recheck | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_macro_f1 | 120 | +0.0082 | [+0.0000, +0.0280] |
| reviewed_single | six_class_accuracy | 120 | -0.0056 | [-0.0167, +0.0000] |
| reviewed_single | grouped_accuracy | 120 | -0.0056 | [-0.0167, +0.0000] |
| reviewed_single | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_macro_f1 | 120 | -0.0019 | [-0.0097, +0.0030] |
| telemetry | six_class_accuracy | 120 | +0.0083 | [+0.0000, +0.0250] |
| telemetry | grouped_accuracy | 120 | +0.0083 | [+0.0000, +0.0250] |
| telemetry | false_accusation_rate | 60 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | malicious_recall | 40 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | six_class_macro_f1 | 120 | +0.0082 | [+0.0000, +0.0280] |
| telemetry_detail | six_class_accuracy | 120 | -0.0250 | [-0.0583, +0.0000] |
| telemetry_detail | grouped_accuracy | 120 | -0.0250 | [-0.0583, +0.0000] |
| telemetry_detail | false_accusation_rate | 60 | +0.0333 | [+0.0000, +0.0833] |
| telemetry_detail | malicious_recall | 40 | -0.0250 | [-0.0750, +0.0000] |
| telemetry_detail | six_class_macro_f1 | 120 | -0.0241 | [-0.0556, +0.0000] |
| threshold | grouped_accuracy | 120 | -0.2583 | [-0.3417, -0.1750] |
| threshold | false_accusation_rate | 60 | +0.0167 | [-0.0500, +0.0833] |
| threshold | malicious_recall | 40 | -0.3250 | [-0.4750, -0.1750] |

### Per-split matched results

**medium_validation_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 120 | 120 | 0.9506 | 0.9481 | 0.950 | 2/60 | 38/40 | 0.850 | 0.150 | 0 |
| reviewed | 120 | 360 | 0.9506 | 0.9481 | 0.950 | 6/180 | 114/120 | 0.850 | 0.150 | 0 |
| reviewed_no_agents | 120 | 120 | 0.9424 | 0.9348 | 0.942 | 2/60 | 38/40 | 0.858 | 0.142 | 0 |
| reviewed_no_recheck | 120 | 360 | 0.9506 | 0.9481 | 0.950 | 6/180 | 114/120 | 0.850 | 0.150 | 0 |
| reviewed_single | 120 | 360 | 0.9404 | 0.9341 | 0.936 | 6/180 | 114/120 | 0.850 | 0.142 | 3 |
| telemetry | 120 | 120 | 0.9506 | 0.9481 | 0.950 | 2/60 | 38/40 | 0.850 | 0.150 | 0 |
| telemetry_detail | 120 | 120 | 0.9183 | 0.9146 | 0.917 | 4/60 | 37/40 | 0.858 | 0.142 | 0 |
| threshold | 120 | 120 | N/A (grouped only) | 0.4898 | N/A | 3/60 | 25/40 | 1.000 | 0.000 | 0 |

## 2. Execution cost (mean per run on the matched cases)

| system | runs | seconds | p95 seconds | model calls | tool calls | input tokens | output tokens | repairs |
|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 120 | 0.01 | 0.01 | 0.0 | 2.1 | 0 | 0 | 0.00 |
| reviewed | 360 | 4.44 | 5.68 | 3.0 | 4.0 | 3082 | 300 | 0.00 |
| reviewed_no_agents | 120 | 0.01 | 0.01 | 0.0 | 2.1 | 0 | 0 | 0.00 |
| reviewed_no_recheck | 360 | 4.26 | 5.52 | 3.0 | 4.0 | 3071 | 300 | 0.00 |
| reviewed_single | 360 | 2.43 | 3.80 | 1.3 | 2.1 | 2524 | 159 | 0.29 |
| telemetry | 120 | 0.01 | 0.01 | 0.0 | 1.0 | 0 | 0 | 0.00 |
| telemetry_detail | 120 | 0.01 | 0.01 | 0.0 | 1.0 | 0 | 0 | 0.00 |
| threshold | 120 | 0.00 | 0.00 | 0.0 | 1.0 | 0 | 0 | 0.00 |

The saved traces record local model API cost as $0. This excludes hardware, electricity, development time and ChatGPT credits. Timings belong to the saved execution environment and include its loading/queueing conditions.

### Response validation and repairs

| system | repair attempts | runs needing repair | repaired successes | terminal failures | rejected audit claims |
|---|---|---|---|---|---|
| arb_no_agents | 0 | 0/120 | 0 | 0 | 0/0 |
| reviewed | 0 | 0/360 | 0 | 0 | 358/360 |
| reviewed_no_agents | 0 | 0/120 | 0 | 0 | 0/0 |
| reviewed_no_recheck | 0 | 0/360 | 0 | 0 | 359/360 |
| reviewed_single | 105 | 105/360 | 102 | 3 | 0/0 |
| telemetry | 0 | 0/120 | 0 | 0 | 0/0 |
| telemetry_detail | 0 | 0/120 | 0 | 0 | 0/0 |
| threshold | 0 | 0/120 | 0 | 0 | 0/0 |

A repaired success still consumes extra calls and time. Terminal failures remain in every scheduled-run denominator. A rejected auditor claim is separate from a rejected forwarding/network claim.

## 3. Per-class precision / recall / F1 and confusion matrix: arb_no_agents

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 20 |
| honest_link_degradation | 0.857 | 0.900 | 0.878 | 20 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 20 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 20 |
| malicious_selective_forwarding | 0.857 | 0.900 | 0.878 | 20 |
| uncertain_needs_more_evidence | 1.000 | 0.900 | 0.947 | 20 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 18 | 0 | 0 | 2 | 0 | 0 |
| congestion | 0 | 0 | 20 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 20 | 0 | 0 | 0 |
| selective | 0 | 2 | 0 | 0 | 18 | 0 | 0 |
| uncertain | 0 | 1 | 0 | 0 | 1 | 18 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 60 |
| honest_link_degradation | 0.857 | 0.900 | 0.878 | 60 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 60 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 60 |
| malicious_selective_forwarding | 0.857 | 0.900 | 0.878 | 60 |
| uncertain_needs_more_evidence | 1.000 | 0.900 | 0.947 | 60 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 60 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 54 | 0 | 0 | 6 | 0 | 0 |
| congestion | 0 | 0 | 60 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 60 | 0 | 0 | 0 |
| selective | 0 | 6 | 0 | 0 | 54 | 0 | 0 |
| uncertain | 0 | 3 | 0 | 0 | 3 | 54 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_no_agents

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 20 |
| honest_link_degradation | 0.857 | 0.900 | 0.878 | 20 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 20 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 20 |
| malicious_selective_forwarding | 0.818 | 0.900 | 0.857 | 20 |
| uncertain_needs_more_evidence | 1.000 | 0.850 | 0.919 | 20 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 18 | 0 | 0 | 2 | 0 | 0 |
| congestion | 0 | 0 | 20 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 20 | 0 | 0 | 0 |
| selective | 0 | 2 | 0 | 0 | 18 | 0 | 0 |
| uncertain | 0 | 1 | 0 | 0 | 2 | 17 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_no_recheck

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 60 |
| honest_link_degradation | 0.857 | 0.900 | 0.878 | 60 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 60 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 60 |
| malicious_selective_forwarding | 0.857 | 0.900 | 0.878 | 60 |
| uncertain_needs_more_evidence | 1.000 | 0.900 | 0.947 | 60 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 60 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 54 | 0 | 0 | 6 | 0 | 0 |
| congestion | 0 | 0 | 60 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 60 | 0 | 0 | 0 |
| selective | 0 | 6 | 0 | 0 | 54 | 0 | 0 |
| uncertain | 0 | 3 | 0 | 0 | 3 | 54 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_single

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 60 |
| honest_link_degradation | 0.852 | 0.867 | 0.860 | 60 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 60 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 60 |
| malicious_selective_forwarding | 0.831 | 0.900 | 0.864 | 60 |
| uncertain_needs_more_evidence | 1.000 | 0.850 | 0.919 | 60 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 60 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 52 | 0 | 0 | 6 | 0 | 2 |
| congestion | 0 | 0 | 60 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 60 | 0 | 0 | 0 |
| selective | 0 | 6 | 0 | 0 | 54 | 0 | 0 |
| uncertain | 0 | 3 | 0 | 0 | 5 | 51 | 1 |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 20 |
| honest_link_degradation | 0.857 | 0.900 | 0.878 | 20 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 20 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 20 |
| malicious_selective_forwarding | 0.857 | 0.900 | 0.878 | 20 |
| uncertain_needs_more_evidence | 1.000 | 0.900 | 0.947 | 20 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 18 | 0 | 0 | 2 | 0 | 0 |
| congestion | 0 | 0 | 20 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 20 | 0 | 0 | 0 |
| selective | 0 | 2 | 0 | 0 | 18 | 0 | 0 |
| uncertain | 0 | 1 | 0 | 0 | 1 | 18 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry_detail

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 20 |
| honest_link_degradation | 0.800 | 0.800 | 0.800 | 20 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 20 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 20 |
| malicious_selective_forwarding | 0.739 | 0.850 | 0.791 | 20 |
| uncertain_needs_more_evidence | 1.000 | 0.850 | 0.919 | 20 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 16 | 0 | 0 | 4 | 0 | 0 |
| congestion | 0 | 0 | 20 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 20 | 0 | 0 | 0 |
| selective | 0 | 3 | 0 | 0 | 17 | 0 | 0 |
| uncertain | 0 | 1 | 0 | 0 | 2 | 17 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: threshold

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| benign | 0.640 | 0.950 | 0.765 | 60 |
| malicious | 0.806 | 0.625 | 0.704 | 40 |
| insufficient_evidence | 0.000 | 0.000 | 0.000 | 20 |

| true / predicted | benign | malicious | insufficient_evidence | execution_failed |
|---|---|---|---|---|
| benign | 57 | 3 | 0 | 0 |
| malicious | 15 | 25 | 0 | 0 |
| insufficient_evidence | 17 | 3 | 0 | 0 |

## 4. Agent roles in the reviewed workflow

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

- Both specialist claim records exist in 360/360 runs; both accepted in 360 of those runs. Allowed options were constrained by code; acceptance measures compliance, not independent reasoning accuracy.
- Network verdicts: {'none_supported': 191, 'congestion': 63, 'indeterminate': 31, 'link_degradation': 75}.
- Forwarding verdicts: {'no_forwarding_anomaly': 63, 'partial_forwarding_loss': 234, 'near_total_forwarding_loss': 63}.
- Coordinator calls: 17 of 360 runs; decisions {('accept', 'none'): 17}.

### Specialist verdict diversity

| system | role | claim records | distinct cases | most frequent verdict | share | rejected claims |
|---|---|---|---|---|---|---|
| reviewed | forwarding | 360 | 120 | partial_forwarding_loss | 0.650 | 0 |
| reviewed_no_recheck | forwarding | 360 | 120 | partial_forwarding_loss | 0.650 | 0 |
| reviewed_single | forwarding | 357 | 120 | partial_forwarding_loss | 0.647 | 0 |
| reviewed | network | 360 | 120 | none_supported | 0.531 | 0 |
| reviewed_no_recheck | network | 360 | 120 | none_supported | 0.528 | 0 |
| reviewed_single | network | 357 | 120 | none_supported | 0.541 | 0 |

Verdict diversity and claim acceptance describe constrained outputs, not an independent reasoning score. Three seeds do not create three independent cases.

### Seed stability

| system | distinct cases | cases with multiple successful seeds | identical among those cases | assessment |
|---|---|---|---|---|
| arb_no_agents | 120 | 0 | not tested | not_tested_single_seed |
| reviewed | 120 | 120 | 120 | observed_stable |
| reviewed_no_agents | 120 | 0 | not tested | not_tested_single_seed |
| reviewed_no_recheck | 120 | 120 | 120 | observed_stable |
| reviewed_single | 120 | 118 | 118 | incomplete_or_failed |
| telemetry | 120 | 0 | not tested | not_tested_single_seed |
| telemetry_detail | 120 | 0 | not tested | not_tested_single_seed |
| threshold | 120 | 0 | not tested | not_tested_single_seed |

### Recheck effectiveness (recorded before/after proposals)

| system | rechecked runs | distinct rechecked cases | instrumentation | corrected | worsened | unknown outcomes |
|---|---|---|---|---|---|---|
| arb_no_agents | 5/120 | 5 | complete | 0 | 1 | 0 |
| reviewed | 0/360 | 0 | not_used | 0 | 0 | 0 |
| reviewed_no_agents | 5/120 | 5 | complete | 0 | 1 | 0 |
| reviewed_no_recheck | 0/360 | 0 | not_used | 0 | 0 | 0 |
| reviewed_single | 12/360 | 5 | complete | 0 | 2 | 0 |
| telemetry | 0/120 | 0 | not_used | 0 | 0 | 0 |
| telemetry_detail | 0/120 | 0 | not_used | 0 | 0 | 0 |
| threshold | 0/120 | 0 | not_used | 0 | 0 | 0 |

Older v2 traces may record a recheck without a before/after outcome event. Those effects are unknown; zero recorded changes is not evidence of zero effect. Subsequent arbitration may also change the final label after a recorded recheck.

### Arbitration rules (post-hoc run counts)

Shared rules describe the same override and must not be added as independent prevented accusations. These are associations within the saved decision path, not counterfactual causal effects.

- arb_no_agents:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation': 1}

## 5b. Agent commentary screening (keyword heuristic)

67/123 malicious-diagnosis runs contain at least one configured phrase suggesting an alternative to malice. This is an automated screening flag, not an adjudicated contradiction rate or a reasoning score. Negation, quotations and context can produce false positives; read the case text before judging it.

Free text remains unverified commentary, separate from measured facts and structured claim checks. The learned classifier owns the class; reviewers can affect which evidence view is inspected.

### Recorded execution failures

| system | case | seed | error |
|---|---|---|---|
| reviewed_single | MEDIUM_08876 | 17 | ValueError: The structured claim must cite its supporting IDs: C.queue.mean, C.queue_drop, F.ratio |
| reviewed_single | MEDIUM_02726 | 42 | ValueError: The structured claim must cite its supporting IDs: C.queue.mean, C.queue_drop, F.ratio |
| reviewed_single | MEDIUM_08876 | 42 | ValueError: The structured claim must cite its supporting IDs: C.queue.mean, C.queue_drop, F.ratio |

## 6. Reproducibility and limits

- Saved trace timestamps: 2026-12-04T15:12:25.004878+00:00 to 2026-12-04T16:19:46.509309+00:00.
- Recorded backend(s): None, telemetry; contexts: 2529f4a3bd12fe82fbf12b09dc052dbbb62ee2a93f9c6c15c3dba9f05ed1d75b.
- Source traces are checksum-verified by the report command. Original run folders and old summaries remain unchanged.
- Development validation was used during policy design; its metrics are optimistic estimates for that policy. Previously inspected test cases are now exposed and cannot be reused to certify a tuned successor as an untouched test.
- Results measure agreement with synthetic dataset labels, not real-world deployment effectiveness or proof of malicious intent.
- Cases were selected by session; the bootstrap assumes selected sessions are independent. Dependence induced by the synthetic generator is not measured.
- Saved source code hash: `a5e0b56c90ac0f96554b62129f7c208206a118418b8b16b2c564c677ec1ac11d`; selected seeds: [17, 42, 73]; fresh plan ID: not applicable.
- Saved reviewer-model setting: `qwen3:4b-instruct-2507-q4_K_M`, temperature 0.1, context 8192, model/tool call caps 9/8 (from the saved run plan, not the current config). A configured model is not evidence of a model call; see the execution-cost table.

### Source completeness verification

```json
{
  "status": "exact_expected_jobs_verified",
  "expected_jobs": 1680,
  "actual_jobs": 1680
}
```

# Report tables (recomputed from saved traces)

Cases were selected before scoring from cases previously unscored in recorded project history. The saved plan excludes known exposures and freezes the source; unrecorded external experiments cannot be certified. Results concern synthetic data. No classifier, rule, prompt or prediction was changed to generate this report.

All saved runs, including failures, remain in the metric denominators. Repeated seeds are repeated observations of the same case; paired intervals resample selected sessions, retaining all cases and seeds within each session (case resampling when one case represents a session). A single seed does not test repeatability.

## 1. System comparison — matched cases

Every system below is scored on the same 200 full-evidence cases. Counts explicitly distinguish runs from distinct cases.

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed | 200 | 600 | 0.8324 | 0.8270 | 0.825 | 18/282 | 159/219 | 0.750 | 0.250 | 0 |
| reviewed_no_agents | 200 | 200 | 0.8364 | 0.8339 | 0.830 | 6/94 | 53/73 | 0.745 | 0.255 | 0 |
| reviewed_no_recheck | 200 | 600 | 0.8342 | 0.8217 | 0.825 | 15/282 | 159/219 | 0.725 | 0.275 | 0 |
| reviewed_single | 200 | 600 | 0.8364 | 0.8339 | 0.830 | 18/282 | 159/219 | 0.745 | 0.255 | 0 |
| telemetry | 200 | 200 | 0.8342 | 0.8217 | 0.825 | 5/94 | 53/73 | 0.725 | 0.275 | 0 |
| telemetry_detail | 200 | 200 | 0.8324 | 0.8285 | 0.825 | 6/94 | 53/73 | 0.755 | 0.245 | 0 |
| threshold | 200 | 200 | N/A (grouped only) | 0.4387 | N/A | 13/94 | 42/73 | 1.000 | 0.000 | 0 |

Coverage is the share of scheduled runs with a substantive benign or malicious diagnosis. `uncertain_needs_more_evidence` is both the abstention output and a scored reference class: correct uncertainty on a reference-uncertain case remains a correct six-class result. Coverage alone is not accuracy.

The fixed threshold baseline, when present, predicts grouped labels only. Its six-class F1 and accuracy are not applicable; it is compared on grouped F1, grouped accuracy, false accusations and attack recall.

A failed run cannot count as a false accusation because it produced no valid decision; any apparent false-accusation reduction must therefore be read alongside failure rate, attack recall and coverage.

### Paired differences versus telemetry

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| reviewed | six_class_accuracy | 200 | +0.0000 | [-0.0250, +0.0250] |
| reviewed | grouped_accuracy | 200 | +0.0050 | [-0.0200, +0.0300] |
| reviewed | false_accusation_rate | 94 | +0.0106 | [+0.0000, +0.0319] |
| reviewed | malicious_recall | 73 | +0.0000 | [-0.0411, +0.0411] |
| reviewed | six_class_macro_f1 | 200 | -0.0018 | [-0.0235, +0.0196] |
| reviewed_no_agents | six_class_accuracy | 200 | +0.0050 | [-0.0150, +0.0250] |
| reviewed_no_agents | grouped_accuracy | 200 | +0.0100 | [-0.0150, +0.0350] |
| reviewed_no_agents | false_accusation_rate | 94 | +0.0106 | [+0.0000, +0.0319] |
| reviewed_no_agents | malicious_recall | 73 | +0.0000 | [-0.0411, +0.0411] |
| reviewed_no_agents | six_class_macro_f1 | 200 | +0.0022 | [-0.0177, +0.0219] |
| reviewed_no_recheck | six_class_accuracy | 200 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | grouped_accuracy | 200 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | false_accusation_rate | 94 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | malicious_recall | 73 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_macro_f1 | 200 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_accuracy | 200 | +0.0050 | [-0.0150, +0.0250] |
| reviewed_single | grouped_accuracy | 200 | +0.0100 | [-0.0150, +0.0350] |
| reviewed_single | false_accusation_rate | 94 | +0.0106 | [+0.0000, +0.0319] |
| reviewed_single | malicious_recall | 73 | +0.0000 | [-0.0411, +0.0411] |
| reviewed_single | six_class_macro_f1 | 200 | +0.0022 | [-0.0177, +0.0219] |
| telemetry_detail | six_class_accuracy | 200 | +0.0000 | [-0.0250, +0.0250] |
| telemetry_detail | grouped_accuracy | 200 | +0.0050 | [-0.0200, +0.0300] |
| telemetry_detail | false_accusation_rate | 94 | +0.0106 | [+0.0000, +0.0319] |
| telemetry_detail | malicious_recall | 73 | +0.0000 | [-0.0411, +0.0411] |
| telemetry_detail | six_class_macro_f1 | 200 | -0.0018 | [-0.0235, +0.0193] |
| threshold | grouped_accuracy | 200 | -0.2250 | [-0.3000, -0.1450] |
| threshold | false_accusation_rate | 94 | +0.0851 | [+0.0106, +0.1596] |
| threshold | malicious_recall | 73 | -0.1507 | [-0.2603, -0.0411] |

Intervals use 2,000 bootstrap resamples of selected sessions, preserving their cases and all seeds. With one case per session this is a case bootstrap. They describe sampling uncertainty for this synthetic selected population, not proof of real-world safety or causal reasoning quality. Macro-F1 is nonlinear; there is no per-case F1 win count.

### Paired differences versus the matched deterministic evidence review

This is the relevant agent ablation for the reviewed workflow. It shares the new decision policy and available inspection tool; historical arbitration without agents uses a different policy.

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| reviewed | six_class_accuracy | 200 | -0.0050 | [-0.0150, +0.0000] |
| reviewed | grouped_accuracy | 200 | -0.0050 | [-0.0150, +0.0000] |
| reviewed | false_accusation_rate | 94 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | malicious_recall | 73 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_macro_f1 | 200 | -0.0040 | [-0.0136, +0.0000] |
| reviewed_no_recheck | six_class_accuracy | 200 | -0.0050 | [-0.0250, +0.0150] |
| reviewed_no_recheck | grouped_accuracy | 200 | -0.0100 | [-0.0350, +0.0150] |
| reviewed_no_recheck | false_accusation_rate | 94 | -0.0106 | [-0.0319, +0.0000] |
| reviewed_no_recheck | malicious_recall | 73 | +0.0000 | [-0.0411, +0.0411] |
| reviewed_no_recheck | six_class_macro_f1 | 200 | -0.0022 | [-0.0219, +0.0177] |
| reviewed_single | six_class_accuracy | 200 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | grouped_accuracy | 200 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | false_accusation_rate | 94 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | malicious_recall | 73 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_macro_f1 | 200 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | six_class_accuracy | 200 | -0.0050 | [-0.0250, +0.0150] |
| telemetry | grouped_accuracy | 200 | -0.0100 | [-0.0350, +0.0150] |
| telemetry | false_accusation_rate | 94 | -0.0106 | [-0.0319, +0.0000] |
| telemetry | malicious_recall | 73 | +0.0000 | [-0.0411, +0.0411] |
| telemetry | six_class_macro_f1 | 200 | -0.0022 | [-0.0219, +0.0177] |
| telemetry_detail | six_class_accuracy | 200 | -0.0050 | [-0.0150, +0.0000] |
| telemetry_detail | grouped_accuracy | 200 | -0.0050 | [-0.0150, +0.0000] |
| telemetry_detail | false_accusation_rate | 94 | +0.0000 | [+0.0000, +0.0000] |
| telemetry_detail | malicious_recall | 73 | +0.0000 | [+0.0000, +0.0000] |
| telemetry_detail | six_class_macro_f1 | 200 | -0.0041 | [-0.0137, +0.0005] |
| threshold | grouped_accuracy | 200 | -0.2350 | [-0.3100, -0.1600] |
| threshold | false_accusation_rate | 94 | +0.0745 | [-0.0106, +0.1489] |
| threshold | malicious_recall | 73 | -0.1507 | [-0.2603, -0.0548] |

### Per-split matched results

**case_heldout_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed | 50 | 150 | 0.7068 | 0.7298 | 0.720 | 15/69 | 30/51 | 0.640 | 0.360 | 0 |
| reviewed_no_agents | 50 | 50 | 0.7068 | 0.7298 | 0.720 | 5/23 | 10/17 | 0.640 | 0.360 | 0 |
| reviewed_no_recheck | 50 | 150 | 0.7137 | 0.7283 | 0.720 | 12/69 | 30/51 | 0.620 | 0.380 | 0 |
| reviewed_single | 50 | 150 | 0.7068 | 0.7298 | 0.720 | 15/69 | 30/51 | 0.640 | 0.360 | 0 |
| telemetry | 50 | 50 | 0.7137 | 0.7283 | 0.720 | 4/23 | 10/17 | 0.620 | 0.380 | 0 |
| telemetry_detail | 50 | 50 | 0.7050 | 0.7317 | 0.720 | 5/23 | 10/17 | 0.660 | 0.340 | 0 |
| threshold | 50 | 50 | N/A (grouped only) | 0.4120 | N/A | 6/23 | 11/17 | 1.000 | 0.000 | 0 |

**easy_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed | 50 | 150 | 0.9519 | 0.9552 | 0.940 | 0/69 | 57/66 | 0.900 | 0.100 | 0 |
| reviewed_no_agents | 50 | 50 | 0.9519 | 0.9552 | 0.940 | 0/23 | 19/22 | 0.900 | 0.100 | 0 |
| reviewed_no_recheck | 50 | 150 | 0.9519 | 0.9552 | 0.940 | 0/69 | 57/66 | 0.900 | 0.100 | 0 |
| reviewed_single | 50 | 150 | 0.9519 | 0.9552 | 0.940 | 0/69 | 57/66 | 0.900 | 0.100 | 0 |
| telemetry | 50 | 50 | 0.9519 | 0.9552 | 0.940 | 0/23 | 19/22 | 0.900 | 0.100 | 0 |
| telemetry_detail | 50 | 50 | 0.9519 | 0.9552 | 0.940 | 0/23 | 19/22 | 0.900 | 0.100 | 0 |
| threshold | 50 | 50 | N/A (grouped only) | 0.4708 | N/A | 1/23 | 12/22 | 1.000 | 0.000 | 0 |

**hard_stress_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed | 50 | 150 | 0.7103 | 0.7152 | 0.680 | 3/69 | 24/51 | 0.600 | 0.400 | 0 |
| reviewed_no_agents | 50 | 50 | 0.7103 | 0.7152 | 0.680 | 1/23 | 8/17 | 0.600 | 0.400 | 0 |
| reviewed_no_recheck | 50 | 150 | 0.6755 | 0.6741 | 0.660 | 3/69 | 21/51 | 0.560 | 0.440 | 0 |
| reviewed_single | 50 | 150 | 0.7103 | 0.7152 | 0.680 | 3/69 | 24/51 | 0.600 | 0.400 | 0 |
| telemetry | 50 | 50 | 0.6755 | 0.6741 | 0.660 | 1/23 | 7/17 | 0.560 | 0.440 | 0 |
| telemetry_detail | 50 | 50 | 0.7103 | 0.7152 | 0.680 | 1/23 | 8/17 | 0.600 | 0.400 | 0 |
| threshold | 50 | 50 | N/A (grouped only) | 0.3317 | N/A | 5/23 | 6/17 | 1.000 | 0.000 | 0 |

**medium_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed | 50 | 150 | 0.9544 | 0.9516 | 0.960 | 0/75 | 48/51 | 0.860 | 0.140 | 0 |
| reviewed_no_agents | 50 | 50 | 0.9782 | 0.9834 | 0.980 | 0/25 | 16/17 | 0.840 | 0.160 | 0 |
| reviewed_no_recheck | 50 | 150 | 0.9829 | 0.9736 | 0.980 | 0/75 | 51/51 | 0.820 | 0.180 | 0 |
| reviewed_single | 50 | 150 | 0.9782 | 0.9834 | 0.980 | 0/75 | 48/51 | 0.840 | 0.160 | 0 |
| telemetry | 50 | 50 | 0.9829 | 0.9736 | 0.980 | 0/25 | 17/17 | 0.820 | 0.180 | 0 |
| telemetry_detail | 50 | 50 | 0.9544 | 0.9516 | 0.960 | 0/25 | 16/17 | 0.860 | 0.140 | 0 |
| threshold | 50 | 50 | N/A (grouped only) | 0.5375 | N/A | 1/25 | 13/17 | 1.000 | 0.000 | 0 |

## 2. Execution cost (mean per run on the matched cases)

| system | runs | seconds | p95 seconds | model calls | tool calls | input tokens | output tokens | repairs |
|---|---|---|---|---|---|---|---|---|
| reviewed | 600 | 4.65 | 8.43 | 3.4 | 4.4 | 4695 | 279 | 0.00 |
| reviewed_no_agents | 200 | 0.03 | 0.05 | 0.0 | 2.2 | 0 | 0 | 0.00 |
| reviewed_no_recheck | 600 | 3.83 | 4.85 | 3.1 | 4.0 | 3281 | 246 | 0.00 |
| reviewed_single | 600 | 2.04 | 4.11 | 1.1 | 2.2 | 2074 | 125 | 0.00 |
| telemetry | 200 | 0.03 | 0.04 | 0.0 | 1.0 | 0 | 0 | 0.00 |
| telemetry_detail | 200 | 0.03 | 0.05 | 0.0 | 1.0 | 0 | 0 | 0.00 |
| threshold | 200 | 0.00 | 0.00 | 0.0 | 1.0 | 0 | 0 | 0.00 |

The saved traces record local model API cost as $0. This excludes hardware, electricity, development time and ChatGPT credits. Timings belong to the saved execution environment and include its loading/queueing conditions.

### Response validation and repairs

| system | repair attempts | runs needing repair | repaired successes | terminal failures | rejected audit claims |
|---|---|---|---|---|---|
| reviewed | 0 | 0/600 | 0 | 0 | 0/600 |
| reviewed_no_agents | 0 | 0/200 | 0 | 0 | 0/0 |
| reviewed_no_recheck | 0 | 0/600 | 0 | 0 | 0/600 |
| reviewed_single | 0 | 0/600 | 0 | 0 | 0/0 |
| telemetry | 0 | 0/200 | 0 | 0 | 0/0 |
| telemetry_detail | 0 | 0/200 | 0 | 0 | 0/0 |
| threshold | 0 | 0/200 | 0 | 0 | 0/0 |

A repaired success still consumes extra calls and time. Terminal failures remain in every scheduled-run denominator. A rejected auditor claim is separate from a rejected forwarding/network claim.

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.778 | 0.875 | 81 |
| honest_link_degradation | 0.750 | 0.789 | 0.769 | 114 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 87 |
| malicious_blackhole | 1.000 | 0.971 | 0.986 | 105 |
| malicious_selective_forwarding | 0.731 | 0.500 | 0.594 | 114 |
| uncertain_needs_more_evidence | 0.640 | 0.970 | 0.771 | 99 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 63 | 12 | 0 | 0 | 0 | 6 | 0 |
| link-degr | 0 | 90 | 0 | 0 | 18 | 6 | 0 |
| congestion | 0 | 0 | 87 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 102 | 0 | 3 | 0 |
| selective | 0 | 18 | 0 | 0 | 57 | 39 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 3 | 96 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_no_agents

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.778 | 0.875 | 27 |
| honest_link_degradation | 0.750 | 0.789 | 0.769 | 38 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 29 |
| malicious_blackhole | 1.000 | 0.971 | 0.986 | 35 |
| malicious_selective_forwarding | 0.760 | 0.500 | 0.603 | 38 |
| uncertain_needs_more_evidence | 0.647 | 1.000 | 0.786 | 33 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 21 | 4 | 0 | 0 | 0 | 2 | 0 |
| link-degr | 0 | 30 | 0 | 0 | 6 | 2 | 0 |
| congestion | 0 | 0 | 29 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 34 | 0 | 1 | 0 |
| selective | 0 | 6 | 0 | 0 | 19 | 13 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 33 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_no_recheck

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.778 | 0.875 | 81 |
| honest_link_degradation | 0.811 | 0.789 | 0.800 | 114 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 87 |
| malicious_blackhole | 1.000 | 0.914 | 0.955 | 105 |
| malicious_selective_forwarding | 0.769 | 0.526 | 0.625 | 114 |
| uncertain_needs_more_evidence | 0.600 | 1.000 | 0.750 | 99 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 63 | 6 | 0 | 0 | 0 | 12 | 0 |
| link-degr | 0 | 90 | 0 | 0 | 15 | 9 | 0 |
| congestion | 0 | 0 | 87 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 96 | 3 | 6 | 0 |
| selective | 0 | 15 | 0 | 0 | 60 | 39 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 99 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_single

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.778 | 0.875 | 81 |
| honest_link_degradation | 0.750 | 0.789 | 0.769 | 114 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 87 |
| malicious_blackhole | 1.000 | 0.971 | 0.986 | 105 |
| malicious_selective_forwarding | 0.760 | 0.500 | 0.603 | 114 |
| uncertain_needs_more_evidence | 0.647 | 1.000 | 0.786 | 99 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 63 | 12 | 0 | 0 | 0 | 6 | 0 |
| link-degr | 0 | 90 | 0 | 0 | 18 | 6 | 0 |
| congestion | 0 | 0 | 87 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 102 | 0 | 3 | 0 |
| selective | 0 | 18 | 0 | 0 | 57 | 39 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 99 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.778 | 0.875 | 27 |
| honest_link_degradation | 0.811 | 0.789 | 0.800 | 38 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 29 |
| malicious_blackhole | 1.000 | 0.914 | 0.955 | 35 |
| malicious_selective_forwarding | 0.769 | 0.526 | 0.625 | 38 |
| uncertain_needs_more_evidence | 0.600 | 1.000 | 0.750 | 33 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 21 | 2 | 0 | 0 | 0 | 4 | 0 |
| link-degr | 0 | 30 | 0 | 0 | 5 | 3 | 0 |
| congestion | 0 | 0 | 29 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 32 | 1 | 2 | 0 |
| selective | 0 | 5 | 0 | 0 | 20 | 13 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 33 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry_detail

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.778 | 0.875 | 27 |
| honest_link_degradation | 0.732 | 0.789 | 0.759 | 38 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 29 |
| malicious_blackhole | 1.000 | 0.971 | 0.986 | 35 |
| malicious_selective_forwarding | 0.731 | 0.500 | 0.594 | 38 |
| uncertain_needs_more_evidence | 0.653 | 0.970 | 0.780 | 33 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 21 | 4 | 0 | 0 | 0 | 2 | 0 |
| link-degr | 0 | 30 | 0 | 0 | 6 | 2 | 0 |
| congestion | 0 | 0 | 29 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 34 | 0 | 1 | 0 |
| selective | 0 | 7 | 0 | 0 | 19 | 12 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 1 | 32 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: threshold

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| benign | 0.600 | 0.862 | 0.707 | 94 |
| malicious | 0.646 | 0.575 | 0.609 | 73 |
| insufficient_evidence | 0.000 | 0.000 | 0.000 | 33 |

| true / predicted | benign | malicious | insufficient_evidence | execution_failed |
|---|---|---|---|---|
| benign | 81 | 13 | 0 | 0 |
| malicious | 31 | 42 | 0 | 0 |
| insufficient_evidence | 23 | 10 | 0 | 0 |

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

- Both specialist claim records exist in 600/600 runs; both accepted in 600 of those runs. Allowed options were constrained by code; acceptance measures compliance, not independent reasoning accuracy.
- Network verdicts: {'indeterminate': 342, 'link_degradation': 114, 'none_supported': 45, 'congestion': 99}.
- Forwarding verdicts: {'partial_forwarding_loss': 390, 'near_total_forwarding_loss': 126, 'no_forwarding_anomaly': 84}.
- Coordinator calls: 267 of 600 runs; decisions {('inspect_raw', 'low_margin'): 24, ('accept', 'none'): 135, ('inspect_raw', 'normal_without_normal_forwarding'): 9, ('inspect_raw', 'auditor_verified_conflict'): 99}.

### Specialist verdict diversity

| system | role | claim records | distinct cases | most frequent verdict | share | rejected claims |
|---|---|---|---|---|---|---|
| reviewed | forwarding | 600 | 200 | partial_forwarding_loss | 0.650 | 0 |
| reviewed_no_recheck | forwarding | 600 | 200 | partial_forwarding_loss | 0.650 | 0 |
| reviewed_single | forwarding | 600 | 200 | partial_forwarding_loss | 0.650 | 0 |
| reviewed | network | 600 | 200 | indeterminate | 0.570 | 0 |
| reviewed_no_recheck | network | 600 | 200 | indeterminate | 0.567 | 0 |
| reviewed_single | network | 600 | 200 | none_supported | 0.597 | 0 |

Verdict diversity and claim acceptance describe constrained outputs, not an independent reasoning score. Three seeds do not create three independent cases.

### Seed stability

| system | distinct cases | cases with multiple successful seeds | identical among those cases | assessment |
|---|---|---|---|---|
| reviewed | 200 | 200 | 200 | observed_stable |
| reviewed_no_agents | 200 | 0 | not tested | not_tested_single_seed |
| reviewed_no_recheck | 200 | 200 | 200 | observed_stable |
| reviewed_single | 200 | 200 | 200 | observed_stable |
| telemetry | 200 | 0 | not tested | not_tested_single_seed |
| telemetry_detail | 200 | 0 | not tested | not_tested_single_seed |
| threshold | 200 | 0 | not tested | not_tested_single_seed |

### Recheck effectiveness (recorded before/after proposals)

| system | rechecked runs | distinct rechecked cases | instrumentation | corrected | worsened | unknown outcomes |
|---|---|---|---|---|---|---|
| reviewed | 132/600 | 44 | complete | 9 | 9 | 0 |
| reviewed_no_agents | 17/200 | 17 | complete | 3 | 2 | 0 |
| reviewed_no_recheck | 0/600 | 0 | not_used | 0 | 0 | 0 |
| reviewed_single | 51/600 | 17 | complete | 9 | 6 | 0 |
| telemetry | 0/200 | 0 | not_used | 0 | 0 | 0 |
| telemetry_detail | 0/200 | 0 | not_used | 0 | 0 | 0 |
| threshold | 0/200 | 0 | not_used | 0 | 0 | 0 |

Older v2 traces may record a recheck without a before/after outcome event. Those effects are unknown; zero recorded changes is not evidence of zero effect. Subsequent arbitration may also change the final label after a recorded recheck.

### Arbitration rules (post-hoc run counts)

Shared rules describe the same override and must not be added as independent prevented accusations. These are associations within the saved decision path, not counterfactual causal effects.

No rule outcomes recorded.

## 5b. Agent commentary screening (keyword heuristic)

33/180 malicious-diagnosis runs contain at least one configured phrase suggesting an alternative to malice. This is an automated screening flag, not an adjudicated contradiction rate or a reasoning score. Negation, quotations and context can produce false positives; read the case text before judging it.

Free text remains unverified commentary, separate from measured facts and structured claim checks. The learned classifier owns the class; reviewers can affect which evidence view is inspected.

### Missing-evidence conditions (separate from the full-evidence comparison)

**no_conditions**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed | 20 | 20 | 0.0303 | 0.0606 | 0.100 | 0/10 | 0/8 | 0.000 | 1.000 | 0 |
| reviewed_no_agents | 20 | 20 | 0.0303 | 0.0606 | 0.100 | 0/10 | 0/8 | 0.000 | 1.000 | 0 |
| reviewed_no_recheck | 20 | 20 | 0.0303 | 0.0606 | 0.100 | 0/10 | 0/8 | 0.000 | 1.000 | 0 |
| reviewed_single | 20 | 20 | 0.0303 | 0.0606 | 0.100 | 0/10 | 0/8 | 0.000 | 1.000 | 0 |

**no_external**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed | 20 | 20 | 0.0303 | 0.0606 | 0.100 | 0/10 | 0/8 | 0.000 | 1.000 | 0 |
| reviewed_no_agents | 20 | 20 | 0.0303 | 0.0606 | 0.100 | 0/10 | 0/8 | 0.000 | 1.000 | 0 |
| reviewed_no_recheck | 20 | 20 | 0.0303 | 0.0606 | 0.100 | 0/10 | 0/8 | 0.000 | 1.000 | 0 |
| reviewed_single | 20 | 20 | 0.0303 | 0.0606 | 0.100 | 0/10 | 0/8 | 0.000 | 1.000 | 0 |

A deterministic whole-family guard forces uncertainty when required evidence is absent. Successful execution and 100% abstention demonstrate the guard; they do not demonstrate useful attack classification under missing evidence.


## 6. Reproducibility and limits

- Saved trace timestamps: 2026-12-04T21:32:12.276430+00:00 to 2026-12-04T23:19:29.245659+00:00.
- Recorded backend(s): None, telemetry; contexts: 82749c304f0bab5e26d033eaf917d029ff61b0fd1b85b63fa0bf74dca2f295a7.
- Source traces are checksum-verified by the report command. Original run folders and old summaries remain unchanged.
- Development validation was used during policy design; its metrics are optimistic estimates for that policy. Previously inspected test cases are now exposed and cannot be reused to certify a tuned successor as an untouched test.
- Results measure agreement with synthetic dataset labels, not real-world deployment effectiveness or proof of malicious intent.
- Cases were selected by session; the bootstrap assumes selected sessions are independent. Dependence induced by the synthetic generator is not measured.
- Saved source code hash: `3460cd23fdd584e9a7773bb23d3674b5be1f36a61333e75199cf18c67b0d0779`; selected seeds: [17, 42, 73]; fresh plan ID: not applicable.
- Saved reviewer-model setting: `qwen3:4b-instruct-2507-q4_K_M`, temperature 0.1, context 8192, model/tool call caps 9/8 (from the saved run plan, not the current config). A configured model is not evidence of a model call; see the execution-cost table.

### Source completeness verification

```json
{
  "status": "exact_expected_jobs_verified",
  "expected_jobs": 2760,
  "actual_jobs": 2760
}
```

# Report tables (recomputed from saved traces)

These are historical results from the recorded code and model configuration. They do not measure the new v3.3 inference changes. No classifier, rule, prompt or prediction was changed to generate this report.

All saved runs, including failures, remain in the metric denominators. Repeated seeds are repeated observations of the same case; paired intervals resample selected sessions, retaining all cases and seeds within each session (case resampling when one case represents a session). A single seed does not test repeatability.

## 1. System comparison — matched cases

Every system below is scored on the same 200 full-evidence cases. Counts explicitly distinguish runs from distinct cases.

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 200 | 200 | 0.7686 | 0.7920 | 0.775 | 8/95 | 48/64 | 0.695 | 0.305 | 0 |
| arb_no_recheck | 200 | 200 | 0.7477 | 0.7679 | 0.755 | 7/95 | 46/64 | 0.670 | 0.330 | 0 |
| arb_single | 200 | 200 | 0.7587 | 0.7780 | 0.765 | 8/95 | 47/64 | 0.685 | 0.315 | 0 |
| arbitrated | 200 | 200 | 0.7477 | 0.7679 | 0.755 | 7/95 | 46/64 | 0.670 | 0.330 | 0 |
| collaborative | 200 | 200 | 0.7956 | 0.8252 | 0.805 | 8/95 | 53/64 | 0.725 | 0.275 | 0 |
| single | 200 | 200 | 0.8009 | 0.8252 | 0.810 | 8/95 | 53/64 | 0.725 | 0.275 | 0 |
| telemetry | 200 | 200 | 0.7841 | 0.8104 | 0.795 | 9/95 | 51/64 | 0.720 | 0.280 | 0 |

Coverage is the share of scheduled runs with a substantive benign or malicious diagnosis. `uncertain_needs_more_evidence` is both the abstention output and a scored reference class: correct uncertainty on a reference-uncertain case remains a correct six-class result. Coverage alone is not accuracy.

The fixed threshold baseline, when present, predicts grouped labels only. Its six-class F1 and accuracy are not applicable; it is compared on grouped F1, grouped accuracy, false accusations and attack recall.

A failed run cannot count as a false accusation because it produced no valid decision; any apparent false-accusation reduction must therefore be read alongside failure rate, attack recall and coverage.

### Paired differences versus telemetry

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| arb_no_agents | six_class_accuracy | 200 | -0.0200 | [-0.0500, +0.0100] |
| arb_no_agents | grouped_accuracy | 200 | -0.0150 | [-0.0450, +0.0150] |
| arb_no_agents | false_accusation_rate | 95 | -0.0105 | [-0.0316, +0.0000] |
| arb_no_agents | malicious_recall | 64 | -0.0469 | [-0.1250, +0.0156] |
| arb_no_agents | six_class_macro_f1 | 200 | -0.0155 | [-0.0477, +0.0159] |
| arb_no_recheck | six_class_accuracy | 200 | -0.0400 | [-0.0700, -0.0150] |
| arb_no_recheck | grouped_accuracy | 200 | -0.0400 | [-0.0700, -0.0150] |
| arb_no_recheck | false_accusation_rate | 95 | -0.0211 | [-0.0526, +0.0000] |
| arb_no_recheck | malicious_recall | 64 | -0.0781 | [-0.1562, -0.0156] |
| arb_no_recheck | six_class_macro_f1 | 200 | -0.0364 | [-0.0651, -0.0149] |
| arb_single | six_class_accuracy | 200 | -0.0300 | [-0.0600, -0.0050] |
| arb_single | grouped_accuracy | 200 | -0.0300 | [-0.0600, -0.0050] |
| arb_single | false_accusation_rate | 95 | -0.0105 | [-0.0316, +0.0000] |
| arb_single | malicious_recall | 64 | -0.0625 | [-0.1250, -0.0156] |
| arb_single | six_class_macro_f1 | 200 | -0.0254 | [-0.0533, -0.0010] |
| arbitrated | six_class_accuracy | 200 | -0.0400 | [-0.0700, -0.0150] |
| arbitrated | grouped_accuracy | 200 | -0.0400 | [-0.0700, -0.0150] |
| arbitrated | false_accusation_rate | 95 | -0.0211 | [-0.0526, +0.0000] |
| arbitrated | malicious_recall | 64 | -0.0781 | [-0.1562, -0.0156] |
| arbitrated | six_class_macro_f1 | 200 | -0.0364 | [-0.0651, -0.0149] |
| collaborative | six_class_accuracy | 200 | +0.0100 | [-0.0150, +0.0350] |
| collaborative | grouped_accuracy | 200 | +0.0150 | [-0.0100, +0.0450] |
| collaborative | false_accusation_rate | 95 | -0.0105 | [-0.0316, +0.0000] |
| collaborative | malicious_recall | 64 | +0.0312 | [-0.0312, +0.0938] |
| collaborative | six_class_macro_f1 | 200 | +0.0115 | [-0.0153, +0.0386] |
| single | six_class_accuracy | 200 | +0.0150 | [-0.0050, +0.0400] |
| single | grouped_accuracy | 200 | +0.0150 | [-0.0100, +0.0450] |
| single | false_accusation_rate | 95 | -0.0105 | [-0.0316, +0.0000] |
| single | malicious_recall | 64 | +0.0312 | [-0.0312, +0.0938] |
| single | six_class_macro_f1 | 200 | +0.0168 | [-0.0073, +0.0433] |

Intervals use 2,000 bootstrap resamples of selected sessions, preserving their cases and all seeds. With one case per session this is a case bootstrap. They describe sampling uncertainty for this synthetic selected population, not proof of real-world safety or causal reasoning quality. Macro-F1 is nonlinear; there is no per-case F1 win count.

### Paired differences versus arbitration without agents

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| arb_no_recheck | six_class_accuracy | 200 | -0.0200 | [-0.0400, -0.0050] |
| arb_no_recheck | grouped_accuracy | 200 | -0.0250 | [-0.0500, -0.0050] |
| arb_no_recheck | false_accusation_rate | 95 | -0.0105 | [-0.0316, +0.0000] |
| arb_no_recheck | malicious_recall | 64 | -0.0312 | [-0.0781, +0.0000] |
| arb_no_recheck | six_class_macro_f1 | 200 | -0.0210 | [-0.0458, -0.0015] |
| arb_single | six_class_accuracy | 200 | -0.0100 | [-0.0250, +0.0000] |
| arb_single | grouped_accuracy | 200 | -0.0150 | [-0.0350, +0.0000] |
| arb_single | false_accusation_rate | 95 | +0.0000 | [+0.0000, +0.0000] |
| arb_single | malicious_recall | 64 | -0.0156 | [-0.0469, +0.0000] |
| arb_single | six_class_macro_f1 | 200 | -0.0100 | [-0.0287, +0.0020] |
| arbitrated | six_class_accuracy | 200 | -0.0200 | [-0.0400, -0.0050] |
| arbitrated | grouped_accuracy | 200 | -0.0250 | [-0.0500, -0.0050] |
| arbitrated | false_accusation_rate | 95 | -0.0105 | [-0.0316, +0.0000] |
| arbitrated | malicious_recall | 64 | -0.0312 | [-0.0781, +0.0000] |
| arbitrated | six_class_macro_f1 | 200 | -0.0210 | [-0.0458, -0.0015] |
| collaborative | six_class_accuracy | 200 | +0.0300 | [+0.0100, +0.0550] |
| collaborative | grouped_accuracy | 200 | +0.0300 | [+0.0050, +0.0600] |
| collaborative | false_accusation_rate | 95 | +0.0000 | [+0.0000, +0.0000] |
| collaborative | malicious_recall | 64 | +0.0781 | [+0.0156, +0.1562] |
| collaborative | six_class_macro_f1 | 200 | +0.0270 | [+0.0080, +0.0518] |
| single | six_class_accuracy | 200 | +0.0350 | [+0.0100, +0.0600] |
| single | grouped_accuracy | 200 | +0.0300 | [+0.0050, +0.0600] |
| single | false_accusation_rate | 95 | +0.0000 | [+0.0000, +0.0000] |
| single | malicious_recall | 64 | +0.0781 | [+0.0156, +0.1562] |
| single | six_class_macro_f1 | 200 | +0.0322 | [+0.0108, +0.0589] |
| telemetry | six_class_accuracy | 200 | +0.0200 | [-0.0100, +0.0500] |
| telemetry | grouped_accuracy | 200 | +0.0150 | [-0.0150, +0.0450] |
| telemetry | false_accusation_rate | 95 | +0.0105 | [+0.0000, +0.0316] |
| telemetry | malicious_recall | 64 | +0.0469 | [-0.0156, +0.1250] |
| telemetry | six_class_macro_f1 | 200 | +0.0155 | [-0.0159, +0.0477] |

### Larger control cohorts — separate comparisons

These rows include the primary matched cases plus additional cases. Do not compare their F1 directly with an LLM row from the smaller cohort, and do not add their case counts to the primary cohort.

**800 cases per system**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 800 | 800 | 0.7914 | 0.7931 | 0.786 | 28/388 | 195/262 | 0.718 | 0.282 | 0 |
| telemetry | 800 | 800 | 0.8060 | 0.8042 | 0.801 | 32/388 | 201/262 | 0.726 | 0.274 | 0 |

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| arb_no_agents | six_class_accuracy | 800 | -0.0150 | [-0.0275, -0.0025] |
| arb_no_agents | grouped_accuracy | 800 | -0.0100 | [-0.0225, +0.0025] |
| arb_no_agents | false_accusation_rate | 388 | -0.0103 | [-0.0232, -0.0026] |
| arb_no_agents | malicious_recall | 262 | -0.0229 | [-0.0458, +0.0000] |
| arb_no_agents | six_class_macro_f1 | 800 | -0.0147 | [-0.0276, -0.0028] |

### Per-split matched results

**case_heldout_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 50 | 50 | 0.5176 | 0.5946 | 0.540 | 6/23 | 9/19 | 0.580 | 0.420 | 0 |
| arb_no_recheck | 50 | 50 | 0.5171 | 0.5761 | 0.540 | 5/23 | 9/19 | 0.540 | 0.460 | 0 |
| arb_single | 50 | 50 | 0.5176 | 0.5765 | 0.540 | 6/23 | 9/19 | 0.560 | 0.440 | 0 |
| arbitrated | 50 | 50 | 0.5171 | 0.5761 | 0.540 | 5/23 | 9/19 | 0.540 | 0.460 | 0 |
| collaborative | 50 | 50 | 0.5422 | 0.6360 | 0.580 | 6/23 | 12/19 | 0.620 | 0.380 | 0 |
| single | 50 | 50 | 0.5755 | 0.6360 | 0.600 | 6/23 | 12/19 | 0.620 | 0.380 | 0 |
| telemetry | 50 | 50 | 0.5664 | 0.6152 | 0.580 | 6/23 | 10/19 | 0.600 | 0.400 | 0 |

**easy_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 50 | 50 | 0.8984 | 0.8773 | 0.900 | 1/25 | 14/16 | 0.840 | 0.160 | 0 |
| arb_no_recheck | 50 | 50 | 0.8582 | 0.8368 | 0.860 | 1/25 | 13/16 | 0.820 | 0.180 | 0 |
| arb_single | 50 | 50 | 0.8754 | 0.8591 | 0.880 | 1/25 | 13/16 | 0.840 | 0.160 | 0 |
| arbitrated | 50 | 50 | 0.8582 | 0.8368 | 0.860 | 1/25 | 13/16 | 0.820 | 0.180 | 0 |
| collaborative | 50 | 50 | 0.9208 | 0.9058 | 0.920 | 1/25 | 15/16 | 0.860 | 0.140 | 0 |
| single | 50 | 50 | 0.9208 | 0.9058 | 0.920 | 1/25 | 15/16 | 0.860 | 0.140 | 0 |
| telemetry | 50 | 50 | 0.8833 | 0.8728 | 0.880 | 2/25 | 14/16 | 0.860 | 0.140 | 0 |

**hard_stress_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 50 | 50 | 0.6862 | 0.7857 | 0.720 | 1/22 | 12/15 | 0.540 | 0.460 | 0 |
| arb_no_recheck | 50 | 50 | 0.6616 | 0.7676 | 0.700 | 1/22 | 12/15 | 0.520 | 0.480 | 0 |
| arb_single | 50 | 50 | 0.6616 | 0.7676 | 0.700 | 1/22 | 12/15 | 0.520 | 0.480 | 0 |
| arbitrated | 50 | 50 | 0.6616 | 0.7676 | 0.700 | 1/22 | 12/15 | 0.520 | 0.480 | 0 |
| collaborative | 50 | 50 | 0.7411 | 0.8422 | 0.780 | 1/22 | 13/15 | 0.600 | 0.400 | 0 |
| single | 50 | 50 | 0.7411 | 0.8422 | 0.780 | 1/22 | 13/15 | 0.600 | 0.400 | 0 |
| telemetry | 50 | 50 | 0.7464 | 0.8440 | 0.780 | 1/22 | 14/15 | 0.600 | 0.400 | 0 |

**medium_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 50 | 50 | 0.9126 | 0.9355 | 0.940 | 0/25 | 13/14 | 0.820 | 0.180 | 0 |
| arb_no_recheck | 50 | 50 | 0.8873 | 0.9079 | 0.920 | 0/25 | 12/14 | 0.800 | 0.200 | 0 |
| arb_single | 50 | 50 | 0.9126 | 0.9355 | 0.940 | 0/25 | 13/14 | 0.820 | 0.180 | 0 |
| arbitrated | 50 | 50 | 0.8873 | 0.9079 | 0.920 | 0/25 | 12/14 | 0.800 | 0.200 | 0 |
| collaborative | 50 | 50 | 0.9126 | 0.9355 | 0.940 | 0/25 | 13/14 | 0.820 | 0.180 | 0 |
| single | 50 | 50 | 0.9126 | 0.9355 | 0.940 | 0/25 | 13/14 | 0.820 | 0.180 | 0 |
| telemetry | 50 | 50 | 0.9126 | 0.9355 | 0.940 | 0/25 | 13/14 | 0.820 | 0.180 | 0 |

## 2. Execution cost (mean per run on the matched cases)

| system | runs | seconds | p95 seconds | model calls | tool calls | input tokens | output tokens | repairs |
|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 200 | 0.01 | 0.02 | 0.0 | 2.2 | 0 | 0 | 0.00 |
| arb_no_recheck | 200 | 3.78 | 5.11 | 3.1 | 4.0 | 3266 | 247 | 0.00 |
| arb_single | 200 | 1.84 | 2.91 | 1.0 | 4.1 | 1502 | 103 | 0.01 |
| arbitrated | 200 | 4.19 | 5.83 | 3.1 | 4.0 | 3266 | 245 | 0.00 |
| collaborative | 200 | 12.62 | 18.51 | 6.0 | 5.0 | 11149 | 681 | 0.00 |
| single | 200 | 4.15 | 4.69 | 1.9 | 4.8 | 4255 | 228 | 0.00 |
| telemetry | 200 | 0.01 | 0.02 | 0.0 | 1.0 | 0 | 0 | 0.00 |

The saved traces record local model API cost as $0. This excludes hardware, electricity, development time and ChatGPT credits. Timings belong to the saved execution environment and include its loading/queueing conditions.

## 3. Per-class precision / recall / F1 and confusion matrix: arb_no_agents

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.632 | 0.774 | 38 |
| honest_link_degradation | 0.625 | 0.600 | 0.612 | 25 |
| honest_congestion_full_queue | 0.970 | 1.000 | 0.985 | 32 |
| malicious_blackhole | 1.000 | 0.912 | 0.954 | 34 |
| malicious_selective_forwarding | 0.593 | 0.533 | 0.561 | 30 |
| uncertain_needs_more_evidence | 0.607 | 0.902 | 0.725 | 41 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 24 | 5 | 0 | 0 | 0 | 9 | 0 |
| link-degr | 0 | 15 | 0 | 0 | 8 | 2 | 0 |
| congestion | 0 | 0 | 32 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 31 | 1 | 2 | 0 |
| selective | 0 | 2 | 1 | 0 | 16 | 11 | 0 |
| uncertain | 0 | 2 | 0 | 0 | 2 | 37 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: arb_no_recheck

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.605 | 0.754 | 38 |
| honest_link_degradation | 0.609 | 0.560 | 0.583 | 25 |
| honest_congestion_full_queue | 0.970 | 1.000 | 0.985 | 32 |
| malicious_blackhole | 1.000 | 0.912 | 0.954 | 34 |
| malicious_selective_forwarding | 0.583 | 0.467 | 0.519 | 30 |
| uncertain_needs_more_evidence | 0.561 | 0.902 | 0.692 | 41 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 23 | 4 | 0 | 0 | 0 | 11 | 0 |
| link-degr | 0 | 14 | 0 | 0 | 7 | 4 | 0 |
| congestion | 0 | 0 | 32 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 31 | 1 | 2 | 0 |
| selective | 0 | 3 | 1 | 0 | 14 | 12 | 0 |
| uncertain | 0 | 2 | 0 | 0 | 2 | 37 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: arb_single

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.605 | 0.754 | 38 |
| honest_link_degradation | 0.625 | 0.600 | 0.612 | 25 |
| honest_congestion_full_queue | 0.970 | 1.000 | 0.985 | 32 |
| malicious_blackhole | 1.000 | 0.912 | 0.954 | 34 |
| malicious_selective_forwarding | 0.577 | 0.500 | 0.536 | 30 |
| uncertain_needs_more_evidence | 0.587 | 0.902 | 0.712 | 41 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 23 | 4 | 0 | 0 | 0 | 11 | 0 |
| link-degr | 0 | 15 | 0 | 0 | 8 | 2 | 0 |
| congestion | 0 | 0 | 32 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 31 | 1 | 2 | 0 |
| selective | 0 | 3 | 1 | 0 | 15 | 11 | 0 |
| uncertain | 0 | 2 | 0 | 0 | 2 | 37 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: arbitrated

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.605 | 0.754 | 38 |
| honest_link_degradation | 0.609 | 0.560 | 0.583 | 25 |
| honest_congestion_full_queue | 0.970 | 1.000 | 0.985 | 32 |
| malicious_blackhole | 1.000 | 0.912 | 0.954 | 34 |
| malicious_selective_forwarding | 0.583 | 0.467 | 0.519 | 30 |
| uncertain_needs_more_evidence | 0.561 | 0.902 | 0.692 | 41 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 23 | 4 | 0 | 0 | 0 | 11 | 0 |
| link-degr | 0 | 14 | 0 | 0 | 7 | 4 | 0 |
| congestion | 0 | 0 | 32 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 31 | 1 | 2 | 0 |
| selective | 0 | 3 | 1 | 0 | 14 | 12 | 0 |
| uncertain | 0 | 2 | 0 | 0 | 2 | 37 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: collaborative

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.684 | 0.812 | 38 |
| honest_link_degradation | 0.652 | 0.600 | 0.625 | 25 |
| honest_congestion_full_queue | 0.970 | 1.000 | 0.985 | 32 |
| malicious_blackhole | 0.971 | 0.971 | 0.971 | 34 |
| malicious_selective_forwarding | 0.621 | 0.600 | 0.610 | 30 |
| uncertain_needs_more_evidence | 0.673 | 0.902 | 0.771 | 41 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 26 | 4 | 0 | 0 | 0 | 8 | 0 |
| link-degr | 0 | 15 | 0 | 0 | 8 | 2 | 0 |
| congestion | 0 | 0 | 32 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 33 | 1 | 0 | 0 |
| selective | 0 | 2 | 1 | 1 | 18 | 8 | 0 |
| uncertain | 0 | 2 | 0 | 0 | 2 | 37 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: single

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.711 | 0.831 | 38 |
| honest_link_degradation | 0.682 | 0.600 | 0.638 | 25 |
| honest_congestion_full_queue | 0.970 | 1.000 | 0.985 | 32 |
| malicious_blackhole | 0.971 | 0.971 | 0.971 | 34 |
| malicious_selective_forwarding | 0.621 | 0.600 | 0.610 | 30 |
| uncertain_needs_more_evidence | 0.673 | 0.902 | 0.771 | 41 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 27 | 3 | 0 | 0 | 0 | 8 | 0 |
| link-degr | 0 | 15 | 0 | 0 | 8 | 2 | 0 |
| congestion | 0 | 0 | 32 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 33 | 1 | 0 | 0 |
| selective | 0 | 2 | 1 | 1 | 18 | 8 | 0 |
| uncertain | 0 | 2 | 0 | 0 | 2 | 37 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.684 | 0.812 | 38 |
| honest_link_degradation | 0.609 | 0.560 | 0.583 | 25 |
| honest_congestion_full_queue | 0.970 | 1.000 | 0.985 | 32 |
| malicious_blackhole | 1.000 | 0.971 | 0.985 | 34 |
| malicious_selective_forwarding | 0.586 | 0.567 | 0.576 | 30 |
| uncertain_needs_more_evidence | 0.661 | 0.902 | 0.763 | 41 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 26 | 4 | 0 | 0 | 0 | 8 | 0 |
| link-degr | 0 | 14 | 0 | 0 | 9 | 2 | 0 |
| congestion | 0 | 0 | 32 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 33 | 1 | 0 | 0 |
| selective | 0 | 3 | 1 | 0 | 17 | 9 | 0 |
| uncertain | 0 | 2 | 0 | 0 | 2 | 37 | 0 |

## 4. Agent roles in the historical v3.1/v3.2 workflow

| role | permitted evidence | structured output |
|---|---|---|
| Forwarding specialist | forwarding counters, external delivery reports, RSSI | forwarding_stance (permitted options only) + one-sentence interpretation |
| Network specialist | queue, RSSI, route-change and mobility evidence | benign_explanation (permitted options only) + one-sentence interpretation |
| Evidence auditor | all evidence plus both specialist reviews | issue (none/missing/stale/conflicting/unsupported_cause), verified against the data |
| Coordinator | verified findings, proposal and margin, recheck triggers and development track record | accept or inspect_raw (only when a trigger exists); never chooses the label |
| Arbitration (code) | classifier proposal, verified signals, verified network claim | may only move a proposal to insufficient evidence; records rule, evidence, agent claim |

## 5. Agent behaviour in `arbitrated` (matched full-evidence runs)

- Both specialist claim records exist in 200/200 runs; both accepted in 200 of those runs. Allowed options were constrained by code; acceptance measures compliance, not independent reasoning accuracy.
- Network verdicts: {'link_degradation': 42, 'congestion': 35, 'indeterminate': 40, 'none_supported': 83}.
- Forwarding verdicts: {'partial_forwarding_loss': 129, 'no_forwarding_anomaly': 35, 'near_total_forwarding_loss': 36}.
- Coordinator calls: 19 of 200 runs; decisions {('accept', 'none'): 19}.

### Seed stability

| system | distinct cases | cases with multiple successful seeds | identical among those cases | assessment |
|---|---|---|---|---|
| arb_no_agents | 200 | 0 | not tested | not_tested_single_seed |
| arb_no_recheck | 200 | 0 | not tested | not_tested_single_seed |
| arb_single | 200 | 0 | not tested | not_tested_single_seed |
| arbitrated | 200 | 0 | not tested | not_tested_single_seed |
| collaborative | 200 | 0 | not tested | not_tested_single_seed |
| single | 200 | 0 | not tested | not_tested_single_seed |
| telemetry | 200 | 0 | not tested | not_tested_single_seed |

### Recheck effectiveness (recorded before/after proposals)

| system | rechecked runs | distinct rechecked cases | instrumentation | corrected | worsened | unknown outcomes |
|---|---|---|---|---|---|---|
| arb_no_agents | 19/200 | 19 | complete | 3 | 2 | 0 |
| arb_no_recheck | 0/200 | 0 | not_used | 0 | 0 | 0 |
| arb_single | 8/200 | 8 | complete | 1 | 1 | 0 |
| arbitrated | 0/200 | 0 | not_used | 0 | 0 | 0 |
| collaborative | 200/200 | 200 | not_recorded | unknown | unknown | 200 |
| single | 185/200 | 185 | not_recorded | unknown | unknown | 185 |
| telemetry | 0/200 | 0 | not_used | 0 | 0 | 0 |

Older v2 traces may record a recheck without a before/after outcome event. Those effects are unknown; zero recorded changes is not evidence of zero effect. Subsequent arbitration may also change the final label after a recorded recheck.

### Arbitration rules (post-hoc run counts)

Shared rules describe the same override and must not be added as independent prevented accusations. These are associations within the saved decision path, not counterfactual causal effects.

- arb_no_agents:R3_blackhole_label_without_near_total_loss: {'lost_true_detection': 1, 'lost_true_detection_shared_with_other_rule': 1}
- arb_no_agents:R4_weak_accusation_without_hard_corroboration: {'lost_true_detection': 1, 'lost_true_detection_shared_with_other_rule': 1}
- arb_no_agents:R6_normal_label_without_normal_forwarding: {'abstained_on_correct_label': 2}
- arb_no_recheck:R3_blackhole_label_without_near_total_loss: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_no_recheck:R4_weak_accusation_without_hard_corroboration: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 2, 'prevented_false_or_unsupported_accusation': 2}
- arb_no_recheck:R5_verified_link_degradation_alternative: {'lost_true_detection': 1}
- arb_no_recheck:R6_normal_label_without_normal_forwarding: {'abstained_on_correct_label': 3}
- arb_single:R3_blackhole_label_without_near_total_loss: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_single:R4_weak_accusation_without_hard_corroboration: {'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_single:R6_normal_label_without_normal_forwarding: {'abstained_on_correct_label': 3}
- arbitrated:R3_blackhole_label_without_near_total_loss: {'lost_true_detection': 1, 'lost_true_detection_shared_with_other_rule': 1}
- arbitrated:R4_weak_accusation_without_hard_corroboration: {'lost_true_detection_shared_with_other_rule': 1, 'prevented_false_or_unsupported_accusation': 2, 'lost_true_detection': 2}
- arbitrated:R5_verified_link_degradation_alternative: {'lost_true_detection': 1}
- arbitrated:R6_normal_label_without_normal_forwarding: {'abstained_on_correct_label': 3}

## 5b. Agent commentary screening (keyword heuristic)

27/55 malicious-diagnosis runs contain at least one configured phrase suggesting an alternative to malice. This is an automated screening flag, not an adjudicated contradiction rate or a reasoning score. Negation, quotations and context can produce false positives; read the case text before judging it.

Free text remains unverified commentary, separate from measured facts and structured claim checks. The learned classifier owns the class; reviewers can affect which evidence view is inspected in the development workflow.

### Missing-evidence conditions (separate from the full-evidence comparison)

**no_conditions**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 200 | 200 | 0.0567 | 0.1134 | 0.205 | 0/95 | 0/64 | 0.000 | 1.000 | 0 |
| arbitrated | 200 | 200 | 0.0567 | 0.1134 | 0.205 | 0/95 | 0/64 | 0.000 | 1.000 | 0 |
| telemetry | 200 | 200 | 0.0567 | 0.1134 | 0.205 | 0/95 | 0/64 | 0.000 | 1.000 | 0 |

**no_external**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 200 | 200 | 0.0567 | 0.1134 | 0.205 | 0/95 | 0/64 | 0.000 | 1.000 | 0 |
| arbitrated | 200 | 200 | 0.0567 | 0.1134 | 0.205 | 0/95 | 0/64 | 0.000 | 1.000 | 0 |
| telemetry | 200 | 200 | 0.0567 | 0.1134 | 0.205 | 0/95 | 0/64 | 0.000 | 1.000 | 0 |

A deterministic whole-family guard forces uncertainty when required evidence is absent. Successful execution and 100% abstention demonstrate the guard; they do not demonstrate useful attack classification under missing evidence.


## 6. Reproducibility and limits

- Saved trace timestamps: 2026-12-03T22:12:26.513018+00:00 to 2026-12-04T00:09:48.316083+00:00.
- Recorded backend(s): telemetry; contexts: b3ea86dbbb573c969e84deec331c38282fbb26a5e3bb0eac8a88a372ff0caa8e.
- Source traces are checksum-verified by the report command. Original run folders and old summaries remain unchanged.
- Development validation was used during policy design; its metrics are optimistic estimates for that policy. Previously inspected test cases are now exposed and cannot be reused to certify a tuned successor as an untouched test.
- Results measure agreement with synthetic dataset labels, not real-world deployment effectiveness or proof of malicious intent.
- Cases were selected by session; the bootstrap assumes selected sessions are independent. Dependence induced by the synthetic generator is not measured.
- Saved source code hash: `520a077bdbd39635431ccb291208cb2e0bd448e972b601ad44179dfc3a663157`; selected seeds: [17]; fresh plan ID: da2077a7248af3fe.
- Saved reviewer-model setting: `qwen3:4b-instruct-2507-q4_K_M`, temperature 0.1, context 8192, model/tool call caps 9/8 (from the saved run plan, not the current config). A configured model is not evidence of a model call; see the execution-cost table.
- Legacy plan did not pin the Ollama model digest or full runtime dependency identity. A model tag alone does not certify identical model bytes.

### Source completeness verification

{
  "status": "legacy_plan_lacks_exact_selection",
  "verified": "trace checksums, plan context, duplicate jobs and uniform recorded seed panels",
  "limitation": "The legacy fresh run plan retains only a selection ID. Exact selected indices are absent from this supplied plan; completeness of missing whole cases cannot be independently proved from traces alone."
}

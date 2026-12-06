# Report tables (recomputed from saved traces)

These are historical results from the recorded code and model configuration. They do not measure the new v3.3 inference changes. No classifier, rule, prompt or prediction was changed to generate this report.

All saved runs, including failures, remain in the metric denominators. Repeated seeds are repeated observations of the same case; paired intervals resample selected sessions, retaining all cases and seeds within each session (case resampling when one case represents a session). A single seed does not test repeatability.

## 1. System comparison — matched cases

Every system below is scored on the same 800 full-evidence cases. Counts explicitly distinguish runs from distinct cases.

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 800 | 800 | 0.7914 | 0.7931 | 0.786 | 28/388 | 195/262 | 0.718 | 0.282 | 0 |
| telemetry | 800 | 800 | 0.8060 | 0.8042 | 0.801 | 32/388 | 201/262 | 0.726 | 0.274 | 0 |

Coverage is the share of scheduled runs with a substantive benign or malicious diagnosis. `uncertain_needs_more_evidence` is both the abstention output and a scored reference class: correct uncertainty on a reference-uncertain case remains a correct six-class result. Coverage alone is not accuracy.

The fixed threshold baseline, when present, predicts grouped labels only. Its six-class F1 and accuracy are not applicable; it is compared on grouped F1, grouped accuracy, false accusations and attack recall.

A failed run cannot count as a false accusation because it produced no valid decision; any apparent false-accusation reduction must therefore be read alongside failure rate, attack recall and coverage.

### Paired differences versus telemetry

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| arb_no_agents | six_class_accuracy | 800 | -0.0150 | [-0.0275, -0.0025] |
| arb_no_agents | grouped_accuracy | 800 | -0.0100 | [-0.0225, +0.0025] |
| arb_no_agents | false_accusation_rate | 388 | -0.0103 | [-0.0232, -0.0026] |
| arb_no_agents | malicious_recall | 262 | -0.0229 | [-0.0458, +0.0000] |
| arb_no_agents | six_class_macro_f1 | 800 | -0.0147 | [-0.0276, -0.0028] |

Intervals use 2,000 bootstrap resamples of selected sessions, preserving their cases and all seeds. With one case per session this is a case bootstrap. They describe sampling uncertainty for this synthetic selected population, not proof of real-world safety or causal reasoning quality. Macro-F1 is nonlinear; there is no per-case F1 win count.

### Paired differences versus arbitration without agents

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| telemetry | six_class_accuracy | 800 | +0.0150 | [+0.0025, +0.0275] |
| telemetry | grouped_accuracy | 800 | +0.0100 | [-0.0025, +0.0225] |
| telemetry | false_accusation_rate | 388 | +0.0103 | [+0.0026, +0.0232] |
| telemetry | malicious_recall | 262 | +0.0229 | [+0.0000, +0.0458] |
| telemetry | six_class_macro_f1 | 800 | +0.0147 | [+0.0028, +0.0276] |

### Per-split matched results

**case_heldout_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 200 | 200 | 0.5321 | 0.6225 | 0.580 | 19/92 | 38/70 | 0.605 | 0.395 | 0 |
| telemetry | 200 | 200 | 0.5887 | 0.6377 | 0.615 | 19/92 | 39/70 | 0.605 | 0.395 | 0 |

**easy_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 200 | 200 | 0.9238 | 0.9090 | 0.925 | 1/102 | 58/65 | 0.855 | 0.145 | 0 |
| telemetry | 200 | 200 | 0.9247 | 0.9153 | 0.925 | 3/102 | 59/65 | 0.865 | 0.135 | 0 |

**hard_stress_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 200 | 200 | 0.6498 | 0.7220 | 0.685 | 7/91 | 34/60 | 0.555 | 0.445 | 0 |
| telemetry | 200 | 200 | 0.6890 | 0.7483 | 0.710 | 7/91 | 37/60 | 0.570 | 0.430 | 0 |

**medium_test_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 200 | 200 | 0.9527 | 0.9392 | 0.955 | 1/103 | 65/67 | 0.855 | 0.145 | 0 |
| telemetry | 200 | 200 | 0.9534 | 0.9456 | 0.955 | 3/103 | 66/67 | 0.865 | 0.135 | 0 |

## 2. Execution cost (mean per run on the matched cases)

| system | runs | seconds | p95 seconds | model calls | tool calls | input tokens | output tokens | repairs |
|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 800 | 0.01 | 0.05 | 0.0 | 2.2 | 0 | 0 | 0.00 |
| telemetry | 800 | 0.01 | 0.04 | 0.0 | 1.0 | 0 | 0 | 0.00 |

The saved traces record local model API cost as $0. This excludes hardware, electricity, development time and ChatGPT credits. Timings belong to the saved execution environment and include its loading/queueing conditions.

## 3. Per-class precision / recall / F1 and confusion matrix: arb_no_agents

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.680 | 0.810 | 125 |
| honest_link_degradation | 0.692 | 0.648 | 0.669 | 128 |
| honest_congestion_full_queue | 0.978 | 1.000 | 0.989 | 135 |
| malicious_blackhole | 0.974 | 0.918 | 0.945 | 122 |
| malicious_selective_forwarding | 0.681 | 0.564 | 0.617 | 140 |
| uncertain_needs_more_evidence | 0.597 | 0.900 | 0.718 | 150 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 85 | 15 | 0 | 0 | 0 | 25 | 0 |
| link-degr | 0 | 83 | 0 | 0 | 28 | 17 | 0 |
| congestion | 0 | 0 | 135 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 112 | 2 | 8 | 0 |
| selective | 0 | 15 | 3 | 2 | 79 | 41 | 0 |
| uncertain | 0 | 7 | 0 | 1 | 7 | 135 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.744 | 0.853 | 125 |
| honest_link_degradation | 0.727 | 0.625 | 0.672 | 128 |
| honest_congestion_full_queue | 0.985 | 1.000 | 0.993 | 135 |
| malicious_blackhole | 0.975 | 0.951 | 0.963 | 122 |
| malicious_selective_forwarding | 0.664 | 0.579 | 0.618 | 140 |
| uncertain_needs_more_evidence | 0.621 | 0.907 | 0.737 | 150 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 93 | 11 | 0 | 0 | 0 | 21 | 0 |
| link-degr | 0 | 80 | 0 | 0 | 32 | 16 | 0 |
| congestion | 0 | 0 | 135 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 116 | 2 | 4 | 0 |
| selective | 0 | 13 | 2 | 2 | 81 | 42 | 0 |
| uncertain | 0 | 6 | 0 | 1 | 7 | 136 | 0 |

## 4. Agent roles in the historical v3.1/v3.2 workflow

| role | permitted evidence | structured output |
|---|---|---|
| Forwarding specialist | forwarding counters, external delivery reports, RSSI | forwarding_stance (permitted options only) + one-sentence interpretation |
| Network specialist | queue, RSSI, route-change and mobility evidence | benign_explanation (permitted options only) + one-sentence interpretation |
| Evidence auditor | all evidence plus both specialist reviews | issue (none/missing/stale/conflicting/unsupported_cause), verified against the data |
| Coordinator | verified findings, proposal and margin, recheck triggers and development track record | accept or inspect_raw (only when a trigger exists); never chooses the label |
| Arbitration (code) | classifier proposal, verified signals, verified network claim | may only move a proposal to insufficient evidence; records rule, evidence, agent claim |

### Seed stability

| system | distinct cases | cases with multiple successful seeds | identical among those cases | assessment |
|---|---|---|---|---|
| arb_no_agents | 800 | 0 | not tested | not_tested_single_seed |
| telemetry | 800 | 0 | not tested | not_tested_single_seed |

### Recheck effectiveness (recorded before/after proposals)

| system | rechecked runs | distinct rechecked cases | instrumentation | corrected | worsened | unknown outcomes |
|---|---|---|---|---|---|---|
| arb_no_agents | 66/800 | 66 | complete | 7 | 5 | 0 |
| telemetry | 0/800 | 0 | not_used | 0 | 0 | 0 |

Older v2 traces may record a recheck without a before/after outcome event. Those effects are unknown; zero recorded changes is not evidence of zero effect. Subsequent arbitration may also change the final label after a recorded recheck.

### Arbitration rules (post-hoc run counts)

Shared rules describe the same override and must not be added as independent prevented accusations. These are associations within the saved decision path, not counterfactual causal effects.

- arb_no_agents:R3_blackhole_label_without_near_total_loss: {'lost_true_detection': 4, 'lost_true_detection_shared_with_other_rule': 1}
- arb_no_agents:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation': 2, 'lost_true_detection_shared_with_other_rule': 1, 'lost_true_detection': 1}
- arb_no_agents:R6_normal_label_without_normal_forwarding: {'abstained_on_correct_label': 8}

## 5b. Agent commentary screening

No agent-review traces in this cohort.

## 6. Reproducibility and limits

- Saved trace timestamps: 2026-12-03T22:09:08.920324+00:00 to 2026-12-03T22:10:01.436590+00:00.
- Recorded backend(s): telemetry; contexts: c806c73e4f2c921f1e4cac5e76ce0348050423c3805841e54b8ab9c1ab512e20.
- Source traces are checksum-verified by the report command. Original run folders and old summaries remain unchanged.
- Development validation was used during policy design; its metrics are optimistic estimates for that policy. Previously inspected test cases are now exposed and cannot be reused to certify a tuned successor as an untouched test.
- Results measure agreement with synthetic dataset labels, not real-world deployment effectiveness or proof of malicious intent.
- Cases were selected by session; the bootstrap assumes selected sessions are independent. Dependence induced by the synthetic generator is not measured.
- Saved source code hash: `520a077bdbd39635431ccb291208cb2e0bd448e972b601ad44179dfc3a663157`; selected seeds: [17, 42, 73]; fresh plan ID: da2077a7248af3fe.
- Saved reviewer-model setting: `qwen3:4b-instruct-2507-q4_K_M`, temperature 0.1, context 8192, model/tool call caps 9/8 (from the saved run plan, not the current config). A configured model is not evidence of a model call; see the execution-cost table.
- Legacy plan did not pin the Ollama model digest or full runtime dependency identity. A model tag alone does not certify identical model bytes.

### Source completeness verification

{
  "status": "legacy_plan_lacks_exact_selection",
  "verified": "trace checksums, plan context, duplicate jobs and uniform recorded seed panels",
  "limitation": "The legacy fresh run plan retains only a selection ID. Exact selected indices are absent from this supplied plan; completeness of missing whole cases cannot be independently proved from traces alone."
}

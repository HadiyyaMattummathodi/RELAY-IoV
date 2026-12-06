# Report tables (recomputed from saved traces)

These are saved development-revision results from their recorded source snapshot. They are not an untouched test. Deterministic results do not establish live LLM-agent performance, and development gains do not establish generalization.

All saved runs, including failures, remain in the metric denominators. Repeated seeds are repeated observations of the same case; paired intervals resample selected sessions, retaining all cases and seeds within each session (case resampling when one case represents a session). A single seed does not test repeatability.

## 1. System comparison — matched cases

Every system below is scored on the same 1000 full-evidence cases. Counts explicitly distinguish runs from distinct cases.

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed_no_agents | 1000 | 1000 | 0.9514 | 0.9455 | 0.951 | 14/501 | 319/334 | 0.854 | 0.146 | 0 |
| telemetry | 1000 | 1000 | 0.9426 | 0.9366 | 0.942 | 15/501 | 313/334 | 0.856 | 0.144 | 0 |
| telemetry_detail | 1000 | 1000 | 0.9445 | 0.9387 | 0.944 | 20/501 | 320/334 | 0.854 | 0.146 | 0 |
| threshold | 1000 | 1000 | N/A (grouped only) | 0.4792 | N/A | 27/501 | 202/334 | 1.000 | 0.000 | 0 |

Coverage is the share of scheduled runs with a substantive benign or malicious diagnosis. `uncertain_needs_more_evidence` is both the abstention output and a scored reference class: correct uncertainty on a reference-uncertain case remains a correct six-class result. Coverage alone is not accuracy.

The fixed threshold baseline, when present, predicts grouped labels only. Its six-class F1 and accuracy are not applicable; it is compared on grouped F1, grouped accuracy, false accusations and attack recall.

A failed run cannot count as a false accusation because it produced no valid decision; any apparent false-accusation reduction must therefore be read alongside failure rate, attack recall and coverage.

### Paired differences versus telemetry

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| reviewed_no_agents | six_class_accuracy | 1000 | +0.0090 | [+0.0020, +0.0170] |
| reviewed_no_agents | grouped_accuracy | 1000 | +0.0090 | [+0.0020, +0.0170] |
| reviewed_no_agents | false_accusation_rate | 501 | -0.0020 | [-0.0119, +0.0060] |
| reviewed_no_agents | malicious_recall | 334 | +0.0180 | [+0.0060, +0.0329] |
| reviewed_no_agents | six_class_macro_f1 | 1000 | +0.0088 | [+0.0017, +0.0165] |
| telemetry_detail | six_class_accuracy | 1000 | +0.0020 | [-0.0080, +0.0120] |
| telemetry_detail | grouped_accuracy | 1000 | +0.0020 | [-0.0080, +0.0120] |
| telemetry_detail | false_accusation_rate | 501 | +0.0100 | [-0.0040, +0.0240] |
| telemetry_detail | malicious_recall | 334 | +0.0210 | [+0.0030, +0.0389] |
| telemetry_detail | six_class_macro_f1 | 1000 | +0.0019 | [-0.0081, +0.0121] |
| threshold | grouped_accuracy | 1000 | -0.2660 | [-0.2954, -0.2380] |
| threshold | false_accusation_rate | 501 | +0.0240 | [+0.0000, +0.0500] |
| threshold | malicious_recall | 334 | -0.3323 | [-0.3832, -0.2814] |

Intervals use 2,000 bootstrap resamples of selected sessions, preserving their cases and all seeds. With one case per session this is a case bootstrap. They describe sampling uncertainty for this synthetic selected population, not proof of real-world safety or causal reasoning quality. Macro-F1 is nonlinear; there is no per-case F1 win count.

### Paired differences versus the matched v3.3 no-agent control

This is the relevant agent ablation for the reviewed workflow. It shares the new decision policy and available inspection tool; historical arbitration without agents uses a different policy.

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| telemetry | six_class_accuracy | 1000 | -0.0090 | [-0.0170, -0.0020] |
| telemetry | grouped_accuracy | 1000 | -0.0090 | [-0.0170, -0.0020] |
| telemetry | false_accusation_rate | 501 | +0.0020 | [-0.0060, +0.0119] |
| telemetry | malicious_recall | 334 | -0.0180 | [-0.0329, -0.0060] |
| telemetry | six_class_macro_f1 | 1000 | -0.0088 | [-0.0165, -0.0017] |
| telemetry_detail | six_class_accuracy | 1000 | -0.0070 | [-0.0140, +0.0000] |
| telemetry_detail | grouped_accuracy | 1000 | -0.0070 | [-0.0140, +0.0000] |
| telemetry_detail | false_accusation_rate | 501 | +0.0120 | [+0.0040, +0.0220] |
| telemetry_detail | malicious_recall | 334 | +0.0030 | [-0.0060, +0.0150] |
| telemetry_detail | six_class_macro_f1 | 1000 | -0.0069 | [-0.0139, -0.0000] |
| threshold | grouped_accuracy | 1000 | -0.2750 | [-0.3044, -0.2460] |
| threshold | false_accusation_rate | 501 | +0.0259 | [+0.0020, +0.0519] |
| threshold | malicious_recall | 334 | -0.3503 | [-0.4012, -0.2994] |

### Per-split matched results

**medium_validation_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed_no_agents | 1000 | 1000 | 0.9514 | 0.9455 | 0.951 | 14/501 | 319/334 | 0.854 | 0.146 | 0 |
| telemetry | 1000 | 1000 | 0.9426 | 0.9366 | 0.942 | 15/501 | 313/334 | 0.856 | 0.144 | 0 |
| telemetry_detail | 1000 | 1000 | 0.9445 | 0.9387 | 0.944 | 20/501 | 320/334 | 0.854 | 0.146 | 0 |
| threshold | 1000 | 1000 | N/A (grouped only) | 0.4792 | N/A | 27/501 | 202/334 | 1.000 | 0.000 | 0 |

## 2. Execution cost (mean per run on the matched cases)

| system | runs | seconds | p95 seconds | model calls | tool calls | input tokens | output tokens | repairs |
|---|---|---|---|---|---|---|---|---|
| reviewed_no_agents | 1000 | 0.01 | 0.02 | 0.0 | 2.1 | 0 | 0 | 0.00 |
| telemetry | 1000 | 0.01 | 0.02 | 0.0 | 1.0 | 0 | 0 | 0.00 |
| telemetry_detail | 1000 | 0.01 | 0.02 | 0.0 | 1.0 | 0 | 0 | 0.00 |
| threshold | 1000 | 0.00 | 0.00 | 0.0 | 1.0 | 0 | 0 | 0.00 |

The saved traces record local model API cost as $0. This excludes hardware, electricity, development time and ChatGPT credits. Timings belong to the saved execution environment and include its loading/queueing conditions.

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_no_agents

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 178 |
| honest_link_degradation | 0.874 | 0.916 | 0.895 | 167 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 156 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 167 |
| malicious_selective_forwarding | 0.854 | 0.910 | 0.881 | 167 |
| uncertain_needs_more_evidence | 0.993 | 0.879 | 0.932 | 165 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 178 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 153 | 0 | 0 | 14 | 0 | 0 |
| congestion | 0 | 0 | 156 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 167 | 0 | 0 | 0 |
| selective | 0 | 14 | 0 | 0 | 152 | 1 | 0 |
| uncertain | 0 | 8 | 0 | 0 | 12 | 145 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 178 |
| honest_link_degradation | 0.840 | 0.910 | 0.874 | 167 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 156 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 167 |
| malicious_selective_forwarding | 0.839 | 0.874 | 0.856 | 167 |
| uncertain_needs_more_evidence | 0.993 | 0.867 | 0.926 | 165 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 178 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 152 | 0 | 0 | 15 | 0 | 0 |
| congestion | 0 | 0 | 156 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 167 | 0 | 0 | 0 |
| selective | 0 | 20 | 0 | 0 | 146 | 1 | 0 |
| uncertain | 0 | 9 | 0 | 0 | 13 | 143 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry_detail

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 178 |
| honest_link_degradation | 0.869 | 0.874 | 0.872 | 167 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 156 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 167 |
| malicious_selective_forwarding | 0.827 | 0.916 | 0.869 | 167 |
| uncertain_needs_more_evidence | 0.986 | 0.873 | 0.926 | 165 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 178 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 146 | 0 | 0 | 20 | 1 | 0 |
| congestion | 0 | 0 | 156 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 167 | 0 | 0 | 0 |
| selective | 0 | 13 | 0 | 0 | 153 | 1 | 0 |
| uncertain | 0 | 9 | 0 | 0 | 12 | 144 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: threshold

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| benign | 0.652 | 0.946 | 0.772 | 501 |
| malicious | 0.740 | 0.605 | 0.666 | 334 |
| insufficient_evidence | 0.000 | 0.000 | 0.000 | 165 |

| true / predicted | benign | malicious | insufficient_evidence | execution_failed |
|---|---|---|---|---|
| benign | 474 | 27 | 0 | 0 |
| malicious | 132 | 202 | 0 | 0 |
| insufficient_evidence | 121 | 44 | 0 | 0 |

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

## 5. Agent behaviour in `reviewed_no_agents` (matched full-evidence runs)

- Both specialist claim records exist in 0/1000 runs; both accepted in 0 of those runs. Allowed options were constrained by code; acceptance measures compliance, not independent reasoning accuracy.
- Network verdicts: {}.
- Forwarding verdicts: {}.
- Coordinator calls: 0 of 1000 runs; decisions {}.

### Seed stability

| system | distinct cases | cases with multiple successful seeds | identical among those cases | assessment |
|---|---|---|---|---|
| reviewed_no_agents | 1000 | 0 | not tested | not_tested_single_seed |
| telemetry | 1000 | 0 | not tested | not_tested_single_seed |
| telemetry_detail | 1000 | 0 | not tested | not_tested_single_seed |
| threshold | 1000 | 0 | not tested | not_tested_single_seed |

### Recheck effectiveness (recorded before/after proposals)

| system | rechecked runs | distinct rechecked cases | instrumentation | corrected | worsened | unknown outcomes |
|---|---|---|---|---|---|---|
| reviewed_no_agents | 55/1000 | 55 | complete | 12 | 3 | 0 |
| telemetry | 0/1000 | 0 | not_used | 0 | 0 | 0 |
| telemetry_detail | 0/1000 | 0 | not_used | 0 | 0 | 0 |
| threshold | 0/1000 | 0 | not_used | 0 | 0 | 0 |

Older v2 traces may record a recheck without a before/after outcome event. Those effects are unknown; zero recorded changes is not evidence of zero effect. Subsequent arbitration may also change the final label after a recorded recheck.

### Arbitration rules (post-hoc run counts)

Shared rules describe the same override and must not be added as independent prevented accusations. These are associations within the saved decision path, not counterfactual causal effects.

No rule outcomes recorded.

## 5b. Agent commentary screening (keyword heuristic)

0/345 malicious-diagnosis runs contain at least one configured phrase suggesting an alternative to malice. This is an automated screening flag, not an adjudicated contradiction rate or a reasoning score. Negation, quotations and context can produce false positives; read the case text before judging it.

Free text remains unverified commentary, separate from measured facts and structured claim checks. The learned classifier owns the class; reviewers can affect which evidence view is inspected in the development workflow.

## 6. Reproducibility and limits

- Saved trace timestamps: 2026-12-04T14:08:34.835569+00:00 to 2026-12-04T14:15:03.834545+00:00.
- Recorded backend(s): None, telemetry; contexts: 9bcc4dd25020620bdbed73203d2c18475664e1f3304ddb70d0d94a770d3cc638, d2c54627b50d4e81ccc1b2551f0323c2bbfd47c7c21d42c873c96a3677e062b3.
- Source traces are checksum-verified by the report command. Original run folders and old summaries remain unchanged.
- Development validation was used during policy design; its metrics are optimistic estimates for that policy. Previously inspected test cases are now exposed and cannot be reused to certify a tuned successor as an untouched test.
- Results measure agreement with synthetic dataset labels, not real-world deployment effectiveness or proof of malicious intent.
- Cases were selected by session; the bootstrap assumes selected sessions are independent. Dependence induced by the synthetic generator is not measured.
- Run plan not supplied; current project config is deliberately not substituted for missing historical provenance.

## Source components

The classifier workflows and fixed threshold were recorded separately on the identical 1,000 development cases. Threshold 0.28 was loaded unchanged; no retuning or held-out cases.

- reports/v3_3_development/cpu_1000; code 4d48e428b596f7aa84cc746163638e2bcc3d06a27444537cd61db95523619132
- reports/v3_3_development/threshold_1000; code c7c97a38c9dc265983c5f25098f89499522e38119fbde3b89a739975e5bc568e

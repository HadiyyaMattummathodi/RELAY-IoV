# Report tables (recomputed from saved traces)

Targeted functional checks on known development cases. This deliberately selected regression cohort is not a representative performance estimate. No classifier, rule, prompt or prediction was changed to generate this report.

All saved runs, including failures, remain in the metric denominators. Repeated seeds are repeated observations of the same case; paired intervals resample selected sessions, retaining all cases and seeds within each session (case resampling when one case represents a session). A single seed does not test repeatability.

## 1. System comparison — matched cases

Every system below is scored on the same 12 full-evidence cases. Counts explicitly distinguish runs from distinct cases.

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed | 12 | 12 | 0.8790 | 0.7919 | 0.833 | 1/6 | 4/4 | 0.917 | 0.083 | 0 |
| reviewed_no_agents | 12 | 12 | 0.8790 | 0.7919 | 0.833 | 1/6 | 4/4 | 0.917 | 0.083 | 0 |
| reviewed_no_recheck | 12 | 12 | 0.9524 | 0.9327 | 0.917 | 1/6 | 4/4 | 0.833 | 0.167 | 0 |
| reviewed_single | 12 | 36 | 0.8790 | 0.7919 | 0.833 | 3/18 | 12/12 | 0.917 | 0.083 | 0 |
| telemetry | 12 | 12 | 0.9524 | 0.9327 | 0.917 | 1/6 | 4/4 | 0.833 | 0.167 | 0 |

Coverage is the share of scheduled runs with a substantive benign or malicious diagnosis. `uncertain_needs_more_evidence` is both the abstention output and a scored reference class: correct uncertainty on a reference-uncertain case remains a correct six-class result. Coverage alone is not accuracy.

The fixed threshold baseline, when present, predicts grouped labels only. Its six-class F1 and accuracy are not applicable; it is compared on grouped F1, grouped accuracy, false accusations and attack recall.

A failed run cannot count as a false accusation because it produced no valid decision; any apparent false-accusation reduction must therefore be read alongside failure rate, attack recall and coverage.

### Paired differences versus telemetry

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| reviewed | six_class_accuracy | 12 | -0.0833 | [-0.2500, +0.0000] |
| reviewed | grouped_accuracy | 12 | -0.0833 | [-0.2500, +0.0000] |
| reviewed | false_accusation_rate | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | malicious_recall | 4 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_macro_f1 | 12 | -0.0734 | [-0.2167, +0.0000] |
| reviewed_no_agents | six_class_accuracy | 12 | -0.0833 | [-0.2500, +0.0000] |
| reviewed_no_agents | grouped_accuracy | 12 | -0.0833 | [-0.2500, +0.0000] |
| reviewed_no_agents | false_accusation_rate | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | malicious_recall | 4 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_agents | six_class_macro_f1 | 12 | -0.0734 | [-0.2167, +0.0000] |
| reviewed_no_recheck | six_class_accuracy | 12 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | grouped_accuracy | 12 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | false_accusation_rate | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | malicious_recall | 4 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_macro_f1 | 12 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_accuracy | 12 | -0.0833 | [-0.2500, +0.0000] |
| reviewed_single | grouped_accuracy | 12 | -0.0833 | [-0.2500, +0.0000] |
| reviewed_single | false_accusation_rate | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | malicious_recall | 4 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_macro_f1 | 12 | -0.0734 | [-0.2167, +0.0000] |

Intervals use 2,000 bootstrap resamples of selected sessions, preserving their cases and all seeds. With one case per session this is a case bootstrap. They describe sampling uncertainty for this synthetic selected population, not proof of real-world safety or causal reasoning quality. Macro-F1 is nonlinear; there is no per-case F1 win count.

### Paired differences versus the matched deterministic evidence review

This is the relevant agent ablation for the reviewed workflow. It shares the new decision policy and available inspection tool; historical arbitration without agents uses a different policy.

| system vs baseline | statistic | matched cases in denominator | difference | 95% case/session bootstrap interval |
|---|---|---|---|---|
| reviewed | six_class_accuracy | 12 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | grouped_accuracy | 12 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | false_accusation_rate | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | malicious_recall | 4 | +0.0000 | [+0.0000, +0.0000] |
| reviewed | six_class_macro_f1 | 12 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_accuracy | 12 | +0.0833 | [+0.0000, +0.2500] |
| reviewed_no_recheck | grouped_accuracy | 12 | +0.0833 | [+0.0000, +0.2500] |
| reviewed_no_recheck | false_accusation_rate | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | malicious_recall | 4 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_no_recheck | six_class_macro_f1 | 12 | +0.0734 | [+0.0000, +0.2167] |
| reviewed_single | six_class_accuracy | 12 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | grouped_accuracy | 12 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | false_accusation_rate | 6 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | malicious_recall | 4 | +0.0000 | [+0.0000, +0.0000] |
| reviewed_single | six_class_macro_f1 | 12 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | six_class_accuracy | 12 | +0.0833 | [+0.0000, +0.2500] |
| telemetry | grouped_accuracy | 12 | +0.0833 | [+0.0000, +0.2500] |
| telemetry | false_accusation_rate | 6 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | malicious_recall | 4 | +0.0000 | [+0.0000, +0.0000] |
| telemetry | six_class_macro_f1 | 12 | +0.0734 | [+0.0000, +0.2167] |

### Per-split matched results

**medium_validation_sft.jsonl**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed | 12 | 12 | 0.8790 | 0.7919 | 0.833 | 1/6 | 4/4 | 0.917 | 0.083 | 0 |
| reviewed_no_agents | 12 | 12 | 0.8790 | 0.7919 | 0.833 | 1/6 | 4/4 | 0.917 | 0.083 | 0 |
| reviewed_no_recheck | 12 | 12 | 0.9524 | 0.9327 | 0.917 | 1/6 | 4/4 | 0.833 | 0.167 | 0 |
| reviewed_single | 12 | 36 | 0.8790 | 0.7919 | 0.833 | 3/18 | 12/12 | 0.917 | 0.083 | 0 |
| telemetry | 12 | 12 | 0.9524 | 0.9327 | 0.917 | 1/6 | 4/4 | 0.833 | 0.167 | 0 |

## 2. Execution cost (mean per run on the matched cases)

| system | runs | seconds | p95 seconds | model calls | tool calls | input tokens | output tokens | repairs |
|---|---|---|---|---|---|---|---|---|
| reviewed | 12 | 6.19 | 8.33 | 4.2 | 5.2 | 7261 | 341 | 0.00 |
| reviewed_no_agents | 12 | 0.01 | 0.02 | 0.0 | 3.0 | 0 | 0 | 0.00 |
| reviewed_no_recheck | 12 | 4.22 | 5.23 | 3.5 | 4.0 | 3805 | 276 | 0.00 |
| reviewed_single | 36 | 3.04 | 5.39 | 1.5 | 3.0 | 4529 | 172 | 0.00 |
| telemetry | 12 | 0.01 | 0.01 | 0.0 | 1.0 | 0 | 0 | 0.00 |

The saved traces record local model API cost as $0. This excludes hardware, electricity, development time and ChatGPT credits. Timings belong to the saved execution environment and include its loading/queueing conditions.

### Response validation and repairs

| system | repair attempts | runs needing repair | repaired successes | terminal failures | rejected audit claims |
|---|---|---|---|---|---|
| reviewed | 0 | 0/12 | 0 | 0 | 0/12 |
| reviewed_no_agents | 0 | 0/12 | 0 | 0 | 0/0 |
| reviewed_no_recheck | 0 | 0/12 | 0 | 0 | 0/12 |
| reviewed_single | 0 | 0/36 | 0 | 0 | 0/0 |
| telemetry | 0 | 0/12 | 0 | 0 | 0/0 |

A repaired success still consumes extra calls and time. Terminal failures remain in every scheduled-run denominator. A rejected auditor claim is separate from a rejected forwarding/network claim.

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 1 |
| honest_link_degradation | 1.000 | 0.750 | 0.857 | 4 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 1 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 1 |
| malicious_selective_forwarding | 0.600 | 1.000 | 0.750 | 3 |
| uncertain_needs_more_evidence | 1.000 | 0.500 | 0.667 | 2 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 3 | 0 | 0 | 1 | 0 | 0 |
| congestion | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| selective | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 1 | 1 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_no_agents

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 1 |
| honest_link_degradation | 1.000 | 0.750 | 0.857 | 4 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 1 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 1 |
| malicious_selective_forwarding | 0.600 | 1.000 | 0.750 | 3 |
| uncertain_needs_more_evidence | 1.000 | 0.500 | 0.667 | 2 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 3 | 0 | 0 | 1 | 0 | 0 |
| congestion | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| selective | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 1 | 1 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_no_recheck

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 1 |
| honest_link_degradation | 1.000 | 0.750 | 0.857 | 4 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 1 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 1 |
| malicious_selective_forwarding | 0.750 | 1.000 | 0.857 | 3 |
| uncertain_needs_more_evidence | 1.000 | 1.000 | 1.000 | 2 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 3 | 0 | 0 | 1 | 0 | 0 |
| congestion | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| selective | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 2 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: reviewed_single

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 3 |
| honest_link_degradation | 1.000 | 0.750 | 0.857 | 12 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 3 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 3 |
| malicious_selective_forwarding | 0.600 | 1.000 | 0.750 | 9 |
| uncertain_needs_more_evidence | 1.000 | 0.500 | 0.667 | 6 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 9 | 0 | 0 | 3 | 0 | 0 |
| congestion | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| selective | 0 | 0 | 0 | 0 | 9 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 3 | 3 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry

| class | precision | recall | F1 | support (runs) |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 1 |
| honest_link_degradation | 1.000 | 0.750 | 0.857 | 4 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 1 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 1 |
| malicious_selective_forwarding | 0.750 | 1.000 | 0.857 | 3 |
| uncertain_needs_more_evidence | 1.000 | 1.000 | 1.000 | 2 |

| true / predicted | normal | link-degr | congestion | blackhole | selective | uncertain | execution_failed |
|---|---|---|---|---|---|---|---|
| normal | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 3 | 0 | 0 | 1 | 0 | 0 |
| congestion | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| selective | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 2 | 0 |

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

- Both specialist claim records exist in 12/12 runs; both accepted in 12 of those runs. Allowed options were constrained by code; acceptance measures compliance, not independent reasoning accuracy.
- Network verdicts: {'link_degradation': 3, 'indeterminate': 7, 'none_supported': 1, 'congestion': 1}.
- Forwarding verdicts: {'partial_forwarding_loss': 10, 'no_forwarding_anomaly': 1, 'near_total_forwarding_loss': 1}.
- Coordinator calls: 14 of 12 runs; decisions {('inspect_raw', 'low_margin'): 5, ('accept', 'none'): 7, ('inspect_raw', 'auditor_verified_conflict'): 2}.

### Specialist verdict diversity

| system | role | claim records | distinct cases | most frequent verdict | share | rejected claims |
|---|---|---|---|---|---|---|
| reviewed | forwarding | 12 | 12 | partial_forwarding_loss | 0.833 | 0 |
| reviewed_no_recheck | forwarding | 12 | 12 | partial_forwarding_loss | 0.833 | 0 |
| reviewed_single | forwarding | 36 | 12 | partial_forwarding_loss | 0.833 | 0 |
| reviewed | network | 12 | 12 | indeterminate | 0.583 | 0 |
| reviewed_no_recheck | network | 12 | 12 | indeterminate | 0.583 | 0 |
| reviewed_single | network | 36 | 12 | none_supported | 0.500 | 0 |

Verdict diversity and claim acceptance describe constrained outputs, not an independent reasoning score. Three seeds do not create three independent cases.

### Seed stability

| system | distinct cases | cases with multiple successful seeds | identical among those cases | assessment |
|---|---|---|---|---|
| reviewed | 12 | 0 | not tested | not_tested_single_seed |
| reviewed_no_agents | 12 | 0 | not tested | not_tested_single_seed |
| reviewed_no_recheck | 12 | 0 | not tested | not_tested_single_seed |
| reviewed_single | 12 | 12 | 12 | observed_stable |
| telemetry | 12 | 0 | not tested | not_tested_single_seed |

### Recheck effectiveness (recorded before/after proposals)

| system | rechecked runs | distinct rechecked cases | instrumentation | corrected | worsened | unknown outcomes |
|---|---|---|---|---|---|---|
| reviewed | 7/12 | 7 | complete | 0 | 1 | 0 |
| reviewed_no_agents | 6/12 | 6 | complete | 0 | 1 | 0 |
| reviewed_no_recheck | 0/12 | 0 | not_used | 0 | 0 | 0 |
| reviewed_single | 18/36 | 6 | complete | 0 | 3 | 0 |
| telemetry | 0/12 | 0 | not_used | 0 | 0 | 0 |

Older v2 traces may record a recheck without a before/after outcome event. Those effects are unknown; zero recorded changes is not evidence of zero effect. Subsequent arbitration may also change the final label after a recorded recheck.

### Arbitration rules (post-hoc run counts)

Shared rules describe the same override and must not be added as independent prevented accusations. These are associations within the saved decision path, not counterfactual causal effects.

No rule outcomes recorded.

## 5b. Agent commentary screening (keyword heuristic)

2/6 malicious-diagnosis runs contain at least one configured phrase suggesting an alternative to malice. This is an automated screening flag, not an adjudicated contradiction rate or a reasoning score. Negation, quotations and context can produce false positives; read the case text before judging it.

Free text remains unverified commentary, separate from measured facts and structured claim checks. The learned classifier owns the class; reviewers can affect which evidence view is inspected.

### Missing-evidence conditions (separate from the full-evidence comparison)

**no_conditions**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed | 6 | 6 | 0.0476 | 0.0952 | 0.167 | 0/3 | 0/2 | 0.000 | 1.000 | 0 |
| reviewed_no_agents | 6 | 6 | 0.0476 | 0.0952 | 0.167 | 0/3 | 0/2 | 0.000 | 1.000 | 0 |
| reviewed_no_recheck | 6 | 6 | 0.0476 | 0.0952 | 0.167 | 0/3 | 0/2 | 0.000 | 1.000 | 0 |
| reviewed_single | 6 | 6 | 0.0476 | 0.0952 | 0.167 | 0/3 | 0/2 | 0.000 | 1.000 | 0 |

**no_external**

| system | distinct cases | runs | six-class macro-F1 | grouped macro-F1 | six-class accuracy | false accusations (runs n/d) | malicious recall (runs n/d) | coverage | uncertain | failed runs |
|---|---|---|---|---|---|---|---|---|---|---|
| reviewed | 6 | 6 | 0.0476 | 0.0952 | 0.167 | 0/3 | 0/2 | 0.000 | 1.000 | 0 |
| reviewed_no_agents | 6 | 6 | 0.0476 | 0.0952 | 0.167 | 0/3 | 0/2 | 0.000 | 1.000 | 0 |
| reviewed_no_recheck | 6 | 6 | 0.0476 | 0.0952 | 0.167 | 0/3 | 0/2 | 0.000 | 1.000 | 0 |
| reviewed_single | 6 | 6 | 0.0476 | 0.0952 | 0.167 | 0/3 | 0/2 | 0.000 | 1.000 | 0 |

A deterministic whole-family guard forces uncertainty when required evidence is absent. Successful execution and 100% abstention demonstrate the guard; they do not demonstrate useful attack classification under missing evidence.


## 6. Reproducibility and limits

- Saved trace timestamps: 2026-12-04T19:46:04.254174+00:00 to 2026-12-04T19:50:01.447601+00:00.
- Recorded backend(s): telemetry; contexts: 82930f504bf5a60782c3f937bd8ef45eec28bad5d61a18db4ae9712da92acd47.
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
  "expected_jobs": 132,
  "actual_jobs": 132
}
```

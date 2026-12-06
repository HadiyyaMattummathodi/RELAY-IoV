# Report tables (generated from saved traces)

Unit of analysis: distinct case (first seed). Diagnoses were identical across seeds in every system, so extra seeds only vary LLM wording; cost columns average over all runs.

## 1. System comparison

| system | cases | macro-F1 | false accusations (n/d) | malicious recall (n/d) | coverage | insufficient-evidence | accuracy on decided cases | failed |
|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 120 | 0.9506 | 2/60 | 38/40 | 0.850 | 0.150 | 0.941 (n=102) | 0 |
| arb_no_recheck | 120 | 0.9502 | 1/60 | 38/40 | 0.842 | 0.158 | 0.950 (n=101) | 0 |
| arb_single | 120 | 0.9502 | 1/60 | 38/40 | 0.842 | 0.158 | 0.950 (n=101) | 0 |
| arbitrated | 120 | 0.9502 | 1/60 | 38/40 | 0.842 | 0.158 | 0.950 (n=101) | 0 |
| collaborative | 120 | 0.9183 | 4/60 | 37/40 | 0.858 | 0.142 | 0.903 (n=103) | 0 |
| single | 120 | 0.9183 | 4/60 | 37/40 | 0.858 | 0.142 | 0.903 (n=103) | 0 |
| telemetry | 120 | 0.9506 | 2/60 | 38/40 | 0.850 | 0.150 | 0.941 (n=102) | 0 |

Insufficient evidence is a scored class (reference class `uncertain_needs_more_evidence`); coverage = share of cases receiving a benign or malicious diagnosis.

## 2. Execution cost (mean per run)

| system | runs | seconds | model calls | tool calls | input tokens | output tokens | repairs | API cost |
|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 120 | 0.01 | 0.0 | 2.1 | 0 | 0 | 0.00 | $0 (local model) |
| arb_no_recheck | 360 | 3.63 | 3.0 | 4.0 | 3198 | 237 | 0.00 | $0 (local model) |
| arb_single | 360 | 1.61 | 1.0 | 4.1 | 1491 | 102 | 0.00 | $0 (local model) |
| arbitrated | 360 | 3.82 | 3.0 | 4.0 | 3198 | 238 | 0.00 | $0 (local model) |
| collaborative | 360 | 12.26 | 6.0 | 5.0 | 11156 | 684 | 0.00 | $0 (local model) |
| single | 360 | 3.91 | 1.9 | 4.7 | 4033 | 220 | 0.00 | $0 (local model) |
| telemetry | 120 | 0.01 | 0.0 | 1.0 | 0 | 0 | 0.00 | $0 (local model) |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 20 |
| honest_link_degradation | 0.857 | 0.900 | 0.878 | 20 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 20 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 20 |
| malicious_selective_forwarding | 0.857 | 0.900 | 0.878 | 20 |
| uncertain_needs_more_evidence | 1.000 | 0.900 | 0.947 | 20 |

| true \ predicted | normal | link-degr | congestion | blackhole | selective | uncertain | failed |
|---|---|---|---|---|---|---|---|
| normal | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 18 | 0 | 0 | 2 | 0 | 0 |
| congestion | 0 | 0 | 20 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 20 | 0 | 0 | 0 |
| selective | 0 | 2 | 0 | 0 | 18 | 0 | 0 |
| uncertain | 0 | 1 | 0 | 0 | 1 | 18 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: arbitrated

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 20 |
| honest_link_degradation | 0.857 | 0.900 | 0.878 | 20 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 20 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 20 |
| malicious_selective_forwarding | 0.900 | 0.900 | 0.900 | 20 |
| uncertain_needs_more_evidence | 0.947 | 0.900 | 0.923 | 20 |

| true \ predicted | normal | link-degr | congestion | blackhole | selective | uncertain | failed |
|---|---|---|---|---|---|---|---|
| normal | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 18 | 0 | 0 | 1 | 1 | 0 |
| congestion | 0 | 0 | 20 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 20 | 0 | 0 | 0 |
| selective | 0 | 2 | 0 | 0 | 18 | 0 | 0 |
| uncertain | 0 | 1 | 0 | 0 | 1 | 18 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: arb_single

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| honest_normal | 1.000 | 1.000 | 1.000 | 20 |
| honest_link_degradation | 0.857 | 0.900 | 0.878 | 20 |
| honest_congestion_full_queue | 1.000 | 1.000 | 1.000 | 20 |
| malicious_blackhole | 1.000 | 1.000 | 1.000 | 20 |
| malicious_selective_forwarding | 0.900 | 0.900 | 0.900 | 20 |
| uncertain_needs_more_evidence | 0.947 | 0.900 | 0.923 | 20 |

| true \ predicted | normal | link-degr | congestion | blackhole | selective | uncertain | failed |
|---|---|---|---|---|---|---|---|
| normal | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| link-degr | 0 | 18 | 0 | 0 | 1 | 1 | 0 |
| congestion | 0 | 0 | 20 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 20 | 0 | 0 | 0 |
| selective | 0 | 2 | 0 | 0 | 18 | 0 | 0 |
| uncertain | 0 | 1 | 0 | 0 | 1 | 18 | 0 |

## 4. Agent roles, evidence access and outputs

| role | permitted evidence | structured output |
|---|---|---|
| Forwarding specialist | forwarding counters, external delivery reports, RSSI | forwarding_stance (permitted options only) + one-sentence interpretation |
| Network specialist | queue, RSSI, route-change and mobility evidence | benign_explanation (permitted options only) + one-sentence interpretation |
| Evidence auditor | all evidence plus both specialist reviews | issue (none/missing/stale/conflicting/unsupported_cause), verified against the data |
| Coordinator | verified findings, proposal and margin, recheck triggers and development track record | accept or inspect_raw (only when a trigger exists); never chooses the label |
| Arbitration (code) | classifier proposal, verified signals, verified network claim | may only move a proposal to insufficient evidence; records rule, evidence, agent claim |

## 5. Agent behaviour in `arbitrated` (all runs)

- Specialist claims accepted by the evidence check: 360/360 runs (by construction the schema offers only permitted options, so 100% acceptance measures compliance, not insight).
- Network specialist verdicts: {'none_supported': 162, 'indeterminate': 60, 'link_degradation': 75, 'congestion': 63}
- Forwarding specialist verdicts: {'partial_forwarding_loss': 234, 'near_total_forwarding_loss': 63, 'no_forwarding_anomaly': 63}
- Auditor issues (claimed, supported by data): {('none', True): 352, ('missing', False): 2, ('conflicting', False): 5, ('none', False): 1}
- Coordinator calls: 15 of 360 runs; decisions {('accept', 'none'): 15}
- Runs flagged agent_disagreement: 3/360; failed runs: 0

## 5b. Agent commentary versus the final decision (keyword heuristic, report-time only)

- Of 120 `arbitrated` runs ending in a malicious diagnosis, 78 (65%) carry commentary that argues against malice (phrases: 'not malicious', 'no malicious', 'ruling out malicious', 'rather than malicious', 'no evidence of malicious', 'not indicative of malicious', 'no evidence of congestion or malicious', 'not malicious activity').
- This does not change any label (the classifier owns it and arbitration can only abstain). It measures explanation quality: the 4B agents often over-read weak RSSI or partial loss as benign. Report it as a limitation; the decision record keeps measured facts and verified claims separate from this commentary.

## 6. Reproducibility

- Model: `qwen3:4b-instruct-2507-q4_K_M` (Ollama), temperature 0.1, context 8192, max output tokens 600, seeds [17, 42, 73], call budget 9 model / 8 tool.
- Diagnostic backend: "telemetry"; run contexts: 1; every trace carries a SHA-256 checksum.
- Prompts and schemas: `relay/contracts_v3.py`; thresholds and their provenance: `relay/checks.py`; arbitration rules: `relay/arbitration.py`.
- Reproduce: `python -m relay check`, then `python -m relay revalidate --per-class 20 --tag <name>`, then `python -m relay v3report --folder runs/revised_validation_<name>`.
# Report tables (generated from saved traces)

Unit of analysis: distinct case (first seed). Diagnoses were identical across seeds in every system, so extra seeds only vary LLM wording; cost columns average over all runs.

## 1. System comparison

| system | cases | macro-F1 | false accusations (n/d) | malicious recall (n/d) | coverage | insufficient-evidence | accuracy on decided cases | failed |
|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 800 | 0.7914 | 28/388 | 195/262 | 0.718 | 0.282 | 0.894 (n=574) | 0 |
| arb_no_recheck | 200 | 0.7477 | 7/95 | 46/64 | 0.670 | 0.330 | 0.888 (n=134) | 0 |
| arb_single | 200 | 0.7587 | 8/95 | 47/64 | 0.685 | 0.315 | 0.883 (n=137) | 0 |
| arbitrated | 200 | 0.7477 | 7/95 | 46/64 | 0.670 | 0.330 | 0.888 (n=134) | 0 |
| collaborative | 200 | 0.7956 | 8/95 | 53/64 | 0.725 | 0.275 | 0.897 (n=145) | 0 |
| single | 200 | 0.8009 | 8/95 | 53/64 | 0.725 | 0.275 | 0.897 (n=145) | 0 |
| telemetry | 800 | 0.8060 | 32/388 | 201/262 | 0.726 | 0.274 | 0.895 (n=581) | 0 |

Insufficient evidence is a scored class (reference class `uncertain_needs_more_evidence`); coverage = share of cases receiving a benign or malicious diagnosis.

## 2. Execution cost (mean per run)

| system | runs | seconds | model calls | tool calls | input tokens | output tokens | repairs | API cost |
|---|---|---|---|---|---|---|---|---|
| arb_no_agents | 800 | 0.01 | 0.0 | 2.2 | 0 | 0 | 0.00 | $0 (local model) |
| arb_no_recheck | 200 | 3.78 | 3.1 | 4.0 | 3266 | 247 | 0.00 | $0 (local model) |
| arb_single | 200 | 1.84 | 1.0 | 4.1 | 1502 | 103 | 0.01 | $0 (local model) |
| arbitrated | 200 | 4.19 | 3.1 | 4.0 | 3266 | 245 | 0.00 | $0 (local model) |
| collaborative | 200 | 12.62 | 6.0 | 5.0 | 11149 | 681 | 0.00 | $0 (local model) |
| single | 200 | 4.15 | 1.9 | 4.8 | 4255 | 228 | 0.00 | $0 (local model) |
| telemetry | 800 | 0.01 | 0.0 | 1.0 | 0 | 0 | 0.00 | $0 (local model) |

## 3. Per-class precision / recall / F1 and confusion matrix: telemetry

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.744 | 0.853 | 125 |
| honest_link_degradation | 0.727 | 0.625 | 0.672 | 128 |
| honest_congestion_full_queue | 0.985 | 1.000 | 0.993 | 135 |
| malicious_blackhole | 0.975 | 0.951 | 0.963 | 122 |
| malicious_selective_forwarding | 0.664 | 0.579 | 0.618 | 140 |
| uncertain_needs_more_evidence | 0.621 | 0.907 | 0.737 | 150 |

| true \ predicted | normal | link-degr | congestion | blackhole | selective | uncertain | failed |
|---|---|---|---|---|---|---|---|
| normal | 93 | 11 | 0 | 0 | 0 | 21 | 0 |
| link-degr | 0 | 80 | 0 | 0 | 32 | 16 | 0 |
| congestion | 0 | 0 | 135 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 116 | 2 | 4 | 0 |
| selective | 0 | 13 | 2 | 2 | 81 | 42 | 0 |
| uncertain | 0 | 6 | 0 | 1 | 7 | 136 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: arbitrated

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.605 | 0.754 | 38 |
| honest_link_degradation | 0.609 | 0.560 | 0.583 | 25 |
| honest_congestion_full_queue | 0.970 | 1.000 | 0.985 | 32 |
| malicious_blackhole | 1.000 | 0.912 | 0.954 | 34 |
| malicious_selective_forwarding | 0.583 | 0.467 | 0.519 | 30 |
| uncertain_needs_more_evidence | 0.561 | 0.902 | 0.692 | 41 |

| true \ predicted | normal | link-degr | congestion | blackhole | selective | uncertain | failed |
|---|---|---|---|---|---|---|---|
| normal | 23 | 4 | 0 | 0 | 0 | 11 | 0 |
| link-degr | 0 | 14 | 0 | 0 | 7 | 4 | 0 |
| congestion | 0 | 0 | 32 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 31 | 1 | 2 | 0 |
| selective | 0 | 3 | 1 | 0 | 14 | 12 | 0 |
| uncertain | 0 | 2 | 0 | 0 | 2 | 37 | 0 |

## 3. Per-class precision / recall / F1 and confusion matrix: arb_single

| class | precision | recall | F1 | support |
|---|---|---|---|---|
| honest_normal | 1.000 | 0.605 | 0.754 | 38 |
| honest_link_degradation | 0.625 | 0.600 | 0.612 | 25 |
| honest_congestion_full_queue | 0.970 | 1.000 | 0.985 | 32 |
| malicious_blackhole | 1.000 | 0.912 | 0.954 | 34 |
| malicious_selective_forwarding | 0.577 | 0.500 | 0.536 | 30 |
| uncertain_needs_more_evidence | 0.587 | 0.902 | 0.712 | 41 |

| true \ predicted | normal | link-degr | congestion | blackhole | selective | uncertain | failed |
|---|---|---|---|---|---|---|---|
| normal | 23 | 4 | 0 | 0 | 0 | 11 | 0 |
| link-degr | 0 | 15 | 0 | 0 | 8 | 2 | 0 |
| congestion | 0 | 0 | 32 | 0 | 0 | 0 | 0 |
| blackhole | 0 | 0 | 0 | 31 | 1 | 2 | 0 |
| selective | 0 | 3 | 1 | 0 | 15 | 11 | 0 |
| uncertain | 0 | 2 | 0 | 0 | 2 | 37 | 0 |

## 4. Agent roles, evidence access and outputs

| role | permitted evidence | structured output |
|---|---|---|
| Forwarding specialist | forwarding counters, external delivery reports, RSSI | forwarding_stance (permitted options only) + one-sentence interpretation |
| Network specialist | queue, RSSI, route-change and mobility evidence | benign_explanation (permitted options only) + one-sentence interpretation |
| Evidence auditor | all evidence plus both specialist reviews | issue (none/missing/stale/conflicting/unsupported_cause), verified against the data |
| Coordinator | verified findings, proposal and margin, recheck triggers and development track record | accept or inspect_raw (only when a trigger exists); never chooses the label |
| Arbitration (code) | classifier proposal, verified signals, verified network claim | may only move a proposal to insufficient evidence; records rule, evidence, agent claim |

## 5. Agent behaviour in `arbitrated` (all runs)

- Specialist claims accepted by the evidence check: 600/600 runs (by construction the schema offers only permitted options, so 100% acceptance measures compliance, not insight).
- Network specialist verdicts: {'link_degradation': 83, 'congestion': 70, 'none_supported': 163, 'indeterminate': 284}
- Forwarding specialist verdicts: {'partial_forwarding_loss': 387, 'no_forwarding_anomaly': 105, 'near_total_forwarding_loss': 108}
- Auditor issues (claimed, supported by data): {('none', True): 590, ('none', False): 4, ('conflicting', False): 4, ('missing', False): 1, ('conflicting', True): 1}
- Coordinator calls: 110 of 600 runs; decisions {('accept', 'none'): 110}
- Runs flagged agent_disagreement: 27/600; failed runs: 0

## 5b. Agent commentary versus the final decision (keyword heuristic, report-time only)

- Of 55 `arbitrated` runs ending in a malicious diagnosis, 27 (49%) carry commentary that argues against malice (phrases: 'not malicious', 'no malicious', 'ruling out malicious', 'rather than malicious', 'no evidence of malicious', 'not indicative of malicious', 'no evidence of congestion or malicious', 'not malicious activity').
- This does not change any label (the classifier owns it and arbitration can only abstain). It measures explanation quality: the 4B agents often over-read weak RSSI or partial loss as benign. Report it as a limitation; the decision record keeps measured facts and verified claims separate from this commentary.

## 6. Reproducibility

- Model: `qwen3:4b-instruct-2507-q4_K_M` (Ollama), temperature 0.1, context 8192, max output tokens 600, seeds [17, 42, 73], call budget 9 model / 8 tool.
- Diagnostic backend: "telemetry"; run contexts: 1; every trace carries a SHA-256 checksum.
- Prompts and schemas: `relay/contracts_v3.py`; thresholds and their provenance: `relay/checks.py`; arbitration rules: `relay/arbitration.py`.
- Reproduce: `python -m relay check`, then `python -m relay revalidate --per-class 20 --tag <name>`, then `python -m relay v3report --folder runs/revised_validation_<name>`.
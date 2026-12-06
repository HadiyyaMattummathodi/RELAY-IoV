# Case studies (generated from saved traces)

Primary illustrative system: `reviewed`. Each case is an actual saved trace. Measurements come from tool output; ground truth is shown only to score the result. The lowest recorded seed selects an illustration, not an aggregate performance estimate.

Targeted functional checks on known development cases. This deliberately selected regression cohort is not a representative performance estimate.

The illustrated sections represent **6 distinct cases**. Any reused case is identified explicitly below.

## Case 1 — correct malicious diagnosis (blackhole)

Case `MEDIUM_06152` (ground truth, used for scoring only: **malicious_blackhole**).

System `reviewed`; source `medium_validation_sft.jsonl` index 110, seed 42; trace SHA-256 `2d0b7e60eeca3960331fc2ed1bbc8e578c38b75b4c4e7ceed3fc0897fb07be9f`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.08876 | near_total_loss |
| External delivery ratio | 0.06701 | consistent |
| Mean queue occupancy (%) | 63.43 | no congestion signature |
| Queue-drop (%) | 36.34 |  |
| Mean local RSSI (dBm) | -71.43 | adequate |

**Selected classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (accepted by its evidence check); network = indeterminate (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_blackhole — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_blackhole. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio is 0.088757, indicating near-total loss of forwarding activity as per the rule defining values ≤0.15 as near-total loss.
- Queue occupancy is below 75% and queue-drop is below 50%, so congestion signature is not met. Local RSSI is above -75 dBm, indicating adequate signal strength. No route changes observed. No flags indicate outdated reports. No evidence supports congestion or link degradation under benign conditions.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_blackhole; reviewed_no_recheck: malicious_blackhole; reviewed_single: malicious_blackhole; telemetry: malicious_blackhole

**Limitation / interpretation:** Near-total observed loss is a descriptive feature. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 1b — correct malicious diagnosis (selective forwarding)

_No matching case exists in this run._

## Case 2 — benign case correctly not accused (congestion)

Case `MEDIUM_01571` (ground truth, used for scoring only: **honest_congestion_full_queue**).

System `reviewed`; source `medium_validation_sft.jsonl` index 439, seed 42; trace SHA-256 `b1606335baa5e18bd728e98031c031ea724271944669eb08680d36c5d3ac72ae`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.3432 | partial_loss |
| External delivery ratio | 0.3575 | consistent |
| Mean queue occupancy (%) | 94.72 | congestion signature present |
| Queue-drop (%) | 84.79 |  |
| Mean local RSSI (dBm) | -52.28 | adequate |

**Selected classifier proposal:** honest_congestion_full_queue (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = congestion (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** honest_congestion_full_queue — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed honest_congestion_full_queue. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.343 is below 0.85 but above 0.15, indicating partial loss of forwarding activity as per the defined rule.
- High queue occupancy and significant queue drops indicate network congestion, consistent with a benign explanation such as heavy traffic or high data demand, supported by mean queue occupancy and drop values exceeding thresholds.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: honest_congestion_full_queue; reviewed_no_recheck: honest_congestion_full_queue; reviewed_single: honest_congestion_full_queue; telemetry: honest_congestion_full_queue

**Limitation / interpretation:** The measured queue signature supports a possible congestion explanation. Its absence is not a valid universal veto on the congestion class. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 3 — descriptive review flag

Case `MEDIUM_05214` (ground truth, used for scoring only: **honest_link_degradation**).

System `reviewed`; source `medium_validation_sft.jsonl` index 169, seed 42; trace SHA-256 `2a0f2c2973709a8044f6cdf6a246eb52d9a62125b7f5309376d456e24cab0e75`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.5402 | partial_loss |
| External delivery ratio | 0.7439 | consistent |
| Mean queue occupancy (%) | 47.05 | no congestion signature |
| Queue-drop (%) | 4.17 |  |
| Mean local RSSI (dBm) | -77.34 | weak |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.443; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = link_degradation (accepted by its evidence check).
**Recheck:** actual raw inspection was performed. Listed triggers: low_margin.
**Before/after raw inspection:** malicious_selective_forwarding -> malicious_selective_forwarding (label changed: False).
**Descriptive review flags:** R5_verified_link_degradation_alternative. These flags did not veto the learned proposal.
**Final diagnosis:** malicious_selective_forwarding — incorrect.

**System justification (facts rendered from measurements):** The selected detail classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.54023 falls below 0.85 and above 0.15, indicating partial loss of forwarding activity as per the defined rule for partial loss.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion. Local RSSI is weak but within benign range; no congestion or malicious behavior detected based on measured values.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_selective_forwarding; reviewed_no_recheck: malicious_selective_forwarding; reviewed_single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** The development policy retains empirical flags for scrutiny without treating their absence or presence as a necessary class condition.

## Case 4 — incorrect result

Case `MEDIUM_02726` (ground truth, used for scoring only: **uncertain_needs_more_evidence**).

System `reviewed`; source `medium_validation_sft.jsonl` index 51, seed 42; trace SHA-256 `4af9f3e8abf1d1bd1f5168fca1724d791fae6bff95f02bae69cb1231950f1a50`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.3778 | partial_loss |
| External delivery ratio | 0.2788 | consistent |
| Mean queue occupancy (%) | 8.224 | no congestion signature |
| Queue-drop (%) | 34.77 |  |
| Mean local RSSI (dBm) | -60.72 | adequate |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.051; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = indeterminate (accepted by its evidence check).
**Recheck:** actual raw inspection was performed. Listed triggers: low_margin.
**Before/after raw inspection:** uncertain_needs_more_evidence -> malicious_selective_forwarding (label changed: True).
**Descriptive review flags:** R4_weak_accusation_without_hard_corroboration. These flags did not veto the learned proposal.
**Final diagnosis:** malicious_selective_forwarding — incorrect.

**System justification (facts rendered from measurements):** The selected detail classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.377778 falls below 0.85 and above 0.15, indicating partial loss of forwarding activity as per the rule for partial loss.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion signature; local RSSI is above -75 dBm, suggesting adequate signal strength; no route changes or flags indicate normal operation; no malicious behavior detected in measurements.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_selective_forwarding; reviewed_no_recheck: uncertain_needs_more_evidence; reviewed_single: malicious_selective_forwarding; telemetry: uncertain_needs_more_evidence

**Limitation / interpretation:** This error is included explicitly. Overlapping measured features and uncalibrated classifier scores limit certainty; an explanation does not repair an incorrect diagnosis.

## Case 5 — actual raw recheck

Case `MEDIUM_00797` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `reviewed`; source `medium_validation_sft.jsonl` index 469, seed 42; trace SHA-256 `eba5d2f9ad9637a0dd35eca3872becaebed93881d1a409942594c250391e1fda`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.6633 | partial_loss |
| External delivery ratio | 0.4889 | consistent |
| Mean queue occupancy (%) | 28.1 | no congestion signature |
| Queue-drop (%) | 31.57 |  |
| Mean local RSSI (dBm) | -66.49 | adequate |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.929; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** actual raw inspection was performed. Listed triggers: low_margin.
**Before/after raw inspection:** malicious_selective_forwarding -> malicious_selective_forwarding (label changed: False).
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_selective_forwarding — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected detail classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.663265 falls below 0.85, indicating partial loss as per the rule, supported by the bound evidence ID F.ratio.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion signature; RSSI is above -75 dBm, suggesting adequate signal strength; no route changes observed; no flags detected; all measurements within expected range for normal operation.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_selective_forwarding; reviewed_no_recheck: malicious_selective_forwarding; reviewed_single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** Only actual queue/RSSI/mobility samples can be inspected; no packet-level forwarding timeline is available. A recorded before/after event describes the recheck effect. Agreement between other systems cannot identify that effect by itself.

## Case 6 — commentary flagged for manual review

Case `MEDIUM_07816` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `reviewed`; source `medium_validation_sft.jsonl` index 228, seed 42; trace SHA-256 `81a5d9e860398d25f794c07d95f6600cde273743f1b4173b6b06bd3ce2dbface`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.7315 | partial_loss |
| External delivery ratio | 0.5 | consistent |
| Mean queue occupancy (%) | 37.13 | no congestion signature |
| Queue-drop (%) | 9.5 |  |
| Mean local RSSI (dBm) | -75.17 | weak |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.632; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = link_degradation (accepted by its evidence check).
**Recheck:** actual raw inspection was performed. Listed triggers: low_margin.
**Before/after raw inspection:** malicious_selective_forwarding -> malicious_selective_forwarding (label changed: False).
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_selective_forwarding — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected detail classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.731544 indicates partial loss, as it falls below 0.85 and is not near total loss, per the defined rule for partial loss.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion. Local RSSI is weak but within benign range; no congestion signature is present, and no malicious behavior is confirmed.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_selective_forwarding; reviewed_no_recheck: malicious_selective_forwarding; reviewed_single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** A keyword screen selected this text. Read the full quotation before calling it a contradiction. Free text remains unverified commentary, separate from the measured facts and structured claim checks.

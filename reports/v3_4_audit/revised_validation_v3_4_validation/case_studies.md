# Case studies (generated from saved traces)

Primary illustrative system: `reviewed`. Each case is an actual saved trace. Measurements come from tool output; ground truth is shown only to score the result. The lowest recorded seed selects an illustration, not an aggregate performance estimate.

Saved development results from their recorded source. Development cases were used during design; these scores are not an untouched test.

The illustrated sections represent **7 distinct cases**. Any reused case is identified explicitly below.

## Case 1 — correct malicious diagnosis (blackhole)

Case `MEDIUM_04558` (ground truth, used for scoring only: **malicious_blackhole**).

System `reviewed`; source `medium_validation_sft.jsonl` index 425, seed 17; trace SHA-256 `a1abb9f52ac9159fe8fbe6d3289b6ddad4decaf1599411d3cc4d162c43762bb8`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.0597 | near_total_loss |
| External delivery ratio | 0.0274 | consistent |
| Mean queue occupancy (%) | 59.31 | no congestion signature |
| Queue-drop (%) | 11.19 |  |
| Mean local RSSI (dBm) | -48.35 | adequate |

**Selected classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (accepted by its evidence check); network = indeterminate (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_blackhole — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_blackhole. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio is 0.0597, below the 0.15 threshold for near-total loss, indicating minimal packet forwarding activity in the system.
- Queue occupancy is below 75% and queue-drop is below 50%, so congestion signature is not met. Local RSSI is above -75 dBm, indicating adequate signal strength.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_blackhole; reviewed_no_recheck: malicious_blackhole; reviewed_single: malicious_blackhole; telemetry: malicious_blackhole; telemetry_detail: malicious_blackhole; threshold: malicious (grouped)

**Limitation / interpretation:** Near-total observed loss is a descriptive feature. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 1b — correct malicious diagnosis (selective forwarding)

Case `MEDIUM_06484` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `reviewed`; source `medium_validation_sft.jsonl` index 685, seed 17; trace SHA-256 `0410cfd8583221ecd6158fe40e91f19f5f34fbc991656efffe3d8eaa2582ac3d`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.3923 | partial_loss |
| External delivery ratio | 0.2161 | consistent |
| Mean queue occupancy (%) | 76.34 | no congestion signature |
| Queue-drop (%) | 14.22 |  |
| Mean local RSSI (dBm) | -78 | weak |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.999; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = link_degradation (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_selective_forwarding — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.392265 falls within the partial loss range as defined by the rule, indicating a significant but not complete loss of forwarding activity.
- Queue occupancy is high and drops are moderate, with a weak local signal, suggesting possible congestion and degraded link quality due to environmental or network factors, not necessarily malicious activity.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_selective_forwarding; reviewed_no_recheck: malicious_selective_forwarding; reviewed_single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding; telemetry_detail: malicious_selective_forwarding; threshold: benign (grouped)

**Limitation / interpretation:** Partial loss overlaps benign degradation; inspect all evidence families. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 2 — benign case correctly not accused (congestion)

Case `MEDIUM_02460` (ground truth, used for scoring only: **honest_congestion_full_queue**).

System `reviewed`; source `medium_validation_sft.jsonl` index 341, seed 17; trace SHA-256 `d4bb088c02d4e546978689689fd3c71163bb2dadf840550eb7c4c5461d2e3961`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.6578 | partial_loss |
| External delivery ratio | 0.4404 | consistent |
| Mean queue occupancy (%) | 92.11 | congestion signature present |
| Queue-drop (%) | 74.52 |  |
| Mean local RSSI (dBm) | -67.96 | adequate |

**Selected classifier proposal:** honest_congestion_full_queue (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = congestion (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** honest_congestion_full_queue — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed honest_congestion_full_queue. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.657754 falls below 0.85, indicating partial loss of forwarding activity as per the defined rule.
- High queue occupancy and significant queue drops indicate congestion; weak signal is present but not exclusive to malicious activity; no benign cause is ruled out for congestion based on measurements.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: honest_congestion_full_queue; reviewed_no_recheck: honest_congestion_full_queue; reviewed_single: honest_congestion_full_queue; telemetry: honest_congestion_full_queue; telemetry_detail: honest_congestion_full_queue; threshold: benign (grouped)

**Limitation / interpretation:** The measured queue signature supports a possible congestion explanation. Its absence is not a valid universal veto on the congestion class. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 3 — descriptive review flag

Case `MEDIUM_05214` (ground truth, used for scoring only: **honest_link_degradation**).

System `reviewed`; source `medium_validation_sft.jsonl` index 169, seed 17; trace SHA-256 `825a356a8e20c4c6c48571392b374ebf7d035b1e821cb34d4389b336833dab35`.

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
- The forwarding ratio of 0.54023 falls below 0.85 and above 0.15, indicating partial loss as per the defined rule, supported by the bound evidence ID F.ratio.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion. Local RSSI is weak but within benign range; no congestion or malicious behavior is confirmed.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_selective_forwarding; reviewed_no_recheck: malicious_selective_forwarding; reviewed_single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding; telemetry_detail: malicious_selective_forwarding; threshold: benign (grouped)

**Limitation / interpretation:** The development policy retains empirical flags for scrutiny without treating their absence or presence as a necessary class condition.

## Case 4 — incorrect result

Case `MEDIUM_08263` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `reviewed`; source `medium_validation_sft.jsonl` index 710, seed 17; trace SHA-256 `a741a367a32b2c5250b7438394e1f44f62e48db0cf706ffc5e7b3011f8b1d19b`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.6903 | partial_loss |
| External delivery ratio | 0.6729 | consistent |
| Mean queue occupancy (%) | 47.28 | no congestion signature |
| Queue-drop (%) | 18.46 |  |
| Mean local RSSI (dBm) | -57.62 | adequate |

**Selected classifier proposal:** honest_link_degradation (margin 0.896; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = indeterminate (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** honest_link_degradation — incorrect.

**System justification (facts rendered from measurements):** The selected summary classifier proposed honest_link_degradation. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.690265 falls below 0.85 and above 0.15, indicating partial loss as per the rule, supported by the bound evidence ID F.ratio.
- Queue occupancy is below 75% and queue-drop is below 50%, so congestion signature is not met. Local RSSI is above -75 dBm, indicating adequate signal strength. No route changes observed. No flags indicate outdated reports.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: honest_link_degradation; reviewed_no_recheck: honest_link_degradation; reviewed_single: honest_link_degradation; telemetry: honest_link_degradation; telemetry_detail: honest_link_degradation; threshold: benign (grouped)

**Limitation / interpretation:** This error is included explicitly. Overlapping measured features and uncalibrated classifier scores limit certainty; an explanation does not repair an incorrect diagnosis.

## Case 5 — actual raw recheck

Case `MEDIUM_00540` (ground truth, used for scoring only: **honest_link_degradation**).

System `reviewed`; source `medium_validation_sft.jsonl` index 666, seed 17; trace SHA-256 `e558f9800c445e7e453472332dbb7d9c5d720723a4155ba0bf3d5fdafe8f5198`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.4058 | partial_loss |
| External delivery ratio | 0.7929 | divergent |
| Mean queue occupancy (%) | 65.46 | no congestion signature |
| Queue-drop (%) | 16.86 |  |
| Mean local RSSI (dBm) | -69.4 | adequate |

**Selected classifier proposal:** honest_link_degradation (margin 0.999; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = indeterminate (accepted by its evidence check).
**Recheck:** actual raw inspection was performed. Listed triggers: auditor_verified_conflict.
**Before/after raw inspection:** honest_link_degradation -> honest_link_degradation (label changed: False).
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** honest_link_degradation — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected detail classifier proposed honest_link_degradation. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.405797 indicates partial loss, as it falls below 0.85 and above 0.15, per the defined rule for partial loss.
- Queue occupancy is below 75% and queue-drop is below 50%, so congestion signature is not met. Local RSSI is above -75 dBm, indicating adequate signal strength.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: honest_link_degradation; reviewed_no_recheck: honest_link_degradation; reviewed_single: honest_link_degradation; telemetry: honest_link_degradation; telemetry_detail: honest_link_degradation; threshold: benign (grouped)

**Limitation / interpretation:** Only actual queue/RSSI/mobility samples can be inspected; no packet-level forwarding timeline is available. A recorded before/after event describes the recheck effect. Agreement between other systems cannot identify that effect by itself.

## Case 6 — commentary flagged for manual review

Case `MEDIUM_07525` (ground truth, used for scoring only: **malicious_blackhole**).

System `reviewed`; source `medium_validation_sft.jsonl` index 11, seed 17; trace SHA-256 `214a009282f9d04e04adc3e67beaab111fb0e11bdd641c957b861c224de26c6a`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.05229 | near_total_loss |
| External delivery ratio | 0.07568 | consistent |
| Mean queue occupancy (%) | 4.535 | no congestion signature |
| Queue-drop (%) | 26.94 |  |
| Mean local RSSI (dBm) | -59.56 | adequate |

**Selected classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (accepted by its evidence check); network = indeterminate (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_blackhole — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_blackhole. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio is 0.052, below the 0.15 threshold for near-total loss, indicating minimal packet forwarding activity in the vehicle's network behavior.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion signature; RSSI is within normal range, suggesting no weak signal or link degradation; no evidence supports benign congestion or link degradation; no known benign cause established for observed queue and RSSI values [cut off]

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_blackhole; reviewed_no_recheck: malicious_blackhole; reviewed_single: malicious_blackhole; telemetry: malicious_blackhole; telemetry_detail: malicious_blackhole; threshold: malicious (grouped)

**Limitation / interpretation:** A keyword screen selected this text. Read the full quotation before calling it a contradiction. Free text remains unverified commentary, separate from the measured facts and structured claim checks.

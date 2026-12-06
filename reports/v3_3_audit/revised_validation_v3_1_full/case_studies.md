# Case studies (generated from saved traces)

Primary illustrative system: `arbitrated`. Each case is an actual saved trace. Measurements come from tool output; ground truth is shown only to score the result. The lowest recorded seed selects an illustration, not an aggregate performance estimate.

These examples belong to the historical v3.1/v3.2 workflow, not the revised inference code.

The illustrated sections represent **7 distinct cases**. Any reused case is identified explicitly below.

## Case 1 — correct malicious diagnosis (blackhole)

Case `MEDIUM_04558` (ground truth, used for scoring only: **malicious_blackhole**).

System `arbitrated`; source `medium_validation_sft.jsonl` index 425, seed 17; trace SHA-256 `72ba748f39c01c99abe7d6258390219c47467ea17e71c9c7d3775261962e5304`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.0597 | near_total_loss |
| External delivery ratio | 0.0274 | consistent |
| Mean queue occupancy (%) | 59.31 | no congestion signature |
| Queue-drop (%) | 11.19 |  |
| Mean local RSSI (dBm) | -48.35 | adequate |

**Selected classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** malicious_blackhole — correct at the six-class level.

**System justification (facts rendered from measurements):** The classifier proposed malicious_blackhole (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio is 0.0597, well below the 0.15 threshold for near-total loss, indicating severe forwarding degradation consistent with malicious or severe link issues.
- Queue occupancy and drop are below congestion thresholds, and RSSI is strong, indicating no evidence of congestion or malicious activity.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_blackhole; arb_no_recheck: malicious_blackhole; arb_single: malicious_blackhole; collaborative: malicious_blackhole; single: malicious_blackhole; telemetry: malicious_blackhole

**Limitation / interpretation:** Near-total observed loss is a descriptive feature. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 1b — correct malicious diagnosis (selective forwarding)

Case `MEDIUM_06484` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `arbitrated`; source `medium_validation_sft.jsonl` index 685, seed 17; trace SHA-256 `23976949e7afdf7b70b980fd088ac02f0ec46364068e1a2476eca064978e137d`.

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
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** malicious_selective_forwarding — correct at the six-class level.

**System justification (facts rendered from measurements):** The classifier proposed malicious_selective_forwarding (margin 0.999); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- Forwarding ratio of 0.392 is below 0.85 but above 0.15, indicating partial loss as per tool assessment rules; RSSI at -78 dBm suggests link degradation, not malicious activity.
- Mean local RSSI is weak (-78 dBm), indicating link degradation, while queue occupancy is moderately high but below congestion threshold, ruling out malicious forwarding.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_selective_forwarding; arb_no_recheck: malicious_selective_forwarding; arb_single: malicious_selective_forwarding; collaborative: malicious_selective_forwarding; single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** Partial loss overlaps benign degradation; inspect all evidence families. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 2 — benign case correctly not accused (congestion)

Case `MEDIUM_02460` (ground truth, used for scoring only: **honest_congestion_full_queue**).

System `arbitrated`; source `medium_validation_sft.jsonl` index 341, seed 17; trace SHA-256 `1951d7def34a4e085bb8a84a617e64fa908f8a3588ac886538bda9a71d896a64`.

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
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** honest_congestion_full_queue — correct at the six-class level.

**System justification (facts rendered from measurements):** The classifier proposed honest_congestion_full_queue (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- Forwarding ratio of 0.658 is below 0.85 but above 0.15, indicating partial forwarding loss as per tool assessment rule; RSSI at -67.96 dBm suggests link degradation, not malicious activity.
- High queue occupancy and drop indicate congestion, consistent with network congestion signature, not malicious forwarding.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: honest_congestion_full_queue; arb_no_recheck: honest_congestion_full_queue; arb_single: honest_congestion_full_queue; collaborative: honest_congestion_full_queue; single: honest_congestion_full_queue; telemetry: honest_congestion_full_queue

**Limitation / interpretation:** The measured queue signature supports a possible congestion explanation. Its absence is not a valid universal veto on the congestion class. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 3 — classifier proposal challenged by arbitration

Case `MEDIUM_05214` (ground truth, used for scoring only: **honest_link_degradation**).

System `arbitrated`; source `medium_validation_sft.jsonl` index 169, seed 17; trace SHA-256 `a2d7e256b3f1f645689e8a2e0bd39a36cffed86ae7882943a71cd4afade787ce`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.5402 | partial_loss |
| External delivery ratio | 0.7439 | consistent |
| Mean queue occupancy (%) | 47.05 | no congestion signature |
| Queue-drop (%) | 4.17 |  |
| Mean local RSSI (dBm) | -77.34 | weak |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.261; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = link_degradation (accepted by its evidence check).
**Recheck:** triggers were listed (low_margin); no raw inspection was performed.
**Arbitration:** R4_weak_accusation_without_hard_corroboration (evidence C.queue.mean, C.queue_drop, F.ratio; states {'forwarding': 'partial_loss', 'queue': 'not_full'}); R5_verified_link_degradation_alternative (evidence C.queue.mean, C.queue_drop, Q.local_rssi.mean; states {'link': 'weak', 'queue': 'not_full'}).
**Final diagnosis:** uncertain_needs_more_evidence — an abstention replacing a malicious proposal on a benign case: a false accusation avoided, but six-class prediction still incorrect.

**System justification (facts rendered from measurements):** The classifier proposed malicious_selective_forwarding (margin 0.261); arbitration challenged it (R4_weak_accusation_without_hard_corroboration; R5_verified_link_degradation_alternative) and the result is insufficient evidence.

**Agent commentary (unverified model text, quoted from the trace):**
- Forwarding ratio of 0.54 indicates partial loss, consistent with tool assessment; weak RSSI supports link degradation as a possibility but does not confirm malicious activity.
- Mean local RSSI is weak (-77.3 dBm), indicating signal degradation, consistent with link degradation rather than malicious forwarding; queue occupancy is below 75%, ruling out congestion signature, and RSSI weakness is common in benign link degradation.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_selective_forwarding; arb_no_recheck: uncertain_needs_more_evidence; arb_single: uncertain_needs_more_evidence; collaborative: malicious_selective_forwarding; single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** A move to uncertainty can prevent a false accusation or lose a true detection. Ground truth decides the scored outcome; abstention alone is not an improvement.

## Case 4 — incorrect result

Case `MEDIUM_08263` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `arbitrated`; source `medium_validation_sft.jsonl` index 710, seed 17; trace SHA-256 `abd1052e1bf9c4b3f790a259e522607c02a4917fbad0e865aa87da9de86d459f`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.6903 | partial_loss |
| External delivery ratio | 0.6729 | consistent |
| Mean queue occupancy (%) | 47.28 | no congestion signature |
| Queue-drop (%) | 18.46 |  |
| Mean local RSSI (dBm) | -57.62 | adequate |

**Selected classifier proposal:** honest_link_degradation (margin 0.896; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** honest_link_degradation — incorrect.

**System justification (facts rendered from measurements):** The classifier proposed honest_link_degradation (margin 0.896); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- Forwarding ratio of 0.69 indicates partial loss, consistent with benign degradation, not malicious activity.
- Queue occupancy and drop are below congestion thresholds, and RSSI is strong, indicating no evidence of congestion or malicious activity.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: honest_link_degradation; arb_no_recheck: honest_link_degradation; arb_single: honest_link_degradation; collaborative: honest_link_degradation; single: honest_link_degradation; telemetry: honest_link_degradation

**Limitation / interpretation:** This error is included explicitly. Overlapping measured features and uncalibrated classifier scores limit certainty; an explanation does not repair an incorrect diagnosis.

## Case 5 — recheck trigger without inspection

Case `MEDIUM_00797` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `arbitrated`; source `medium_validation_sft.jsonl` index 469, seed 17; trace SHA-256 `79c798bb00485f8f6fc718120fcbd561c9820fd832479aa1c713248729807a8e`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.6633 | partial_loss |
| External delivery ratio | 0.4889 | consistent |
| Mean queue occupancy (%) | 28.1 | no congestion signature |
| Queue-drop (%) | 31.57 |  |
| Mean local RSSI (dBm) | -66.49 | adequate |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.378; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** triggers were listed (low_margin); no raw inspection was performed.
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** malicious_selective_forwarding — correct at the six-class level.

**System justification (facts rendered from measurements):** The classifier proposed malicious_selective_forwarding (margin 0.378); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- Forwarding ratio of 0.66 is below 0.85 but above 0.15, indicating partial loss as per tool assessment rule; external delivery ratio of 0.488 is divergent from forwarding ratio, suggesting potential anomaly, yet partial loss remains consistent with degradation.
- No congestion signature is present, and RSSI is above -75 dBm, so no evidence supports malicious or degraded link conditions.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_selective_forwarding; arb_no_recheck: malicious_selective_forwarding; arb_single: malicious_selective_forwarding; collaborative: malicious_selective_forwarding; single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** Only actual queue/RSSI/mobility samples can be inspected; no packet-level forwarding timeline is available. A recorded before/after event describes the recheck effect. Agreement between other systems cannot identify that effect by itself.

## Case 6 — commentary flagged for manual review

Case `MEDIUM_06952` (ground truth, used for scoring only: **malicious_blackhole**).

System `arbitrated`; source `medium_validation_sft.jsonl` index 935, seed 17; trace SHA-256 `5655b2a27938f8e8a1c4d4b0bdb93d7216923bf0448084cdb848da8220e02431`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.06422 | near_total_loss |
| External delivery ratio | 0.1942 | consistent |
| Mean queue occupancy (%) | 56.09 | no congestion signature |
| Queue-drop (%) | 21.08 |  |
| Mean local RSSI (dBm) | -49.78 | adequate |

**Selected classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** malicious_blackhole — correct at the six-class level.

**System justification (facts rendered from measurements):** The classifier proposed malicious_blackhole (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio is 0.064, below the 0.15 threshold for near-total loss, indicating severe forwarding degradation consistent with malicious or severe link issues.
- Queue occupancy and drop are below congestion thresholds, and RSSI is strong, indicating no evidence of congestion or malicious activity.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_blackhole; arb_no_recheck: malicious_blackhole; arb_single: malicious_blackhole; collaborative: malicious_blackhole; single: malicious_blackhole; telemetry: malicious_blackhole

**Limitation / interpretation:** A keyword screen selected this text. Read the full quotation before calling it a contradiction. Free text remains unverified commentary, separate from the measured facts and structured claim checks.

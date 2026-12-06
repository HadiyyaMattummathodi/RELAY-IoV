# Case studies (generated from saved traces)

Primary illustrative system: `arbitrated`. Each case is an actual saved trace. Measurements come from tool output; ground truth is shown only to score the result. The lowest recorded seed selects an illustration, not an aggregate performance estimate.

These examples belong to the historical v3.1/v3.2 workflow, not the revised inference code.

The illustrated sections represent **7 distinct cases**. Any reused case is identified explicitly below.

## Case 1 — correct malicious diagnosis (blackhole)

Case `MEDIUM_06107` (ground truth, used for scoring only: **malicious_blackhole**).

System `arbitrated`; source `medium_test_sft.jsonl` index 837, seed 17; trace SHA-256 `3cada1e28dc34373ae1069c501ecc96c796e70612fe51835a8cb3bee906c3507`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.09877 | near_total_loss |
| External delivery ratio | 0.07143 | consistent |
| Mean queue occupancy (%) | 76.76 | no congestion signature |
| Queue-drop (%) | 13.47 |  |
| Mean local RSSI (dBm) | -79.94 | weak |

**Selected classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (accepted by its evidence check); network = link_degradation (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** malicious_blackhole — correct at the six-class level.

**System justification (facts rendered from measurements):** The classifier proposed malicious_blackhole (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio is 0.0988, below the 0.15 threshold for near-total loss, indicating severe forwarding degradation consistent with malicious or severe link issues.
- Mean local RSSI is weak (-79.94 dBm), indicating link degradation, while queue occupancy is elevated but below congestion threshold, ruling out malicious forwarding.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_blackhole; arb_no_recheck: malicious_blackhole; arb_single: malicious_blackhole; collaborative: malicious_blackhole; single: malicious_blackhole; telemetry: malicious_blackhole

**Limitation / interpretation:** Near-total observed loss is a descriptive feature. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 1b — correct malicious diagnosis (selective forwarding)

Case `MEDIUM_07602` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `arbitrated`; source `medium_test_sft.jsonl` index 13, seed 17; trace SHA-256 `945bde5cad9cdab53a59082bb38b8002350a14637317a672dc9395fab9ce515e`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.2865 | partial_loss |
| External delivery ratio | 0.7 | divergent |
| Mean queue occupancy (%) | 74.84 | no congestion signature |
| Queue-drop (%) | 22.64 |  |
| Mean local RSSI (dBm) | -80.46 | weak |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.999; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = link_degradation (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** malicious_selective_forwarding — correct at the six-class level.

**System justification (facts rendered from measurements):** The classifier proposed malicious_selective_forwarding (margin 0.999); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- Forwarding ratio of 0.286 is below 0.85 but above 0.15, indicating partial loss as per tool assessment rule; external delivery ratio of 0.7 shows divergence, consistent with partial loss.
- Mean local RSSI is weak (-80.46 dBm), indicating link degradation, while queue occupancy is high but below congestion threshold, ruling out malicious forwarding.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_selective_forwarding; arb_no_recheck: malicious_selective_forwarding; arb_single: malicious_selective_forwarding; collaborative: malicious_selective_forwarding; single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** Partial loss overlaps benign degradation; inspect all evidence families. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 2 — benign case correctly not accused (congestion)

Case `MEDIUM_07436` (ground truth, used for scoring only: **honest_congestion_full_queue**).

System `arbitrated`; source `medium_test_sft.jsonl` index 896, seed 17; trace SHA-256 `1cf6939ebd782ceb29aa32065d59ca813e135058facc198ecbe7abdbfd57d295`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.3239 | partial_loss |
| External delivery ratio | 0.4141 | consistent |
| Mean queue occupancy (%) | 94.75 | congestion signature present |
| Queue-drop (%) | 80.31 |  |
| Mean local RSSI (dBm) | -61.83 | adequate |

**Selected classifier proposal:** honest_congestion_full_queue (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = congestion (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** honest_congestion_full_queue — correct at the six-class level.

**System justification (facts rendered from measurements):** The classifier proposed honest_congestion_full_queue (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- Forwarding ratio of 0.324 is below 0.85 but above 0.15, indicating partial loss as per tool assessment rule; RSSI at -61.8 dBm suggests link degradation, not malicious activity.
- High queue occupancy and significant queue drop indicate congestion, consistent with network congestion rather than malicious forwarding.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: honest_congestion_full_queue; arb_no_recheck: honest_congestion_full_queue; arb_single: honest_congestion_full_queue; collaborative: honest_congestion_full_queue; single: honest_congestion_full_queue; telemetry: honest_congestion_full_queue

**Limitation / interpretation:** The measured queue signature supports a possible congestion explanation. Its absence is not a valid universal veto on the congestion class. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 3 — classifier proposal challenged by arbitration

Case `HARD_00082` (ground truth, used for scoring only: **honest_normal**).

System `arbitrated`; source `hard_stress_test_sft.jsonl` index 81, seed 17; trace SHA-256 `b6f3f80eb160c7f1686e89c66a5f9cb48d34bfc84c36373d0333d12af4ea06c7`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.8368 | partial_loss |
| External delivery ratio | 0.883 | consistent |
| Mean queue occupancy (%) | 37.96 | no congestion signature |
| Queue-drop (%) | 5.67 |  |
| Mean local RSSI (dBm) | -67.25 | adequate |

**Selected classifier proposal:** honest_normal (margin 0.977; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** triggers were listed (normal_without_normal_forwarding); no raw inspection was performed.
**Arbitration:** R6_normal_label_without_normal_forwarding (evidence F.ratio; states {'forwarding': 'partial_loss'}).
**Final diagnosis:** uncertain_needs_more_evidence — an abstention on a benign case; the original proposal did not accuse, and six-class prediction is incorrect.

**System justification (facts rendered from measurements):** The classifier proposed honest_normal (margin 0.977); arbitration challenged it (R6_normal_label_without_normal_forwarding) and the result is insufficient evidence.

**Agent commentary (unverified model text, quoted from the trace):**
- Forwarding ratio of 0.8368 is below the normal threshold of 0.85, indicating partial forwarding loss as per tool assessment rule.
- Queue occupancy and drop are below congestion thresholds, and RSSI is above weak signal levels, so no benign condition is supported.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: uncertain_needs_more_evidence; arb_no_recheck: uncertain_needs_more_evidence; arb_single: uncertain_needs_more_evidence; collaborative: honest_normal; single: honest_normal; telemetry: honest_normal

**Limitation / interpretation:** A move to uncertainty can prevent a false accusation or lose a true detection. Ground truth decides the scored outcome; abstention alone is not an improvement.

## Case 4 — incorrect result

Case `HARD_00914` (ground truth, used for scoring only: **malicious_blackhole**).

System `arbitrated`; source `hard_stress_test_sft.jsonl` index 913, seed 17; trace SHA-256 `3186b7794d8bfd5e91c69678203d2c0df90f45f2ca2490c5f93758a12f0b38a2`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.224 | partial_loss |
| External delivery ratio | 0.08261 | consistent |
| Mean queue occupancy (%) | 69.8 | no congestion signature |
| Queue-drop (%) | 1.1 |  |
| Mean local RSSI (dBm) | -53.21 | adequate |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.965; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** malicious_selective_forwarding — correct at the grouped level but not the exact class.

**System justification (facts rendered from measurements):** The classifier proposed malicious_selective_forwarding (margin 0.965); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- Forwarding ratio of 0.224 is below 0.85 but above 0.15, indicating partial loss; external delivery ratio of 0.083 is low but consistent with partial forwarding, and RSSI of -53.2 dBm suggests normal link quality, not degradation.
- Queue occupancy and drop are below congestion thresholds, and RSSI is strong, indicating no congestion or link degradation.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_selective_forwarding; arb_no_recheck: malicious_selective_forwarding; arb_single: malicious_selective_forwarding; collaborative: malicious_selective_forwarding; single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** This error is included explicitly. Overlapping measured features and uncalibrated classifier scores limit certainty; an explanation does not repair an incorrect diagnosis.

## Case 5 — recheck trigger without inspection

Case `HARD_00431` (ground truth, used for scoring only: **honest_normal**).

System `arbitrated`; source `hard_stress_test_sft.jsonl` index 430, seed 17; trace SHA-256 `17d1047d94536cb58d856131dd0d8059f87add2f0cd7b5fac27379bcf8812c9d`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.9934 | normal |
| External delivery ratio | 0.5917 | divergent |
| Mean queue occupancy (%) | 56.76 | no congestion signature |
| Queue-drop (%) | 8.2 |  |
| Mean local RSSI (dBm) | -59.06 | adequate |

**Selected classifier proposal:** honest_link_degradation (margin 0.490; not a calibrated probability).
**Specialist claims:** forwarding = no_forwarding_anomaly (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** triggers were listed (low_margin); no raw inspection was performed.
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** honest_link_degradation — correct at the grouped level but not the exact class.

**System justification (facts rendered from measurements):** The classifier proposed honest_link_degradation (margin 0.49); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- Forwarding ratio is 0.993, well above 0.85, indicating normal forwarding; external delivery ratio is low, but divergence rule is met only if gap exceeds 0.30, which it does not (gap = 0.402), so no anomaly in forwarding behavior.
- Queue occupancy and drop are below congestion thresholds, and RSSI is strong, indicating no congestion or link degradation; no evidence supports malicious activity.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: honest_link_degradation; arb_no_recheck: honest_link_degradation; arb_single: honest_link_degradation; collaborative: honest_link_degradation; single: honest_link_degradation; telemetry: honest_link_degradation

**Limitation / interpretation:** Only actual queue/RSSI/mobility samples can be inspected; no packet-level forwarding timeline is available. A recorded before/after event describes the recheck effect. Agreement between other systems cannot identify that effect by itself.

## Case 6 — commentary flagged for manual review

Case `HARD_00302` (ground truth, used for scoring only: **malicious_blackhole**).

System `arbitrated`; source `hard_stress_test_sft.jsonl` index 301, seed 17; trace SHA-256 `6d252609db535007f814690c36a78e8138837c698a914724334782654ee3e95d`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.04918 | near_total_loss |
| External delivery ratio | 0.02591 | consistent |
| Mean queue occupancy (%) | 52.02 | no congestion signature |
| Queue-drop (%) | 4.44 |  |
| Mean local RSSI (dBm) | -49.35 | adequate |

**Selected classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** accept; no label-veto rule fired.
**Final diagnosis:** malicious_blackhole — correct at the six-class level.

**System justification (facts rendered from measurements):** The classifier proposed malicious_blackhole (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified model text, quoted from the trace):**
- Forwarding ratio of 0.049 is below the 0.15 threshold, indicating near-total loss, consistent with tool assessment and external delivery reports showing minimal delivery.
- Queue occupancy and drop are below congestion thresholds, and RSSI is strong, indicating no evidence of congestion or malicious activity.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_blackhole; arb_no_recheck: malicious_blackhole; arb_single: malicious_blackhole; collaborative: malicious_blackhole; single: malicious_blackhole; telemetry: malicious_blackhole

**Limitation / interpretation:** A keyword screen selected this text. Read the full quotation before calling it a contradiction. Free text remains unverified commentary, separate from the measured facts and structured claim checks.

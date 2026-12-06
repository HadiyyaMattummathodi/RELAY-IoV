# Case studies (generated from saved traces)

Primary illustrative system: `reviewed`. Each case is an actual saved trace. Measurements come from tool output; ground truth is shown only to score the result. The lowest recorded seed selects an illustration, not an aggregate performance estimate.

Cases were selected before scoring from cases previously unscored in recorded project history. The saved plan excludes known exposures and freezes the source; unrecorded external experiments cannot be certified. Results concern synthetic data.

The illustrated sections represent **6 distinct cases**. Any reused case is identified explicitly below.

## Case 1 — correct malicious diagnosis (blackhole)

Case `EASY_00461` (ground truth, used for scoring only: **malicious_blackhole**).

System `reviewed`; source `easy_test_sft.jsonl` index 460, seed 17; trace SHA-256 `cfcc9f02daf53a0b993c3872680a8e3f5e65d6a38dc9bf1020ce29e871de549c`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.02985 | near_total_loss |
| External delivery ratio | 0.07937 | consistent |
| Mean queue occupancy (%) | 23.01 | no congestion signature |
| Queue-drop (%) | 1.34 |  |
| Mean local RSSI (dBm) | -77.98 | weak |

**Selected classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (accepted by its evidence check); network = link_degradation (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_blackhole — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_blackhole. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio is 0.029851, indicating near-total loss of packet forwarding as per the rule defining values ≤0.15 as near-total loss, supported by the bound evidence ID F.ratio.
- Queue occupancy is below 75% and queue-drop is low, indicating no congestion. Local RSSI is weak but within benign range; no evidence of malicious activity or signal degradation beyond typical conditions.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_blackhole; reviewed_no_recheck: malicious_blackhole; reviewed_single: malicious_blackhole; telemetry: malicious_blackhole; telemetry_detail: malicious_blackhole; threshold: malicious (grouped)

**Limitation / interpretation:** Near-total observed loss is a descriptive feature. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 1b — correct malicious diagnosis (selective forwarding)

Case `HARD_00687` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `reviewed`; source `hard_stress_test_sft.jsonl` index 686, seed 17; trace SHA-256 `85d03ac97d4e68cb2fa809edb206fc4ea3b4d6f19cd6cc8b8511002eeff916e6`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.4451 | partial_loss |
| External delivery ratio | 0.5127 | consistent |
| Mean queue occupancy (%) | 74.66 | no congestion signature |
| Queue-drop (%) | 12.73 |  |
| Mean local RSSI (dBm) | -73.72 | adequate |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.999; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = indeterminate (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_selective_forwarding — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.445 is below 0.85 and above 0.15, indicating partial loss of forwarding activity as per the defined rule.
- Queue occupancy is near 75% and queue-drop is low, indicating no congestion signature; local RSSI is above -75 dBm, suggesting adequate signal strength; no route changes or flags indicate normal operation; no malicious behavior detected in measurements.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_selective_forwarding; reviewed_no_recheck: malicious_selective_forwarding; reviewed_single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding; telemetry_detail: malicious_selective_forwarding; threshold: benign (grouped)

**Limitation / interpretation:** Partial loss overlaps benign degradation; inspect all evidence families. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 2 — benign case correctly not accused (congestion)

Case `EASY_00237` (ground truth, used for scoring only: **honest_congestion_full_queue**).

System `reviewed`; source `easy_test_sft.jsonl` index 236, seed 17; trace SHA-256 `c472fa86982b434e27238a2be0d0d04ce564de89f05fdc4691b77f428d186014`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.4579 | partial_loss |
| External delivery ratio | 0.3264 | consistent |
| Mean queue occupancy (%) | 94.02 | congestion signature present |
| Queue-drop (%) | 63.64 |  |
| Mean local RSSI (dBm) | -53.68 | adequate |

**Selected classifier proposal:** honest_congestion_full_queue (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = congestion (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** honest_congestion_full_queue — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed honest_congestion_full_queue. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.457895 falls below 0.85 and above 0.15, indicating partial loss of forwarding activity as per the defined rule for partial loss.
- High queue occupancy and significant queue drops indicate congestion; weak RSSI may reflect signal degradation due to environmental or network conditions, not necessarily malicious activity.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: honest_congestion_full_queue; reviewed_no_recheck: honest_congestion_full_queue; reviewed_single: honest_congestion_full_queue; telemetry: honest_congestion_full_queue; telemetry_detail: honest_congestion_full_queue; threshold: benign (grouped)

**Limitation / interpretation:** The measured queue signature supports a possible congestion explanation. Its absence is not a valid universal veto on the congestion class. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 3 — descriptive review flag

Case `CASEHELDOUT_00034` (ground truth, used for scoring only: **honest_link_degradation**).

System `reviewed`; source `case_heldout_test_sft.jsonl` index 33, seed 17; trace SHA-256 `2e4e4e4e02de2593a56daa76ddd4f375a4d9277f6acb527cd171707876838a83`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.4107 | partial_loss |
| External delivery ratio | 0.6567 | consistent |
| Mean queue occupancy (%) | 45.13 | no congestion signature |
| Queue-drop (%) | 29.33 |  |
| Mean local RSSI (dBm) | -82 | weak |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.484; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = link_degradation (accepted by its evidence check).
**Recheck:** actual raw inspection was performed. Listed triggers: low_margin.
**Before/after raw inspection:** honest_link_degradation -> malicious_selective_forwarding (label changed: True).
**Descriptive review flags:** R5_verified_link_degradation_alternative. These flags did not veto the learned proposal.
**Final diagnosis:** malicious_selective_forwarding — incorrect.

**System justification (facts rendered from measurements):** The selected detail classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.410714 indicates partial loss, as it falls between 0.15 and 0.85 per the defined rule, with no anomaly detected in the ratio alone.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion. Local RSSI is weak but within benign range; no congestion signature is present, and no malicious behavior is confirmed.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_selective_forwarding; reviewed_no_recheck: honest_link_degradation; reviewed_single: malicious_selective_forwarding; telemetry: honest_link_degradation; telemetry_detail: malicious_selective_forwarding; threshold: benign (grouped)

**Limitation / interpretation:** The development policy retains empirical flags for scrutiny without treating their absence or presence as a necessary class condition.

## Case 4 — incorrect result

Case `CASEHELDOUT_00034` (ground truth, used for scoring only: **honest_link_degradation**).

System `reviewed`; source `case_heldout_test_sft.jsonl` index 33, seed 17; trace SHA-256 `2e4e4e4e02de2593a56daa76ddd4f375a4d9277f6acb527cd171707876838a83`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.4107 | partial_loss |
| External delivery ratio | 0.6567 | consistent |
| Mean queue occupancy (%) | 45.13 | no congestion signature |
| Queue-drop (%) | 29.33 |  |
| Mean local RSSI (dBm) | -82 | weak |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.484; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = link_degradation (accepted by its evidence check).
**Recheck:** actual raw inspection was performed. Listed triggers: low_margin.
**Before/after raw inspection:** honest_link_degradation -> malicious_selective_forwarding (label changed: True).
**Descriptive review flags:** R5_verified_link_degradation_alternative. These flags did not veto the learned proposal.
**Final diagnosis:** malicious_selective_forwarding — incorrect.

**System justification (facts rendered from measurements):** The selected detail classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.410714 indicates partial loss, as it falls between 0.15 and 0.85 per the defined rule, with no anomaly detected in the ratio alone.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion. Local RSSI is weak but within benign range; no congestion signature is present, and no malicious behavior is confirmed.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_selective_forwarding; reviewed_no_recheck: honest_link_degradation; reviewed_single: malicious_selective_forwarding; telemetry: honest_link_degradation; telemetry_detail: malicious_selective_forwarding; threshold: benign (grouped)

**Limitation / interpretation:** This is the same case as Case 3, examined for another aspect; it is not an additional independent example. This error is included explicitly. Overlapping measured features and uncalibrated classifier scores limit certainty; an explanation does not repair an incorrect diagnosis.

## Case 5 — actual raw recheck

Case `HARD_00783` (ground truth, used for scoring only: **uncertain_needs_more_evidence**).

System `reviewed`; source `hard_stress_test_sft.jsonl` index 782, seed 17; trace SHA-256 `b8302f3de13b1964c71cf5e0d0dc050f916dc9be0f6a42e56869c7c278a4d972`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.2547 | partial_loss |
| External delivery ratio | 0.6542 | divergent |
| Mean queue occupancy (%) | 70.32 | no congestion signature |
| Queue-drop (%) | 69.57 |  |
| Mean local RSSI (dBm) | -76.95 | weak |

**Selected classifier proposal:** uncertain_needs_more_evidence (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = link_degradation (accepted by its evidence check).
**Recheck:** actual raw inspection was performed. Listed triggers: auditor_verified_conflict.
**Before/after raw inspection:** uncertain_needs_more_evidence -> uncertain_needs_more_evidence (label changed: False).
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** uncertain_needs_more_evidence — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected detail classifier proposed uncertain_needs_more_evidence. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.254717 indicates partial loss, as it falls below 0.85 and above 0.15, satisfying the partial loss condition per the rule provided.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion; weak RSSI is observed but not exclusive to malicious activity.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: uncertain_needs_more_evidence; reviewed_no_recheck: uncertain_needs_more_evidence; reviewed_single: uncertain_needs_more_evidence; telemetry: uncertain_needs_more_evidence; telemetry_detail: uncertain_needs_more_evidence; threshold: malicious (grouped)

**Limitation / interpretation:** Only actual queue/RSSI/mobility samples can be inspected; no packet-level forwarding timeline is available. A recorded before/after event describes the recheck effect. Agreement between other systems cannot identify that effect by itself.

## Case 6 — commentary flagged for manual review

Case `MEDIUM_01975` (ground truth, used for scoring only: **malicious_blackhole**).

System `reviewed`; source `medium_test_sft.jsonl` index 785, seed 17; trace SHA-256 `24dc38171171f9ccef0732055d71f00700999853e35e024404ed78a8410682bc`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.02098 | near_total_loss |
| External delivery ratio | 0.09028 | consistent |
| Mean queue occupancy (%) | 40.06 | no congestion signature |
| Queue-drop (%) | 17.81 |  |
| Mean local RSSI (dBm) | -67.73 | adequate |

**Selected classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (accepted by its evidence check); network = indeterminate (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_blackhole — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_blackhole. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio is 0.020979, indicating near-total loss of packet forwarding as per the rule defining values below 0.15 as near-total loss.
- Queue occupancy is below 75% and queue-drop is below 50%, so congestion signature is not met. Local RSSI is above -75 dBm, indicating adequate signal strength. No route changes observed. No malicious signature detected in measurements.

**Same case under the other systems (lowest recorded seed, illustration only):** reviewed_no_agents: malicious_blackhole; reviewed_no_recheck: malicious_blackhole; reviewed_single: malicious_blackhole; telemetry: malicious_blackhole; telemetry_detail: malicious_blackhole; threshold: malicious (grouped)

**Limitation / interpretation:** A keyword screen selected this text. Read the full quotation before calling it a contradiction. Free text remains unverified commentary, separate from the measured facts and structured claim checks.

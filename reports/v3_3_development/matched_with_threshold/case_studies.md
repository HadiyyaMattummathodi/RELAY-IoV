# Case studies (generated from saved traces)

Primary illustrative system: `reviewed_no_agents`. Each case is an actual saved trace. Measurements come from tool output; ground truth is shown only to score the result. The lowest recorded seed selects an illustration, not an aggregate performance estimate.

These are development-revision examples, not evidence of untouched-test generalization.

The illustrated sections represent **6 distinct cases**. Any reused case is identified explicitly below.

## Case 1 — correct malicious diagnosis (blackhole)

Case `MEDIUM_00230` (ground truth, used for scoring only: **malicious_blackhole**).

System `reviewed_no_agents`; source `medium_validation_sft.jsonl` index 259, seed 2026; trace SHA-256 `c9b4ceeed1ed062a743002371a76493326ca138211add08766ff3169bd16c776`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.04478 | near_total_loss |
| External delivery ratio | 0.07143 | consistent |
| Mean queue occupancy (%) | 73.61 | no congestion signature |
| Queue-drop (%) | 2.44 |  |
| Mean local RSSI (dBm) | -55.15 | adequate |

**Selected classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** No LLM specialist claim records in this trace.
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_blackhole — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_blackhole. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Same case under the other systems (lowest recorded seed, illustration only):** telemetry: malicious_blackhole; telemetry_detail: malicious_blackhole; threshold: malicious (grouped)

**Limitation / interpretation:** Near-total observed loss is a descriptive feature. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 1b — correct malicious diagnosis (selective forwarding)

Case `MEDIUM_03349` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `reviewed_no_agents`; source `medium_validation_sft.jsonl` index 498, seed 2026; trace SHA-256 `5245aabf60fb2539c386f3ee0fb4d45b5e63040c3353e686beb8162d56dc2547`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.6693 | partial_loss |
| External delivery ratio | 0.3835 | consistent |
| Mean queue occupancy (%) | 78.84 | no congestion signature |
| Queue-drop (%) | 36.63 |  |
| Mean local RSSI (dBm) | -72.75 | adequate |

**Selected classifier proposal:** malicious_selective_forwarding (margin 1.000; not a calibrated probability).
**Specialist claims:** No LLM specialist claim records in this trace.
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_selective_forwarding — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Same case under the other systems (lowest recorded seed, illustration only):** telemetry: malicious_selective_forwarding; telemetry_detail: malicious_selective_forwarding; threshold: benign (grouped)

**Limitation / interpretation:** Partial loss overlaps benign degradation; inspect all evidence families. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 2 — benign case correctly not accused (congestion)

Case `MEDIUM_02460` (ground truth, used for scoring only: **honest_congestion_full_queue**).

System `reviewed_no_agents`; source `medium_validation_sft.jsonl` index 341, seed 2026; trace SHA-256 `81e10ae56aa6dbc87f5ad3c60a78daa0754555ba4bb18936f35baca9b25114cb`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.6578 | partial_loss |
| External delivery ratio | 0.4404 | consistent |
| Mean queue occupancy (%) | 92.11 | congestion signature present |
| Queue-drop (%) | 74.52 |  |
| Mean local RSSI (dBm) | -67.96 | adequate |

**Selected classifier proposal:** honest_congestion_full_queue (margin 1.000; not a calibrated probability).
**Specialist claims:** No LLM specialist claim records in this trace.
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** honest_congestion_full_queue — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed honest_congestion_full_queue. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Same case under the other systems (lowest recorded seed, illustration only):** telemetry: honest_congestion_full_queue; telemetry_detail: honest_congestion_full_queue; threshold: benign (grouped)

**Limitation / interpretation:** The measured queue signature supports a possible congestion explanation. Its absence is not a valid universal veto on the congestion class. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 3 — descriptive review flag

Case `MEDIUM_06534` (ground truth, used for scoring only: **honest_link_degradation**).

System `reviewed_no_agents`; source `medium_validation_sft.jsonl` index 576, seed 2026; trace SHA-256 `c94dee05834cb90ddc67e4855b24a47c209c30c39ff6a062399e73bcdd4bafc6`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.5183 | partial_loss |
| External delivery ratio | 0.3517 | consistent |
| Mean queue occupancy (%) | 34.87 | no congestion signature |
| Queue-drop (%) | 4.48 |  |
| Mean local RSSI (dBm) | -57.63 | adequate |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.268; not a calibrated probability).
**Specialist claims:** No LLM specialist claim records in this trace.
**Recheck:** actual raw inspection was performed. Listed triggers: low_margin.
**Before/after raw inspection:** malicious_selective_forwarding -> malicious_selective_forwarding (label changed: False).
**Descriptive review flags:** R4_weak_accusation_without_hard_corroboration. These flags did not veto the learned proposal.
**Final diagnosis:** malicious_selective_forwarding — incorrect.

**System justification (facts rendered from measurements):** The selected detail classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Same case under the other systems (lowest recorded seed, illustration only):** telemetry: malicious_selective_forwarding; telemetry_detail: malicious_selective_forwarding; threshold: benign (grouped)

**Limitation / interpretation:** The development policy retains empirical flags for scrutiny without treating their absence or presence as a necessary class condition.

## Case 4 — incorrect result

Case `MEDIUM_05759` (ground truth, used for scoring only: **uncertain_needs_more_evidence**).

System `reviewed_no_agents`; source `medium_validation_sft.jsonl` index 561, seed 2026; trace SHA-256 `3dda0cfc46020c37cc564d9f37e41c3adad97fe339e5731979bee42c9145f753`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.5614 | partial_loss |
| External delivery ratio | 0.464 | consistent |
| Mean queue occupancy (%) | 4.426 | no congestion signature |
| Queue-drop (%) | 35.36 |  |
| Mean local RSSI (dBm) | -77.62 | weak |

**Selected classifier proposal:** honest_link_degradation (margin 0.519; not a calibrated probability).
**Specialist claims:** No LLM specialist claim records in this trace.
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** honest_link_degradation — incorrect.

**System justification (facts rendered from measurements):** The selected summary classifier proposed honest_link_degradation. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Same case under the other systems (lowest recorded seed, illustration only):** telemetry: honest_link_degradation; telemetry_detail: honest_link_degradation; threshold: benign (grouped)

**Limitation / interpretation:** This error is included explicitly. Overlapping measured features and uncalibrated classifier scores limit certainty; an explanation does not repair an incorrect diagnosis.

## Case 5 — actual raw recheck

Case `MEDIUM_03875` (ground truth, used for scoring only: **honest_link_degradation**).

System `reviewed_no_agents`; source `medium_validation_sft.jsonl` index 844, seed 2026; trace SHA-256 `7059d6b434b2ee973e7c62d4218318bd938a0c05930fc5048b9d7b0210367452`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.5873 | partial_loss |
| External delivery ratio | 0.6028 | consistent |
| Mean queue occupancy (%) | 55.33 | no congestion signature |
| Queue-drop (%) | 19.2 |  |
| Mean local RSSI (dBm) | -57.82 | adequate |

**Selected classifier proposal:** honest_link_degradation (margin 0.923; not a calibrated probability).
**Specialist claims:** No LLM specialist claim records in this trace.
**Recheck:** actual raw inspection was performed. Listed triggers: low_margin.
**Before/after raw inspection:** honest_link_degradation -> honest_link_degradation (label changed: False).
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** honest_link_degradation — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected detail classifier proposed honest_link_degradation. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Same case under the other systems (lowest recorded seed, illustration only):** telemetry: honest_link_degradation; telemetry_detail: honest_link_degradation; threshold: benign (grouped)

**Limitation / interpretation:** Only actual queue/RSSI/mobility samples can be inspected; no packet-level forwarding timeline is available. A recorded before/after event describes the recheck effect. Agreement between other systems cannot identify that effect by itself.

## Case 6 — commentary flagged for manual review

_No matching case exists in this run._

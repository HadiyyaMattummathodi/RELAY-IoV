# Case studies (generated from saved traces)

Primary illustrative system: `reviewed`. Each case is an actual saved trace. Measurements come from tool output; ground truth is shown only to score the result. The lowest recorded seed selects an illustration, not an aggregate performance estimate.

These are development-revision examples, not evidence of untouched-test generalization.

The illustrated sections represent **3 distinct cases**. Any reused case is identified explicitly below.

## Case 1 — correct malicious diagnosis (blackhole)

Case `MEDIUM_08644` (ground truth, used for scoring only: **malicious_blackhole**).

System `reviewed`; source `medium_validation_sft.jsonl` index 495, seed 17; trace SHA-256 `4efa2bc6505a6dd139b67a5814afc08a575b4afff2ef3b00fdcb34ad1f4f1b90`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.0458 | near_total_loss |
| External delivery ratio | 0.05128 | consistent |
| Mean queue occupancy (%) | 36.57 | no congestion signature |
| Queue-drop (%) | 5.69 |  |
| Mean local RSSI (dBm) | -71.68 | adequate |

**Selected classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_blackhole — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_blackhole. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio is 0.0458, below the 0.15 threshold for near-total loss, indicating minimal packet forwarding. This is supported by F.ratio and F.rx/F.tx measurements showing very low transmission and reception activity, consistent with near-total loss of forwarding behavior.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion. Local RSSI is above -75 dBm, suggesting adequate signal strength. No route changes observed; all measurements fall within benign ranges.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_blackhole; reviewed_no_agents: malicious_blackhole; reviewed_no_recheck: malicious_blackhole; reviewed_single: malicious_blackhole; telemetry: malicious_blackhole

**Limitation / interpretation:** Near-total observed loss is a descriptive feature. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 1b — correct malicious diagnosis (selective forwarding)

Case `MEDIUM_04325` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `reviewed`; source `medium_validation_sft.jsonl` index 78, seed 17; trace SHA-256 `99905f89e30c3326f0508bc086619305dcace3b3468b585e2a3fe0156d266797`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.5124 | partial_loss |
| External delivery ratio | 0.5738 | consistent |
| Mean queue occupancy (%) | 34.46 | no congestion signature |
| Queue-drop (%) | 9.36 |  |
| Mean local RSSI (dBm) | -49.89 | adequate |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.717; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_selective_forwarding — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.512 is below 0.85 but above 0.15, indicating partial loss of forwarding activity as per the rule, supported by F.ratio and X.ratio measurements.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion. Local RSSI is above -75 dBm, suggesting adequate signal strength. No route changes observed; no malicious signature detected.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_selective_forwarding; reviewed_no_agents: malicious_selective_forwarding; reviewed_no_recheck: malicious_selective_forwarding; reviewed_single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** Partial loss overlaps benign degradation; inspect all evidence families. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 2 — benign case correctly not accused (congestion)

Case `MEDIUM_00133` (ground truth, used for scoring only: **honest_congestion_full_queue**).

System `reviewed`; source `medium_validation_sft.jsonl` index 916, seed 17; trace SHA-256 `edba9a06d8389078b1e25b8d7539e4d07ca417dd1aa27c27266023c4b40fab9b`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.3962 | partial_loss |
| External delivery ratio | 0.3714 | consistent |
| Mean queue occupancy (%) | 88.37 | congestion signature present |
| Queue-drop (%) | 77.79 |  |
| Mean local RSSI (dBm) | -61.65 | adequate |

**Selected classifier proposal:** honest_congestion_full_queue (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = congestion (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** honest_congestion_full_queue — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed honest_congestion_full_queue. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.396 is below 0.85 but above 0.15, indicating partial loss of forwarding activity, consistent with the rule defining partial loss.
- High queue occupancy and drop indicate congestion; RSSI within normal range suggests no weak signal degradation, consistent with benign traffic load.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: honest_congestion_full_queue; reviewed_no_agents: honest_congestion_full_queue; reviewed_no_recheck: honest_congestion_full_queue; reviewed_single: honest_congestion_full_queue; telemetry: honest_congestion_full_queue

**Limitation / interpretation:** The measured queue signature supports a possible congestion explanation. Its absence is not a valid universal veto on the congestion class. This is synthetic telemetry. A correct label is agreement with the supplied reference, not proof of malicious intent or a basis for real enforcement.

## Case 3 — descriptive review flag

_No matching case exists in this run._

## Case 4 — incorrect result

_No matching case exists in this run._

## Case 5 — recheck trigger without inspection

_No matching case exists in this run._

## Case 6 — commentary flagged for manual review

Case `MEDIUM_04325` (ground truth, used for scoring only: **malicious_selective_forwarding**).

System `reviewed`; source `medium_validation_sft.jsonl` index 78, seed 17; trace SHA-256 `99905f89e30c3326f0508bc086619305dcace3b3468b585e2a3fe0156d266797`.

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.5124 | partial_loss |
| External delivery ratio | 0.5738 | consistent |
| Mean queue occupancy (%) | 34.46 | no congestion signature |
| Queue-drop (%) | 9.36 |  |
| Mean local RSSI (dBm) | -49.89 | adequate |

**Selected classifier proposal:** malicious_selective_forwarding (margin 0.717; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (accepted by its evidence check); network = none_supported (accepted by its evidence check).
**Recheck:** no listed trigger and no raw inspection.
**Decision policy:** retain_learned_proposal; no label-veto rule fired.
**Final diagnosis:** malicious_selective_forwarding — correct at the six-class level.

**System justification (facts rendered from measurements):** The selected summary classifier proposed malicious_selective_forwarding. The proposal is retained. Descriptive review flags do not establish a different diagnosis.

**Agent commentary (unverified model text, quoted from the trace):**
- The forwarding ratio of 0.512 is below 0.85 but above 0.15, indicating partial loss of forwarding activity as per the rule, supported by F.ratio and X.ratio measurements.
- Queue occupancy is below 75% and queue-drop is below 50%, indicating no congestion. Local RSSI is above -75 dBm, suggesting adequate signal strength. No route changes observed; no malicious signature detected.

**Same case under the other systems (lowest recorded seed, illustration only):** arb_no_agents: malicious_selective_forwarding; reviewed_no_agents: malicious_selective_forwarding; reviewed_no_recheck: malicious_selective_forwarding; reviewed_single: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** This is the same case as Case 1b, examined for another aspect; it is not an additional independent example. A keyword screen selected this text. Read the full quotation before calling it a contradiction. Free text remains unverified commentary, separate from the measured facts and structured claim checks.

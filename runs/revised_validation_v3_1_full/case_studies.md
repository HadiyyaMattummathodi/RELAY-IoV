# Case studies (generated from the saved v3.1 traces)

Each case below is a real saved trace. Measurements are rendered from tool output; ground truth is shown only to score the result; LLM commentary is quoted and labelled unverified.

## Case 1 — correct malicious diagnosis (blackhole)

Case `MEDIUM_04558` (ground truth, used for scoring only: **malicious_blackhole**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.0597 | near_total_loss |
| External delivery ratio | 0.0274 | consistent |
| Mean queue occupancy (%) | 59.31 | no congestion signature |
| Queue-drop (%) | 11.19 |  |
| Mean local RSSI (dBm) | -48.35 | adequate |

**Classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (verified); network = none_supported (verified); permitted network options: none_supported, indeterminate.
**Recheck:** no trigger, so no coordinator call and no raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** malicious_blackhole — correct.

**System justification (facts rendered from measurements):** The classifier proposed malicious_blackhole (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- The forwarding ratio is 0.0597, well below the 0.15 threshold for near-total loss, indicating severe forwarding degradation consistent with malicious or severe link issues.
- Queue occupancy and drop are below congestion thresholds, and RSSI is strong, indicating no evidence of congestion or malicious activity.

**Same case under the other systems (first seed):** arb_no_agents: malicious_blackhole; arb_single: malicious_blackhole; collaborative: malicious_blackhole; telemetry: malicious_blackhole

**Limitation / interpretation:** Near-total loss with no congestion signature is the strongest malicious pattern in this synthetic data; the margin is high and no rule challenges it. This is synthetic telemetry, so the result is a research classification, not proof of intent or grounds for enforcement.

## Case 1b — correct malicious diagnosis (selective forwarding)

Case `MEDIUM_06484` (ground truth, used for scoring only: **malicious_selective_forwarding**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.3923 | partial_loss |
| External delivery ratio | 0.2161 | consistent |
| Mean queue occupancy (%) | 76.34 | no congestion signature |
| Queue-drop (%) | 14.22 |  |
| Mean local RSSI (dBm) | -78 | weak |

**Classifier proposal:** malicious_selective_forwarding (margin 0.999; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (verified); network = link_degradation (verified); permitted network options: link_degradation, none_supported, indeterminate.
**Recheck:** no trigger, so no coordinator call and no raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** malicious_selective_forwarding — correct.

**System justification (facts rendered from measurements):** The classifier proposed malicious_selective_forwarding (margin 0.999); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- Forwarding ratio of 0.392 is below 0.85 but above 0.15, indicating partial loss as per tool assessment rules; RSSI at -78 dBm suggests link degradation, not malicious activity.
- Mean local RSSI is weak (-78 dBm), indicating link degradation, while queue occupancy is moderately high but below congestion threshold, ruling out malicious forwarding.

**Same case under the other systems (first seed):** arb_no_agents: malicious_selective_forwarding; arb_single: malicious_selective_forwarding; collaborative: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** A selective-forwarding case that needed no recheck: the proposal was confident and no verified evidence contradicted it.

## Case 2 — benign case correctly not accused (congestion)

Case `MEDIUM_02460` (ground truth, used for scoring only: **honest_congestion_full_queue**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.6578 | partial_loss |
| External delivery ratio | 0.4404 | consistent |
| Mean queue occupancy (%) | 92.11 | congestion signature present |
| Queue-drop (%) | 74.52 |  |
| Mean local RSSI (dBm) | -67.96 | adequate |

**Classifier proposal:** honest_congestion_full_queue (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (verified); network = congestion (verified); permitted network options: congestion, indeterminate.
**Recheck:** no trigger, so no coordinator call and no raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** honest_congestion_full_queue — correct.

**System justification (facts rendered from measurements):** The classifier proposed honest_congestion_full_queue (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- Forwarding ratio of 0.658 is below 0.85 but above 0.15, indicating partial forwarding loss as per tool assessment rule; RSSI at -67.96 dBm suggests link degradation, not malicious activity.
- High queue occupancy and drop indicate congestion, consistent with network congestion signature, not malicious forwarding.

**Same case under the other systems (first seed):** arb_no_agents: honest_congestion_full_queue; arb_single: honest_congestion_full_queue; collaborative: honest_congestion_full_queue; telemetry: honest_congestion_full_queue

**Limitation / interpretation:** Packet loss here is explained by a measured full queue (congestion signature). The system does not accuse, which is exactly the benign-degradation distinction the project requires. The signature never appeared in a malicious case in development data, but its absence does not exclude congestion.

## Case 3 — accusation challenged by arbitration

Case `MEDIUM_05214` (ground truth, used for scoring only: **honest_link_degradation**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.5402 | partial_loss |
| External delivery ratio | 0.7439 | consistent |
| Mean queue occupancy (%) | 47.05 | no congestion signature |
| Queue-drop (%) | 4.17 |  |
| Mean local RSSI (dBm) | -77.34 | weak |

**Classifier proposal:** malicious_selective_forwarding (margin 0.261; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (verified); network = link_degradation (verified); permitted network options: link_degradation, none_supported, indeterminate.
**Recheck:** triggers low_margin; the coordinator did not request raw inspection.
**Arbitration:** R4_weak_accusation_without_hard_corroboration (evidence C.queue.mean, C.queue_drop, F.ratio; states {'forwarding': 'partial_loss', 'queue': 'not_full'}); R5_verified_link_degradation_alternative (evidence C.queue.mean, C.queue_drop, Q.local_rssi.mean; states {'link': 'weak', 'queue': 'not_full'}).
**Final diagnosis:** uncertain_needs_more_evidence — an abstention on a benign case: no accusation is made (a false accusation avoided), although the six-class label does not match.

**System justification (facts rendered from measurements):** The classifier proposed malicious_selective_forwarding (margin 0.261); arbitration challenged it (R4_weak_accusation_without_hard_corroboration; R5_verified_link_degradation_alternative) and the result is insufficient evidence.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- Forwarding ratio of 0.54 indicates partial loss, consistent with tool assessment; weak RSSI supports link degradation as a possibility but does not confirm malicious activity.
- Mean local RSSI is weak (-77.3 dBm), indicating signal degradation, consistent with link degradation rather than malicious forwarding; queue occupancy is below 75%, ruling out congestion signature, and RSSI weakness is common in benign link degradation.

**Same case under the other systems (first seed):** arb_no_agents: malicious_selective_forwarding; arb_single: uncertain_needs_more_evidence; collaborative: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** Arbitration moved the proposal to insufficient evidence. Whether that was right is shown by the ground truth: a challenged accusation on a benign case counts as a prevented false accusation; on a malicious case it is a lost detection. Weak RSSI is not exclusive to benign cases, which is why R5 applies only at low margin.

## Case 4 — incorrect result

Case `MEDIUM_08263` (ground truth, used for scoring only: **malicious_selective_forwarding**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.6903 | partial_loss |
| External delivery ratio | 0.6729 | consistent |
| Mean queue occupancy (%) | 47.28 | no congestion signature |
| Queue-drop (%) | 18.46 |  |
| Mean local RSSI (dBm) | -57.62 | adequate |

**Classifier proposal:** honest_link_degradation (margin 0.896; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (verified); network = none_supported (verified); permitted network options: none_supported, indeterminate.
**Recheck:** no trigger, so no coordinator call and no raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** honest_link_degradation — incorrect.

**System justification (facts rendered from measurements):** The classifier proposed honest_link_degradation (margin 0.896); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- Forwarding ratio of 0.69 indicates partial loss, consistent with benign degradation, not malicious activity.
- Queue occupancy and drop are below congestion thresholds, and RSSI is strong, indicating no evidence of congestion or malicious activity.

**Same case under the other systems (first seed):** arb_no_agents: honest_link_degradation; arb_single: honest_link_degradation; collaborative: honest_link_degradation; telemetry: honest_link_degradation

**Limitation / interpretation:** An incorrect result is analysed here rather than hidden. The ambiguous region of this dataset is link degradation versus selective forwarding versus insufficient evidence, where measured evidence overlaps; the classifier margin is the available warning sign.

## Case 5 — recheck trigger, coordinator accepts

Case `MEDIUM_00797` (ground truth, used for scoring only: **malicious_selective_forwarding**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.6633 | partial_loss |
| External delivery ratio | 0.4889 | consistent |
| Mean queue occupancy (%) | 28.1 | no congestion signature |
| Queue-drop (%) | 31.57 |  |
| Mean local RSSI (dBm) | -66.49 | adequate |

**Classifier proposal:** malicious_selective_forwarding (margin 0.378; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (verified); network = none_supported (verified); permitted network options: none_supported, indeterminate.
**Recheck:** triggers low_margin; the coordinator did not request raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** malicious_selective_forwarding — correct.

**System justification (facts rendered from measurements):** The classifier proposed malicious_selective_forwarding (margin 0.378); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- Forwarding ratio of 0.66 is below 0.85 but above 0.15, indicating partial loss as per tool assessment rule; external delivery ratio of 0.488 is divergent from forwarding ratio, suggesting potential anomaly, yet partial loss remains consistent with degradation.
- No congestion signature is present, and RSSI is above -75 dBm, so no evidence supports malicious or degraded link conditions.

**Same case under the other systems (first seed):** arb_no_agents: malicious_selective_forwarding; arb_single: malicious_selective_forwarding; collaborative: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** A recheck trigger (low classifier margin) fired but the coordinator accepted without raw inspection. On the 1,000 development validation cases rechecks corrected 12 labels and worsened 3. Compare the other systems below: if they agree with the arbitrated result, the recheck decision changed nothing for this case.

## Case 6 — agent commentary disagrees with the final label

Case `MEDIUM_04558` (ground truth, used for scoring only: **malicious_blackhole**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.0597 | near_total_loss |
| External delivery ratio | 0.0274 | consistent |
| Mean queue occupancy (%) | 59.31 | no congestion signature |
| Queue-drop (%) | 11.19 |  |
| Mean local RSSI (dBm) | -48.35 | adequate |

**Classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (verified); network = none_supported (verified); permitted network options: none_supported, indeterminate.
**Recheck:** no trigger, so no coordinator call and no raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** malicious_blackhole — correct.

**System justification (facts rendered from measurements):** The classifier proposed malicious_blackhole (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- The forwarding ratio is 0.0597, well below the 0.15 threshold for near-total loss, indicating severe forwarding degradation consistent with malicious or severe link issues.
- Queue occupancy and drop are below congestion thresholds, and RSSI is strong, indicating no evidence of congestion or malicious activity.

**Same case under the other systems (first seed):** arb_no_agents: malicious_blackhole; arb_single: malicious_blackhole; collaborative: malicious_blackhole; telemetry: malicious_blackhole

**Limitation / interpretation:** The agent commentary argues against malice while the correct final label is malicious. Commentary is unverified and does not control the label, so this is an explanation-quality limitation, not a decision error; section 5b of report_tables.md quantifies how often it happens. In a demo, point to the verified structured claims and the measured facts rather than the free text.

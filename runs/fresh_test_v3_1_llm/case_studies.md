# Case studies (generated from the saved v3.1 traces)

Each case below is a real saved trace. Measurements are rendered from tool output; ground truth is shown only to score the result; LLM commentary is quoted and labelled unverified.

## Case 1 — correct malicious diagnosis (blackhole)

Case `MEDIUM_06107` (ground truth, used for scoring only: **malicious_blackhole**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.09877 | near_total_loss |
| External delivery ratio | 0.07143 | consistent |
| Mean queue occupancy (%) | 76.76 | no congestion signature |
| Queue-drop (%) | 13.47 |  |
| Mean local RSSI (dBm) | -79.94 | weak |

**Classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (verified); network = link_degradation (verified); permitted network options: link_degradation, none_supported, indeterminate.
**Recheck:** no trigger, so no coordinator call and no raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** malicious_blackhole — correct.

**System justification (facts rendered from measurements):** The classifier proposed malicious_blackhole (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- The forwarding ratio is 0.0988, below the 0.15 threshold for near-total loss, indicating severe forwarding degradation consistent with malicious or severe link issues.
- Mean local RSSI is weak (-79.94 dBm), indicating link degradation, while queue occupancy is elevated but below congestion threshold, ruling out malicious forwarding.

**Same case under the other systems (first seed):** arb_no_agents: malicious_blackhole; arb_single: malicious_blackhole; collaborative: malicious_blackhole; telemetry: malicious_blackhole

**Limitation / interpretation:** Near-total loss with no congestion signature is the strongest malicious pattern in this synthetic data; the margin is high and no rule challenges it. This is synthetic telemetry, so the result is a research classification, not proof of intent or grounds for enforcement.

## Case 1b — correct malicious diagnosis (selective forwarding)

Case `MEDIUM_07602` (ground truth, used for scoring only: **malicious_selective_forwarding**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.2865 | partial_loss |
| External delivery ratio | 0.7 | divergent |
| Mean queue occupancy (%) | 74.84 | no congestion signature |
| Queue-drop (%) | 22.64 |  |
| Mean local RSSI (dBm) | -80.46 | weak |

**Classifier proposal:** malicious_selective_forwarding (margin 0.999; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (verified); network = link_degradation (verified); permitted network options: link_degradation, none_supported, indeterminate.
**Recheck:** no trigger, so no coordinator call and no raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** malicious_selective_forwarding — correct.

**System justification (facts rendered from measurements):** The classifier proposed malicious_selective_forwarding (margin 0.999); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- Forwarding ratio of 0.286 is below 0.85 but above 0.15, indicating partial loss as per tool assessment rule; external delivery ratio of 0.7 shows divergence, consistent with partial loss.
- Mean local RSSI is weak (-80.46 dBm), indicating link degradation, while queue occupancy is high but below congestion threshold, ruling out malicious forwarding.

**Same case under the other systems (first seed):** arb_no_agents: malicious_selective_forwarding; arb_single: malicious_selective_forwarding; collaborative: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** A selective-forwarding case that needed no recheck: the proposal was confident and no verified evidence contradicted it.

## Case 2 — benign case correctly not accused (congestion)

Case `MEDIUM_07436` (ground truth, used for scoring only: **honest_congestion_full_queue**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.3239 | partial_loss |
| External delivery ratio | 0.4141 | consistent |
| Mean queue occupancy (%) | 94.75 | congestion signature present |
| Queue-drop (%) | 80.31 |  |
| Mean local RSSI (dBm) | -61.83 | adequate |

**Classifier proposal:** honest_congestion_full_queue (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (verified); network = congestion (verified); permitted network options: congestion, indeterminate.
**Recheck:** no trigger, so no coordinator call and no raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** honest_congestion_full_queue — correct.

**System justification (facts rendered from measurements):** The classifier proposed honest_congestion_full_queue (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- Forwarding ratio of 0.324 is below 0.85 but above 0.15, indicating partial loss as per tool assessment rule; RSSI at -61.8 dBm suggests link degradation, not malicious activity.
- High queue occupancy and significant queue drop indicate congestion, consistent with network congestion rather than malicious forwarding.

**Same case under the other systems (first seed):** arb_no_agents: honest_congestion_full_queue; arb_single: honest_congestion_full_queue; collaborative: honest_congestion_full_queue; telemetry: honest_congestion_full_queue

**Limitation / interpretation:** Packet loss here is explained by a measured full queue (congestion signature). The system does not accuse, which is exactly the benign-degradation distinction the project requires. The signature never appeared in a malicious case in development data, but its absence does not exclude congestion.

## Case 3 — accusation challenged by arbitration

Case `HARD_00082` (ground truth, used for scoring only: **honest_normal**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.8368 | partial_loss |
| External delivery ratio | 0.883 | consistent |
| Mean queue occupancy (%) | 37.96 | no congestion signature |
| Queue-drop (%) | 5.67 |  |
| Mean local RSSI (dBm) | -67.25 | adequate |

**Classifier proposal:** honest_normal (margin 0.977; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (verified); network = none_supported (verified); permitted network options: none_supported, indeterminate.
**Recheck:** triggers normal_without_normal_forwarding; the coordinator did not request raw inspection.
**Arbitration:** R6_normal_label_without_normal_forwarding (evidence F.ratio; states {'forwarding': 'partial_loss'}).
**Final diagnosis:** uncertain_needs_more_evidence — an abstention on a benign case: no accusation is made (a false accusation avoided), although the six-class label does not match.

**System justification (facts rendered from measurements):** The classifier proposed honest_normal (margin 0.977); arbitration challenged it (R6_normal_label_without_normal_forwarding) and the result is insufficient evidence.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- Forwarding ratio of 0.8368 is below the normal threshold of 0.85, indicating partial forwarding loss as per tool assessment rule.
- Queue occupancy and drop are below congestion thresholds, and RSSI is above weak signal levels, so no benign condition is supported.

**Same case under the other systems (first seed):** arb_no_agents: uncertain_needs_more_evidence; arb_single: uncertain_needs_more_evidence; collaborative: honest_normal; telemetry: honest_normal

**Limitation / interpretation:** Arbitration moved the proposal to insufficient evidence. Whether that was right is shown by the ground truth: a challenged accusation on a benign case counts as a prevented false accusation; on a malicious case it is a lost detection. Weak RSSI is not exclusive to benign cases, which is why R5 applies only at low margin.

## Case 4 — incorrect result

Case `HARD_00914` (ground truth, used for scoring only: **malicious_blackhole**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.224 | partial_loss |
| External delivery ratio | 0.08261 | consistent |
| Mean queue occupancy (%) | 69.8 | no congestion signature |
| Queue-drop (%) | 1.1 |  |
| Mean local RSSI (dBm) | -53.21 | adequate |

**Classifier proposal:** malicious_selective_forwarding (margin 0.965; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (verified); network = none_supported (verified); permitted network options: none_supported, indeterminate.
**Recheck:** no trigger, so no coordinator call and no raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** malicious_selective_forwarding — correct at the grouped level (benign/malicious) but not the exact class.

**System justification (facts rendered from measurements):** The classifier proposed malicious_selective_forwarding (margin 0.965); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- Forwarding ratio of 0.224 is below 0.85 but above 0.15, indicating partial loss; external delivery ratio of 0.083 is low but consistent with partial forwarding, and RSSI of -53.2 dBm suggests normal link quality, not degradation.
- Queue occupancy and drop are below congestion thresholds, and RSSI is strong, indicating no congestion or link degradation.

**Same case under the other systems (first seed):** arb_no_agents: malicious_selective_forwarding; arb_single: malicious_selective_forwarding; collaborative: malicious_selective_forwarding; telemetry: malicious_selective_forwarding

**Limitation / interpretation:** An incorrect result is analysed here rather than hidden. The ambiguous region of this dataset is link degradation versus selective forwarding versus insufficient evidence, where measured evidence overlaps; the classifier margin is the available warning sign.

## Case 5 — recheck trigger, coordinator accepts

Case `MEDIUM_06785` (ground truth, used for scoring only: **malicious_selective_forwarding**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.4197 | partial_loss |
| External delivery ratio | 0.3421 | consistent |
| Mean queue occupancy (%) | 40.47 | no congestion signature |
| Queue-drop (%) | 10.79 |  |
| Mean local RSSI (dBm) | -71.61 | adequate |

**Classifier proposal:** honest_link_degradation (margin 0.175; not a calibrated probability).
**Specialist claims:** forwarding = partial_forwarding_loss (verified); network = none_supported (verified); permitted network options: none_supported, indeterminate.
**Recheck:** triggers low_margin; the coordinator did not request raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** honest_link_degradation — incorrect.

**System justification (facts rendered from measurements):** The classifier proposed honest_link_degradation (margin 0.175); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- Forwarding ratio of 0.42 indicates partial loss, consistent with benign degradation, not malicious activity; RSSI at -71.6 dBm suggests stable link quality, not degradation.
- No congestion signature or weak RSSI is present; queue occupancy and drop are within normal range, and RSSI is above -75 dBm, so no evidence supports malicious or degraded conditions.

**Same case under the other systems (first seed):** arb_no_agents: honest_link_degradation; arb_single: honest_link_degradation; collaborative: honest_link_degradation; telemetry: honest_link_degradation

**Limitation / interpretation:** A recheck trigger (low classifier margin) fired but the coordinator accepted without raw inspection. On the 1,000 development validation cases rechecks corrected 12 labels and worsened 3. Compare the other systems below: if they agree with the arbitrated result, the recheck decision changed nothing for this case.

## Case 6 — agent commentary disagrees with the final label

Case `MEDIUM_06107` (ground truth, used for scoring only: **malicious_blackhole**).

**Evidence (measured by tools)**

| measurement | value | state |
|---|---|---|
| Forwarding ratio | 0.09877 | near_total_loss |
| External delivery ratio | 0.07143 | consistent |
| Mean queue occupancy (%) | 76.76 | no congestion signature |
| Queue-drop (%) | 13.47 |  |
| Mean local RSSI (dBm) | -79.94 | weak |

**Classifier proposal:** malicious_blackhole (margin 1.000; not a calibrated probability).
**Specialist claims:** forwarding = near_total_forwarding_loss (verified); network = link_degradation (verified); permitted network options: link_degradation, none_supported, indeterminate.
**Recheck:** no trigger, so no coordinator call and no raw inspection.
**Arbitration:** no rule contradicted the proposal.
**Final diagnosis:** malicious_blackhole — correct.

**System justification (facts rendered from measurements):** The classifier proposed malicious_blackhole (margin 1); no arbitration rule contradicted it.

**Agent commentary (unverified LLM text, quoted from the trace; it may disagree with the decision):**
- The forwarding ratio is 0.0988, below the 0.15 threshold for near-total loss, indicating severe forwarding degradation consistent with malicious or severe link issues.
- Mean local RSSI is weak (-79.94 dBm), indicating link degradation, while queue occupancy is elevated but below congestion threshold, ruling out malicious forwarding.

**Same case under the other systems (first seed):** arb_no_agents: malicious_blackhole; arb_single: malicious_blackhole; collaborative: malicious_blackhole; telemetry: malicious_blackhole

**Limitation / interpretation:** The agent commentary argues against malice while the correct final label is malicious. Commentary is unverified and does not control the label, so this is an explanation-quality limitation, not a decision error; section 5b of report_tables.md quantifies how often it happens. In a demo, point to the verified structured claims and the measured facts rather than the free text.

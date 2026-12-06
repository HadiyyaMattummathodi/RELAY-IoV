| system | macro-F1 | false accusations | malicious recall | coverage | rechecked | mean s/case | model calls |
|---|---|---|---|---|---|---|---|
| arb_no_agents | 0.9506 | 2/60 | 38/40 | 0.850 | 5.8% | 0.01 | 0.0 |
| arb_no_recheck | 0.9416 | 3/180 | 111/120 | 0.833 | 0.0% | 5.23 | 3.1 |
| arb_single | 0.5642 | 4/180 | 9/120 | 0.544 | 5.6% | 3.37 | 1.5 |
| arbitrated | 0.9416 | 3/180 | 111/120 | 0.833 | 0.0% | 5.96 | 3.1 |
| collaborative | 0.9183 | 12/180 | 111/120 | 0.858 | 100.0% | 12.77 | 6.0 |
| single | 0.9183 | 12/180 | 111/120 | 0.858 | 85.0% | 4.09 | 1.9 |
| telemetry | 0.9506 | 2/60 | 38/40 | 0.850 | 0.0% | 0.01 | 0.0 |

**Specialist verdict diversity (Issue 1 regression check)**
- forwarding: most common verdict partial_forwarding_loss = 0.6652777777777777; collapsed=False; rejected-claim rate=0.054
- network: most common verdict link_degradation = 0.5333333333333333; collapsed=False; rejected-claim rate=0.669

**Arbitration rule outcomes (post-hoc, labels for scoring only)**
- arb_no_agents:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation': 1}
- arb_no_recheck:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation': 3}
- arb_no_recheck:R5_verified_link_degradation_alternative: {'prevented_false_or_unsupported_accusation': 3, 'lost_true_detection': 3}
- arb_single:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation': 3}
- arbitrated:R4_weak_accusation_without_hard_corroboration: {'prevented_false_or_unsupported_accusation': 3}
- arbitrated:R5_verified_link_degradation_alternative: {'prevented_false_or_unsupported_accusation': 3, 'lost_true_detection': 3}

**Recheck effectiveness**
- arb_no_agents: {'cases': 120, 'recheck_fraction': 0.058333333333333334, 'label_changed_by_recheck': 1, 'corrected': 0, 'made_worse': 1}
- arb_no_recheck: {'cases': 360, 'recheck_fraction': 0.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- arb_single: {'cases': 205, 'recheck_fraction': 0.0975609756097561, 'label_changed_by_recheck': 3, 'corrected': 0, 'made_worse': 3}
- arbitrated: {'cases': 360, 'recheck_fraction': 0.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- collaborative: {'cases': 360, 'recheck_fraction': 1.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- single: {'cases': 360, 'recheck_fraction': 0.85, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
- telemetry: {'cases': 120, 'recheck_fraction': 0.0, 'label_changed_by_recheck': 0, 'corrected': 0, 'made_worse': 0}
"""Evidence-constrained arbitration of a classifier proposal.

Design contract (what the agents may and may not do):
  * The learned classifier proposes a label. Agents cannot invent a new class.
  * The ONLY permitted change is  proposal -> uncertain_needs_more_evidence  ("challenge/abstain").
    Agents and checks can never turn a benign/uncertain proposal into an accusation, so the
    arbitration can reduce false accusations but cannot create new ones.
  * Every change must cite a rule code, evidence IDs and the measured values behind it.
  * R5 only applies where the classifier is already unsure (margin < link_alternative_margin = 0.5). v3.0 used 0.7 and suppressed a
    true selective-forwarding detection (margin 0.546, RSSI -75.27 dBm): weak RSSI occurs in ~20% of malicious cases, so it is
    evidence of a *possible* benign cause, never proof against forwarding abuse.
  * Rules whose trigger is an agent claim require that claim to have PASSED verification
    (relay/checks.py); unverified claims have no effect.
Policy constants are tuned on development (validation) data only; see docs/V3_CHANGES.md.
"""
from iov.schemas import UNCERTAIN, group, LABELS

BLACKHOLE, SELECTIVE, NORMAL = LABELS[3], LABELS[4], LABELS[0]
DEFAULTS = {'recheck_margin': 0.5, 'accuse_margin': 0.3, 'link_alternative_margin': 0.5}


def _rule(code, sig, keys, effect):
    ids, meas = [], {}
    for k in keys:
        ids += sig[k]['evidence_ids']; meas.update(sig[k]['measurements'])
    return {'code': code, 'effect': effect, 'evidence_ids': sorted(set(ids)), 'measurements': meas,
            'states': {k: sig[k]['state'] for k in keys}}


# Development-split evidence on whether raw inspection (detailed-feature classifier) helps, per trigger.
# Measured on the 1,000 validation cases with the saved summary/detail classifier outputs (v3.1 analysis).
RECHECK_TRACK_RECORD = {
    'low_margin': {'cases': 54, 'labels_changed': 15, 'corrected': 12, 'made_worse': 3, 'final_correct_before': 28, 'final_correct_after': 37,
                   'source': 'validation split, 1,000 cases'},
}


def track_record(codes):
    return {c: RECHECK_TRACK_RECORD.get(c, {'cases': 0, 'note': 'No measured development outcome record is available for this trigger; its benefit is unknown.'}) for c in codes}


def recheck_triggers(proposal, sig, cfg=DEFAULTS):
    """A recheck needs a concrete, checkable reason. No trigger -> finalize without raw inspection."""
    label, m, out = proposal['diagnosis'], proposal.get('margin'), []
    if m is not None and m < cfg['recheck_margin']:
        out.append({'code': 'low_margin', 'detail': f'classifier margin {m:.3f} < {cfg["recheck_margin"]}', 'evidence_ids': []})
    if group(label) == 'malicious' and sig['queue']['state'] == 'full':
        out.append({'code': 'accusation_vs_full_queue', 'detail': 'malicious proposal but queue shows the full-queue signature', 'evidence_ids': sig['queue']['evidence_ids']})
    if group(label) == 'malicious' and sig['forwarding']['state'] == 'normal':
        out.append({'code': 'accusation_vs_normal_forwarding', 'detail': 'malicious proposal but forwarding ratio is normal', 'evidence_ids': ['F.ratio']})
    if label == NORMAL and sig['forwarding']['state'] != 'normal':
        out.append({'code': 'normal_without_normal_forwarding', 'detail': 'normal proposal but forwarding ratio is not normal', 'evidence_ids': ['F.ratio']})
    return out


def arbitrate(proposal, sig, verified_network=None, cfg=DEFAULTS):
    """Accept or challenge (abstain). `verified_network` is the network specialist's *verified*
    explanation, or None when no agent ran (ablation) / the claim was rejected."""
    label, m = proposal['diagnosis'], proposal.get('margin')
    rules = []
    if group(label) == 'malicious':
        q, f = sig['queue']['state'], sig['forwarding']['state']
        hard = label == BLACKHOLE and f == 'near_total_loss' and q == 'not_full'
        if q == 'full':
            rules.append(_rule('R1_full_queue_contradicts_accusation', sig, ['queue'], 'abstain'))
        if f == 'normal':
            rules.append(_rule('R2_normal_forwarding_contradicts_accusation', sig, ['forwarding'], 'abstain'))
        if label == BLACKHOLE and f == 'partial_loss':
            rules.append(_rule('R3_blackhole_label_without_near_total_loss', sig, ['forwarding'], 'abstain'))
        if m is not None and m < cfg['accuse_margin'] and not hard:
            r = _rule('R4_weak_accusation_without_hard_corroboration', sig, ['forwarding', 'queue'], 'abstain')
            r['margin'] = m; rules.append(r)
        if (verified_network == 'link_degradation' and label != BLACKHOLE and m is not None
                and m < cfg['link_alternative_margin']):
            r = _rule('R5_verified_link_degradation_alternative', sig, ['link', 'queue'], 'abstain')
            r['margin'] = m; r['agent'] = 'network (claim verified against RSSI and queue state)'; rules.append(r)
    elif label == NORMAL and sig['forwarding']['state'] != 'normal':
        rules.append(_rule('R6_normal_label_without_normal_forwarding', sig, ['forwarding'], 'abstain'))
    for r in rules: r['sole_cause'] = len(rules) == 1
    final = UNCERTAIN if rules else label
    return {'original_diagnosis': label, 'final_diagnosis': final, 'overridden': final != label,
            'action': 'challenge_abstain' if rules else 'accept', 'rules_fired': rules,
            'classifier_margin': m, 'policy': dict(cfg),
            'permitted_change': 'only proposal -> uncertain_needs_more_evidence; never creates an accusation'}


def _fmt(v):
    return 'unavailable' if v is None else f'{v:.3g}'


def clean_sentence(text, limit=300):
    """Never show a hypothesis cut off mid-sentence: keep complete sentences, else mark the cut explicitly."""
    t = ' '.join(str(text).split())
    if not t: return ''
    if len(t) > limit: t = t[:limit]
    if t[-1] in '.!?': return t
    cut = max(t.rfind('. '), t.rfind('! '), t.rfind('? '))
    return t[:cut + 1] if cut > 0 else t.rstrip(' ,;:') + ' [cut off]'


def grounded_justification(decision, sig, recheck, interpretations, quality_guard=None):
    """Factual sentences are rendered from validated measurements; interpretation is labelled."""
    m = lambda k: sig[k]['measurements']
    facts = [f"Observed forwarding ratio {_fmt(m('forwarding')['F.ratio'])} ({sig['forwarding']['state'].replace('_', ' ')}).",
             f"Observed mean queue occupancy {_fmt(m('queue')['C.queue.mean'])}% with queue-drop {_fmt(m('queue')['C.queue_drop'])}% ({'meets the congestion signature' if sig['queue']['state'] == 'full' else 'no congestion signature' if sig['queue']['state'] == 'not_full' else 'unavailable'}).",
             f"Observed mean local RSSI {_fmt(m('link')['Q.local_rssi.mean'])} dBm ({sig['link']['state']})."]
    if sig['external_gap']['state'] != 'unavailable':
        facts.append(f"External delivery ratio {_fmt(m('external_gap')['X.ratio'])} ({sig['external_gap']['state']} with forwarding ratio).")
    if decision['overridden']:
        why = '; '.join(r['code'] for r in decision['rules_fired'])
        outcome = (f"The classifier proposed {decision['original_diagnosis']} (margin {_fmt(decision['classifier_margin'])}); "
                   f"arbitration challenged it ({why}) and the result is insufficient evidence.")
    else:
        outcome = (f"The classifier proposed {decision['original_diagnosis']} (margin {_fmt(decision['classifier_margin'])}); "
                   "no arbitration rule contradicted it.")
    if recheck:
        outcome += ' Raw samples were inspected and the detailed-feature classifier re-ran before this decision.'
    if quality_guard:
        outcome += ' The final result is insufficient evidence because an entire required evidence family is unavailable (' + str(quality_guard) + ').'
    return {'observed_facts': facts, 'outcome': outcome,
            'interpretation_hypotheses': [c for c in (clean_sentence(i) for i in interpretations) if c],
            'note': 'Observed facts are rendered from validated measurements. Interpretations are unverified LLM hypotheses. A learned association in synthetic telemetry is not proof of intent.'}

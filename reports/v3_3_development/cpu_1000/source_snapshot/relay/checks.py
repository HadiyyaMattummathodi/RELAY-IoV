"""Deterministic, label-free evidence checks and agent-claim verification.

Purpose: an LLM specialist's claim is only *accepted* if the measurements it cites
support it. Claims that the evidence does not support are rejected and replaced by the
evidence-implied value (or 'indeterminate'). Nothing here forces a particular class: a
claim is checked against measured values, never against a quota of varied answers.

Threshold provenance (all from the development TRAINING split only, never test data;
re-derivable with `derive_thresholds` and asserted by tests_v2/test_arbitration.py):
  forwarding_normal_min  0.85  honest_normal F.ratio 10th pct = 0.897; 99.6% of train
                               cases with F.ratio >= 0.85 are honest_normal, 0% malicious.
  near_total_loss_max    0.15  malicious_blackhole 90th pct = 0.11; 98.6% of train blackhole
                               cases are <= 0.15, 0.3% of selective forwarding.
  full_queue_mean_min    75    honest_congestion 1st pct queue mean = 79.1 (v3.0 used 85 = 10th pct, which missed
                               10% of true congestion; corrected in v3.1 after trace review).
  full_queue_drop_min    50    honest_congestion 1st pct queue drop = 62.1.
                               Congestion signature (mean>=75 AND drop>=50): 100% of congestion, 0% of malicious,
                               0% of link degradation, 0% of normal (train and validation). It is SUFFICIENT evidence
                               of congestion, not a NECESSARY condition for the congestion label.
  weak_rssi_max         -75    NOT exclusive: 25% of link degradation but also ~20% of
                               malicious train cases. Used only as a *necessary* condition.
  divergence_max        0.30   |X.ratio - F.ratio|; descriptive conflict flag only.
"""
THRESHOLDS = {'forwarding_normal_min': 0.85, 'near_total_loss_max': 0.15,
              'full_queue_mean_min': 75.0, 'full_queue_drop_min': 50.0,
              'weak_rssi_max': -75.0, 'divergence_max': 0.30, 'stale_seconds': 10.0}

FORWARDING_STANCES = ['no_forwarding_anomaly', 'partial_forwarding_loss',
                      'near_total_forwarding_loss', 'indeterminate']
NETWORK_EXPLANATIONS = ['congestion', 'link_degradation', 'none_supported', 'indeterminate']
AUDIT_ISSUES = ['none', 'missing', 'stale', 'conflicting', 'unsupported_cause']
CORE_IDS = ['F.ratio', 'X.ratio', 'C.queue.mean', 'C.queue_drop', 'Q.local_rssi.mean']


def val(records, key):
    r = records.get(key)
    return None if r is None else r.get('value')


def _sig(state, ids, records):
    return {'state': state, 'evidence_ids': ids, 'measurements': {k: val(records, k) for k in ids}}


def signals(records, t=THRESHOLDS):
    """Observed facts reduced to named states. Every state cites the values it came from."""
    f, x = val(records, 'F.ratio'), val(records, 'X.ratio')
    qm, qd, rssi = val(records, 'C.queue.mean'), val(records, 'C.queue_drop'), val(records, 'Q.local_rssi.mean')
    if f is None: fwd = 'unavailable'
    elif f > 1: fwd = 'inconsistent'
    elif f >= t['forwarding_normal_min']: fwd = 'normal'
    elif f <= t['near_total_loss_max']: fwd = 'near_total_loss'
    else: fwd = 'partial_loss'
    if qm is None or qd is None: queue = 'unavailable'
    elif qm >= t['full_queue_mean_min'] and qd >= t['full_queue_drop_min']: queue = 'full'
    else: queue = 'not_full'
    link = 'unavailable' if rssi is None else ('weak' if rssi <= t['weak_rssi_max'] else 'adequate')
    if f is None or x is None: gap = 'unavailable'
    else: gap = 'divergent' if abs(x - f) > t['divergence_max'] else 'consistent'
    flags = val(records, 'Q.flags') or []
    stale = [k for k in records if k.startswith('X.w') and k.endswith('.age')
             and records[k]['value'] is not None and records[k]['value'] > t['stale_seconds']]
    return {'forwarding': _sig(fwd, ['F.ratio'], records), 'queue': _sig(queue, ['C.queue.mean', 'C.queue_drop'], records),
            'link': _sig(link, ['Q.local_rssi.mean'], records), 'external_gap': _sig(gap, ['F.ratio', 'X.ratio'], records),
            'data_quality': {'state': 'flagged' if flags else 'clean', 'evidence_ids': ['Q.flags'], 'measurements': {'flag_count': len(flags)}},
            'stale_reports': {'state': 'stale' if stale else 'fresh', 'evidence_ids': stale[:4], 'measurements': {k: val(records, k) for k in stale[:4]}}}


_FWD_FROM_BAND = {'normal': 'no_forwarding_anomaly', 'partial_loss': 'partial_forwarding_loss',
                  'near_total_loss': 'near_total_forwarding_loss'}


def verify_forwarding(claim, sig):
    """Return (accepted, effective_stance, reason). 'indeterminate' is always an honest answer."""
    band = sig['forwarding']['state']
    implied = _FWD_FROM_BAND.get(band, 'indeterminate')
    if claim == 'indeterminate' or claim == implied:
        return True, claim, None
    return False, implied, f'claim {claim!r} contradicts measured forwarding state {band!r}'


def verify_network(claim, sig):
    queue, link = sig['queue']['state'], sig['link']['state']
    implied = 'congestion' if queue == 'full' else 'indeterminate'
    if claim == 'indeterminate':
        return True, claim, None
    if claim == 'congestion':
        return (True, claim, None) if queue == 'full' else (False, implied, f'congestion claimed but queue state is {queue!r}')
    if claim == 'link_degradation':
        ok = queue == 'not_full' and link == 'weak'
        return (True, claim, None) if ok else (False, implied, f'link degradation claimed but link={link!r}, queue={queue!r}')
    if claim == 'none_supported':
        return (True, claim, None) if queue == 'not_full' else (False, implied, f'no benign explanation claimed but queue state is {queue!r}')
    return False, implied, 'unknown claim'


def verify_audit(issue, material, sig, records, rejected_any, t=THRESHOLDS):
    """An audit issue counts only if the data show it. Returns effective audit dict."""
    ok, reason = True, None
    if issue == 'missing':
        ok = any(val(records, k) is None for k in CORE_IDS)
        reason = None if ok else 'no core evidence value is missing'
    elif issue == 'stale':
        ok = sig['stale_reports']['state'] == 'stale'
        reason = None if ok else 'no external report is older than the staleness limit'
    elif issue == 'conflicting':
        ok = sig['external_gap']['state'] == 'divergent' or (sig['forwarding']['state'] == 'normal' and sig['queue']['state'] == 'full')
        reason = None if ok else 'no measured conflict (divergent ratios, or normal forwarding with a full queue)'
    elif issue == 'unsupported_cause':
        ok = rejected_any
        reason = None if ok else 'no specialist claim was rejected by the evidence check'
    elif issue == 'none' and material:
        ok, reason = False, 'material_issue=true with issue=none'
    return {'issue': issue if ok else 'none', 'material_issue': bool(material) and ok, 'claim_accepted': ok, 'reason': reason}


def permitted_options(sig):
    """Options the measurements PERMIT for each specialist verdict. The v3.1 schema offers only these,
    so an agent still chooses (and explains) but cannot assert a cause the evidence rules out.
    Exactly the sets accepted by verify_forwarding / verify_network, which remain in force as a guard."""
    band, queue, link = sig['forwarding']['state'], sig['queue']['state'], sig['link']['state']
    fwd = ([_FWD_FROM_BAND[band]] if band in _FWD_FROM_BAND else []) + ['indeterminate']
    if queue == 'full': net = ['congestion', 'indeterminate']
    elif queue == 'not_full': net = (['link_degradation'] if link == 'weak' else []) + ['none_supported', 'indeterminate']
    else: net = ['indeterminate']
    return {'forwarding_stance': fwd, 'benign_explanation': net}


def assessment(sig, keys):
    """Tool output shown to agents: observed value, named state and the rule that produced it."""
    rules = {'forwarding': 'forwarding ratio >=0.85 normal, <=0.15 near-total loss, otherwise partial loss',
             'queue': 'congestion signature = mean queue occupancy >=75% AND queue-drop >=50%',
             'link': 'weak signal = mean local RSSI <= -75 dBm (also common in malicious cases; not exclusive)',
             'external_gap': 'divergent = |external ratio - forwarding ratio| > 0.30'}
    return {k: {'state': sig[k]['state'], 'measurements': sig[k]['measurements'], 'rule': rules[k]} for k in keys}


def derive_thresholds(cases, labels, records_fn, t=THRESHOLDS):
    """Recompute the headline provenance numbers from training cases (used by tests)."""
    import numpy as np
    rows = [(l, records_fn(c)) for c, l in zip(cases, labels)]
    f = lambda l: np.array([val(r, 'F.ratio') for ll, r in rows if ll == l], float)
    q = lambda l, k: np.array([val(r, k) for ll, r in rows if ll == l], float)
    return {'normal_f_p10': float(np.nanpercentile(f('honest_normal'), 10)),
            'blackhole_f_p90': float(np.nanpercentile(f('malicious_blackhole'), 90)),
            'congestion_queue_p01': float(np.nanpercentile(q('honest_congestion_full_queue', 'C.queue.mean'), 1)),
            'congestion_drop_p01': float(np.nanpercentile(q('honest_congestion_full_queue', 'C.queue_drop'), 1)),
            'malicious_with_signature': float(np.mean([(val(r, 'C.queue.mean') or 0) >= t['full_queue_mean_min'] and (val(r, 'C.queue_drop') or 0) >= t['full_queue_drop_min']
                                                       for l, r in rows if l.startswith('malicious')]))}

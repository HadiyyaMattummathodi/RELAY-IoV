"""V3.3 evidence review contracts; no targets or test labels are accepted here.

This is a development revision, separate from the evaluated V3.1 arbitration.
An empirical band is a descriptive finding, not a necessary condition for a
class. Review flags cannot silently turn a classifier diagnosis into abstention.
"""
import re
from . import checks, contracts_v3 as C

SYSTEMS = {'reviewed', 'reviewed_single', 'reviewed_no_recheck', 'reviewed_no_agents'}
VERSION = '3.3-development'

COMMON = (
    'Review synthetic Internet-of-Vehicles measurements. Return only the requested JSON. '
    'Cite supplied evidence IDs that support the particular structured claim, following citation_requirements. '
    'Describe your evidence in one complete sentence of at most 200 characters; do not repeat numerical measurements. '
    'Your interpretation is unverified commentary, not a final diagnosis. Missing values mean unknown. '
    'Queue and link reports are not authenticated. Packet loss, a weak signal, or disagreement between aggregate '
    'counters cannot establish malicious intent or prove the absence of an attack. '
    'A measured signature is descriptive: its absence does not rule a class out. '
    'Tool-derived options constrain claims; this does not demonstrate reasoning quality. '
)
PROMPTS = {
    'forwarding': COMMON + 'You are the forwarding specialist. Describe the supplied forwarding/external counters; '
        'do not decide whether the vehicle is malicious or benign overall. Select forwarding_stance after the explanation.',
    'network': COMMON + 'You are the network specialist. Describe queue occupancy, queue drops and RSSI. '
        'benign_explanation names only a possible explanation. none_supported means no supported signature, '
        'not proof of normality or of an attack. Do not decide the overall diagnosis.',
    'audit': COMMON + 'You are the evidence auditor. Cross-check the specialist claims and their citations. '
        'Report one measured missing, stale or conflicting-evidence issue, or none. material_issue means '
        'the issue could affect a diagnosis, not that inspecting the existing samples will necessarily resolve it.',
    'coordinator': COMMON + 'You control evidence acquisition. The classifier owns the label. '
        'Choose inspect_raw only for a listed trigger when inspecting the available queue/RSSI/mobility samples '
        'could help. Development recheck counts are contextual evidence, not a guarantee. No packet-level '
        'forwarding timeline exists. If raw_tool_enabled is false or rechecked is true, choose accept with reason none. '
        'If you accept, set reason none; if you inspect, name the trigger. At most one inspection is possible.',
    'single': COMMON + 'You are the sole reviewer with the combined evidence, the same claim checks, '
        'and the same bounded inspection tool as the multi-agent workflow. Select both descriptive stances '
        'and decide whether a listed trigger justifies inspect_raw. No packet-level forwarding timeline exists. '
        'When rechecked or raw_tool_enabled is false choose accept with reason none.',
}


def citation_requirements(role, sig):
    """These are claim-specific supports, rather than any ID in a role's view."""
    fwd = {k: ['F.ratio'] for k in checks.FORWARDING_STANCES if k != 'indeterminate'}
    fwd['indeterminate'] = []
    net = {'congestion': ['C.queue.mean', 'C.queue_drop'],
           'link_degradation': ['C.queue.mean', 'C.queue_drop', 'Q.local_rssi.mean'],
           'none_supported': ['C.queue.mean', 'C.queue_drop'], 'indeterminate': []}
    out = {}
    if role in {'forwarding', 'single'}: out['forwarding_stance'] = fwd
    if role in {'network', 'single'}: out['benign_explanation'] = net
    return out


def validate(role, text, records, sig, codes=(), options=None):
    out = C.validate(role, text, records, codes, options)
    required = set()
    for field, choices in citation_requirements(role, sig).items():
        required.update(choices[out[field]])
    missing = required - set(out['evidence_ids'])
    if missing:
        raise ValueError('The structured claim must cite its supporting IDs: ' + ', '.join(sorted(required)))
    if any(records[k].get('value') is None for k in required):
        raise ValueError('A substantive claim cannot use an unavailable measurement as support')
    if role in {'single', 'coordinator'} and out['action'] == 'accept' and out['reason'] != 'none':
        raise ValueError('accept must use reason none; a trigger reason is only for inspect_raw')
    return out


def audit_support(out, records, sig, rejected=False):
    checked = checks.verify_audit(out['issue'], out['material_issue'], sig, records, rejected)
    cited = set(out['evidence_ids']); issue = out['issue']
    if issue == 'missing':
        citation_ok = any(k in cited and checks.val(records, k) is None for k in checks.CORE_IDS)
    elif issue == 'stale':
        citation_ok = bool(cited & set(sig['stale_reports']['evidence_ids']))
    elif issue == 'conflicting':
        citation_ok = ({'F.ratio', 'X.ratio'} <= cited if sig['external_gap']['state'] == 'divergent'
                       else {'F.ratio', 'C.queue.mean', 'C.queue_drop'} <= cited)
    else:
        citation_ok = True
    if not citation_ok:
        checked.update(issue='none', material_issue=False, claim_accepted=False,
                       reason='The cited measurements do not support the named audit issue')
    return checked


def unavailable_families(records, condition='full'):
    families = []
    if condition == 'no_external' or all(checks.val(records, k) is None for k in ['X.sent', 'X.delivered', 'X.report_count']):
        families.append('external reports')
    if condition == 'no_conditions' or all(checks.val(records, k) is None for k in
            ['C.queue.mean', 'C.queue_drop', 'C.upstream_rssi.mean', 'C.downstream_rssi.mean', 'C.speed.mean']):
        families.append('network conditions')
    return families


def commentary_flags(text):
    """Triage flags, NEVER a semantic accuracy score or a reason to alter labels."""
    flags = []
    if re.search(r'\d', text): flags.append('contains numeric text; measurements must be checked separately')
    if re.search(r'\b(malicious|benign|attack|blackhole)\b', text, re.I):
        flags.append('mentions an overall diagnosis; inspect for scope overreach')
    return flags


def review_decision(proposal, legacy_flags, missing):
    from iov.schemas import UNCERTAIN
    final = UNCERTAIN if missing else proposal['diagnosis']
    return {'original_diagnosis': proposal['diagnosis'], 'final_diagnosis': final,
            'overridden': final != proposal['diagnosis'],
            'action': 'availability_abstention' if missing else 'retain_learned_proposal',
            'rules_fired': [], 'review_flags': legacy_flags['rules_fired'],
            'classifier_margin': proposal.get('margin'), 'policy_version': VERSION,
            'missing_families': missing,
            'permitted_change': 'A raw-inspection request may select the detail model; descriptive review flags do not override either model. A whole missing evidence family requires abstention.'}

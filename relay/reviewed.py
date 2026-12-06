"""V3.4 evidence review contracts; no targets or test labels are accepted here.

This reviewed policy is separate from the historical V3.1 arbitration.
An empirical band is a descriptive finding, not a necessary condition for a
class. Review flags cannot silently turn a classifier diagnosis into abstention.
"""
import copy
import re
from . import checks, contracts_v3 as C

SYSTEMS = {'reviewed', 'reviewed_single', 'reviewed_no_recheck', 'reviewed_no_agents'}
VERSION = '3.4'

COMMON = (
    'Review synthetic Internet-of-Vehicles measurements. Return only the requested JSON. '
    'Cite supplied evidence IDs that support the particular structured claim, following citation_requirements. '
    'When bound_evidence_ids is supplied, copy that complete array exactly; it is the measurement support '
    'bundle, not evidence that you independently discovered. '
    'Describe your evidence in one complete sentence of at most 200 characters; do not repeat numerical measurements. '
    'Your interpretation is unverified commentary, not a final diagnosis. Missing values mean unknown. '
    'Do not describe the vehicle as honest, benign, malicious, or attacking, and do not infer intent. '
    'Queue and link reports are not authenticated. Packet loss, a weak signal, or disagreement between aggregate '
    'counters cannot establish malicious intent or prove the absence of an attack. '
    'A measured signature is descriptive: its absence does not rule a class out. '
    'Tool-derived options constrain claims; this does not demonstrate reasoning quality. '
)
PROMPTS = {
    'forwarding': COMMON + 'You are the forwarding specialist. Describe the supplied forwarding/external counters; '
        'do not decide whether the vehicle is malicious or benign overall. Select forwarding_stance after the explanation.',
    'network': COMMON + 'You are the network specialist. Describe queue occupancy, queue drops and RSSI. '
        'benign_explanation names only a possible explanation. none_supported means no benign cause has been established, '
        'not proof of normality or of an attack. Do not decide the overall diagnosis.',
    'audit': COMMON + 'You are the evidence auditor. Cross-check the specialist claims and their citations. '
        'Report one measured missing, stale or conflicting-evidence issue, or none. material_issue means '
        'the issue could affect a diagnosis, not that inspecting the existing samples will necessarily resolve it. '
        'audit_choices lists the measured issues and the exact citation array for each. Select from that list. '
        'Use none with material_issue false when no listed issue warrants reporting. Do not use missing to '
        'mean missing malicious intent, an unknown class, or a missing explanation: it means an absent measured value.',
    'coordinator': COMMON + 'You control evidence acquisition. The classifier owns the label. '
        'Choose inspect_raw only for a listed trigger when inspecting the available queue/RSSI/mobility samples '
        'could help. Development recheck counts are contextual evidence, not a guarantee. No packet-level '
        'forwarding timeline exists. If raw_tool_enabled is false or rechecked is true, choose accept with reason none. '
        'If you accept, set reason none; if you inspect, name the trigger. At most one inspection is possible. '
        'Explain the usefulness or limitation of inspecting the named raw series; do not justify a class label. '
        'A descriptive forwarding or queue finding does not resolve classifier uncertainty by itself.',
    'single': COMMON + 'You are the sole reviewer with the combined evidence, the same claim checks, '
        'and the same bounded inspection tool as the multi-agent workflow. Select both descriptive stances '
        'and decide whether a listed trigger justifies inspect_raw. No packet-level forwarding timeline exists. '
        'When rechecked or raw_tool_enabled is false choose accept with reason none. '
        'Explain measurements or the value of inspection, never a class label or intent.',
}


def reviewer_proposal(proposal):
    """Reviewers need classifier uncertainty, not an anchoring class label.

    Class labels and score vectors stay with the diagnostic tool. Reviewers can
    request an inspection using its margin, measured findings and trigger record.
    Free-text opinions are likewise never forwarded to another reviewer as facts.
    """
    return {'view': proposal.get('view', 'unknown'), 'margin': proposal.get('margin'),
            'score_kind': proposal.get('score_kind', 'uncalibrated model score')}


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


def bound_evidence_ids(role, records, sig, options=None):
    """A small, explicit citation bundle for every permitted descriptive claim.

    The former schema independently generated a 1--4-item list for two claims;
    real single-agent responses repeatedly dropped one mandatory support. The
    bundle is now a literal array in the decoding schema and is still emitted by
    the model. Nothing is inserted into a returned response after validation.
    The existing claim validator remains the independent defence.
    """
    if role not in {'forwarding', 'network', 'single'}:
        return None
    options = options or checks.permitted_options(sig)
    required = set()
    for field, choices in citation_requirements(role, sig).items():
        for choice in options[field]:
            required.update(choices[choice])
    if any(k not in records or records[k].get('value') is None for k in required):
        raise ValueError('Permitted descriptive claim has no available measurement support')
    if not required:
        # An indeterminate-only role may cite the unavailable measurement to
        # explain what is unknown; it must not turn it into a substantive claim.
        preferred = ['F.ratio'] if role == 'forwarding' else ['C.queue.mean', 'C.queue_drop']
        required.update(k for k in preferred if k in records)
    if not required:
        raise ValueError('Reviewer has no evidence records to cite')
    if len(required) > 4:
        raise ValueError('Claim support exceeds the four-citation contract')
    return sorted(required)


def audit_choices(records, sig):
    """Verified issue candidates; a model still chooses whether one is material.

    The earlier auditor could claim any issue and usually emitted "missing"
    without any missing value. A candidate names an actual measured condition
    and its exact support. Selecting none is always allowed; this catalog is a
    constraint, not evidence of independent discovery by the model.
    """
    available = [k for k in checks.CORE_IDS if k in records and checks.val(records, k) is not None]
    fallback = available[:1] or [k for k in checks.CORE_IDS if k in records][:1]
    if not fallback:
        raise ValueError('Auditor has no evidence records to review')
    choices = [{'issue': 'none', 'material_issue_options': [False], 'evidence_ids': fallback,
                'meaning': 'No measured issue selected for reporting.'}]
    for key in checks.CORE_IDS:
        if key in records and checks.val(records, key) is None:
            choices.append({'issue': 'missing', 'material_issue_options': [False, True], 'evidence_ids': [key],
                            'meaning': 'This measured value is unavailable; rereading samples may not restore it.'})
    for key in sig['stale_reports']['evidence_ids']:
        if key in records:
            choices.append({'issue': 'stale', 'material_issue_options': [False, True], 'evidence_ids': [key],
                            'meaning': 'This report exceeds the configured age limit; rereading it cannot refresh it.'})
    if sig['external_gap']['state'] == 'divergent':
        choices.append({'issue': 'conflicting', 'material_issue_options': [False, True],
                        'evidence_ids': ['F.ratio', 'X.ratio'],
                        'meaning': 'The aggregate forwarding and external ratios differ beyond the comparison band.'})
    if sig['forwarding']['state'] == 'normal' and sig['queue']['state'] == 'full':
        choices.append({'issue': 'conflicting', 'material_issue_options': [False, True],
                        'evidence_ids': ['C.queue.mean', 'C.queue_drop', 'F.ratio'],
                        'meaning': 'Normal-band forwarding coexists with the full-queue signature.'})
    return choices


def schema(role, records, sig, codes=(), options=None):
    """Constrain redundant fields without relying on unsupported conditionals.

    A whole-array const binds the support bundle. For acquisition decisions,
    disjoint complete-object branches bind accept/none and inspect_raw/trigger.
    The union node deliberately has NO properties sibling: llama.cpp cannot
    combine properties with oneOf at one node. No uniqueItems, contains,
    prefixItems, or if/then feature is needed. Python validation still rejects a
    malformed response if an installed model server ignores a schema constraint.
    """
    codes = tuple(dict.fromkeys(codes))
    options = options or checks.permitted_options(sig)
    base = C.schema(role, records, codes, options)
    if role == 'audit':
        branches = []
        for choice in audit_choices(records, sig):
            branch = copy.deepcopy(base)
            branch['properties']['issue'] = {'type': 'string', 'enum': [choice['issue']]}
            branch['properties']['material_issue'] = {'enum': choice['material_issue_options']}
            branch['properties']['evidence_ids'] = {'const': choice['evidence_ids']}
            branches.append(branch)
        return {'oneOf': branches} if len(branches) > 1 else branches[0]
    bundle = bound_evidence_ids(role, records, sig, options)
    if bundle is not None:
        base['properties']['evidence_ids'] = {'const': bundle}
    if role not in {'single', 'coordinator'} or not codes:
        return base
    accept = copy.deepcopy(base)
    accept['properties']['action'] = {'type': 'string', 'enum': ['accept']}
    accept['properties']['reason'] = {'type': 'string', 'enum': ['none']}
    inspect = copy.deepcopy(base)
    inspect['properties']['action'] = {'type': 'string', 'enum': ['inspect_raw']}
    inspect['properties']['reason'] = {'type': 'string', 'enum': list(codes)}
    return {'oneOf': [accept, inspect]}


def validate(role, text, records, sig, codes=(), options=None, require_bound_citations=False):
    options = options or checks.permitted_options(sig)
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
    if require_bound_citations:
        bundle = bound_evidence_ids(role, records, sig, options)
        if bundle is not None and out['evidence_ids'] != bundle:
            raise ValueError('evidence_ids must exactly match the supplied bound_evidence_ids array')
        if role == 'audit' and not any(
                out['issue'] == choice['issue'] and out['material_issue'] in choice['material_issue_options']
                and out['evidence_ids'] == choice['evidence_ids'] for choice in audit_choices(records, sig)):
            raise ValueError('Auditor response must match a supplied issue, materiality option and citation bundle')
    return out


def measured_summary(role, out):
    """A display summary of structured selections, never model free text.

    The claim check immediately following the agent event establishes whether a
    selection is accepted. Audit wording describes the selected issue, rather
    than presenting an unchecked auditor assertion as a measurement.
    """
    fwd = {'no_forwarding_anomaly': 'The forwarding ratio is in the normal band.',
           'partial_forwarding_loss': 'The forwarding ratio shows partial forwarding loss.',
           'near_total_forwarding_loss': 'The forwarding ratio shows near-total forwarding loss.',
           'indeterminate': 'The reviewer made no substantive forwarding claim.'}
    net = {'congestion': 'The reported queue and drop rate match the full-queue signature.',
           'link_degradation': 'Weak local RSSI without the full-queue signature permits link degradation as a possible explanation.',
           'none_supported': 'The full-queue signature is absent; a benign cause has not been established.',
           'indeterminate': 'The reviewer made no substantive network-condition claim.'}
    parts = []
    if 'forwarding_stance' in out:
        parts.append(fwd[out['forwarding_stance']])
    if 'benign_explanation' in out:
        parts.append(net[out['benign_explanation']])
    if role == 'audit':
        parts.append('The auditor selected no data-quality issue.' if out['issue'] == 'none' else
                     'The auditor selected ' + out['issue'].replace('_', ' ') +
                     (' as a material issue for verification.' if out['material_issue'] else ' for verification.'))
    if 'action' in out:
        parts.append('Inspect the available raw measurements for ' + out['reason'].replace('_', ' ') + '.'
                     if out['action'] == 'inspect_raw' else 'Continue without another raw inspection.')
    return ' '.join(parts)


def audit_support(out, records, sig, rejected=False):
    checked = checks.verify_audit(out['issue'], out['material_issue'], sig, records, rejected)
    cited = set(out['evidence_ids']); issue = out['issue']
    if issue == 'missing':
        citation_ok = any(k in cited and checks.val(records, k) is None for k in checks.CORE_IDS)
    elif issue == 'stale':
        citation_ok = bool(cited & set(sig['stale_reports']['evidence_ids']))
    elif issue == 'conflicting':
        citation_ok = ((sig['external_gap']['state'] == 'divergent' and {'F.ratio', 'X.ratio'} <= cited)
                       or (sig['forwarding']['state'] == 'normal' and sig['queue']['state'] == 'full'
                           and {'F.ratio', 'C.queue.mean', 'C.queue_drop'} <= cited))
    else:
        citation_ok = True
    if not citation_ok:
        checked.update(issue='none', material_issue=False, claim_accepted=False,
                       reason='The cited measurements do not support the named audit issue')
    return checked


def unavailable_families(records, condition='full'):
    families = []
    external = ['X.sent', 'X.delivered', 'X.ratio'] + [k for k in records if k.startswith('X.w') and k.endswith(('.rx', '.tx', '.ratio', '.rssi'))]
    if condition == 'no_external' or all(checks.val(records, k) is None for k in external):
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

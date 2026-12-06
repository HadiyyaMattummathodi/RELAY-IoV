"""v3 role contracts (plain JSON schema + explicit validators).

Why this replaces the v2 Review contract for the specialists:
  * v2 put `candidate` (a six-way class label) FIRST in the schema. With constrained decoding the
    model must commit to the label before writing any reasoning, and the saved traces show it
    emitted malicious_blackhole 100% of the time (2,400/2,400 specialist proposals) while its own
    free text often argued the opposite. Here the verdict field is LAST, after the cited evidence
    and the interpretation.
  * A specialist no longer chooses among six final classes it cannot fully observe. The
    forwarding specialist grades forwarding behaviour; the network specialist names a benign
    explanation (or none) - each with an explicit 'indeterminate' option.
  * Dict order is the schema's property order. Ollama versions that reorder properties would
    undo the first point, so relay/checks.py verifies every verdict against measurements anyway
    and the revalidation report measures verdict diversity per true class.
No pydantic dependency: validators below raise ValueError, which the workflow treats exactly
like the v2 invalid-output path (one bounded repair, then a recorded failure).
"""
import json
from .checks import FORWARDING_STANCES, NETWORK_EXPLANATIONS, AUDIT_ISSUES

MAX_TEXT = 400      # v3.0 used 260: 95% of real interpretations hit the cap and were cut off mid-sentence
TEXT = {'type': 'string', 'minLength': 1, 'maxLength': MAX_TEXT}


def _ids(allowed):
    return {'type': 'array', 'minItems': 1, 'maxItems': 4, 'items': {'type': 'string', 'enum': sorted(set(allowed))}}


def _enum(values):
    return {'type': 'string', 'enum': list(values)}


def schema(role, allowed_ids, trigger_codes=(), options=None):
    """`options` (from checks.permitted_options) restricts the verdict enums to what the measurements permit.
    `trigger_codes` empty => the ONLY legal action is 'accept' (v3.0 offered inspect_raw anyway, and 155/360
    single-reviewer runs failed with 'inspect_raw requires a trigger code'). Order matters: reason is emitted
    BEFORE action, so the model names the justification first."""
    ids, options = _ids(allowed_ids), options or {}
    fwd = _enum(options.get('forwarding_stance', FORWARDING_STANCES))
    net = _enum(options.get('benign_explanation', NETWORK_EXPLANATIONS))
    reason = _enum(list(trigger_codes) + ['none'])
    action = _enum(['accept', 'inspect_raw'] if trigger_codes else ['accept'])
    if role == 'forwarding':
        props = {'evidence_ids': ids, 'interpretation': TEXT, 'forwarding_stance': fwd}
    elif role == 'network':
        props = {'evidence_ids': ids, 'interpretation': TEXT, 'benign_explanation': net}
    elif role == 'audit':
        props = {'evidence_ids': ids, 'interpretation': TEXT, 'issue': _enum(AUDIT_ISSUES), 'material_issue': {'type': 'boolean'}}
    elif role == 'coordinator':
        props = {'evidence_ids': ids, 'interpretation': TEXT, 'reason': reason, 'action': action}
    elif role == 'single':
        props = {'evidence_ids': ids, 'interpretation': TEXT, 'forwarding_stance': fwd, 'benign_explanation': net, 'reason': reason, 'action': action}
    else:
        raise ValueError('unknown role ' + role)
    return {'type': 'object', 'properties': props, 'required': list(props), 'additionalProperties': False}


def validate(role, text, allowed_ids, trigger_codes=(), options=None):
    try:
        obj = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError('Not valid JSON: ' + str(exc)[:80])
    props = schema(role, allowed_ids, trigger_codes, options)['properties']
    if not isinstance(obj, dict) or set(obj) != set(props):
        raise ValueError('Fields must be exactly ' + ', '.join(props))
    for k, rule in props.items():
        v = obj[k]
        if rule['type'] == 'boolean':
            if not isinstance(v, bool): raise ValueError(k + ' must be boolean')
        elif rule['type'] == 'string':
            if not isinstance(v, str) or not v.strip(): raise ValueError(k + ' must be a non-empty string')
            if 'enum' in rule and v not in rule['enum']: raise ValueError(f'{k}={v!r} not allowed; choose one of {rule["enum"]}')
            if 'enum' not in rule and len(v) > MAX_TEXT: raise ValueError(k + ' is too long')
        elif rule['type'] == 'array':
            if not isinstance(v, list) or not 1 <= len(v) <= 4 or any(not isinstance(i, str) or i not in rule['items']['enum'] for i in v):
                raise ValueError('evidence_ids must hold 1-4 IDs from this role\'s view')
            if len(v) != len(set(v)):
                raise ValueError('evidence_ids must be distinct')
    if role in {'coordinator', 'single'} and obj['action'] == 'inspect_raw' and obj['reason'] == 'none':
        raise ValueError('inspect_raw requires one of the listed trigger codes as its reason')   # defence in depth
    return obj


COMMON = ('You review synthetic Internet-of-Vehicles monitoring evidence and return only the JSON required by the schema. '
          'Cite only supplied evidence IDs. Missing means unknown; use "indeterminate" when the cited evidence does not decide the question. '
          'Self-reports are unverified. Packet loss alone is not proof of malicious behaviour. '
          'Do not repeat numeric values in your interpretation (the interface renders them). Keep the interpretation to ONE complete sentence of at most 200 characters. '
          'A tool assessment (named states with the rules that produced them) is supplied; the schema offers only the options the measurements permit, so choose among them and explain your reasoning from the cited evidence. '
          'Reference ranges from DEVELOPMENT data (typical, not rules): forwarding ratio >=0.85 is normal, <=0.15 is near-total loss, '
          'values in between are partial loss, which both benign degradation and selective forwarding produce; '
          'the congestion signature (mean queue occupancy >=75% AND queue-drop >=50%) never occurs with malicious forwarding, but congestion without it is possible, so its absence does not rule congestion out; '
          'weak RSSI (<= -75 dBm) is common to link degradation AND malicious cases, so it supports link degradation only as a possibility.')
PROMPTS = {
    'forwarding': COMMON + ' Role: forwarding specialist. You see only forwarding counters and external delivery reports. '
                  'Choose forwarding_stance: no_forwarding_anomaly, partial_forwarding_loss, near_total_forwarding_loss or indeterminate. Write the interpretation first, the stance last.',
    'network': COMMON + ' Role: network-conditions specialist. You see only queue, RSSI, route-change and mobility evidence. '
               'Choose benign_explanation: congestion, link_degradation, none_supported (the conditions do not explain loss) or indeterminate. Write the interpretation first, the choice last.',
    'audit': COMMON + ' Role: evidence auditor. Judge whether the evidence is missing, stale, conflicting, or whether a specialist asserted an unsupported cause. '
             'material_issue means further inspection could change the diagnosis; it is not proof of an attack. Use issue "none" when nothing is wrong.',
    'coordinator': COMMON + ' Role: coordinator. You receive verified findings and a list of concrete recheck triggers. inspect_raw is allowed only when a listed trigger applies; '
                   'set reason to that trigger code. recheck_track_record gives what raw inspection achieved for each trigger on development data: request inspect_raw when the record shows it helped and your verified findings do not already resolve the trigger; otherwise choose accept with reason none. You do not choose the diagnosis; the arbitration rules gate the classifier proposal.',
    'single': COMMON + ' Role: single reviewer with all evidence. Give forwarding_stance and benign_explanation as the specialists would, then decide accept or inspect_raw '
              '(only when a listed trigger applies; put its code in reason). If recheck_triggers is empty, accept is the only allowed action and reason must be none. '
              'Use recheck_track_record when deciding. Write the interpretation first, verdict fields last.'}


# Optional prompt variant (config.json: "prompt_variant": "descriptive"). The default 'v3_1' is exactly what the 2,040-run validation used.
# Motivation: in the v3.1 traces 65% of malicious diagnoses carried specialist commentary arguing AGAINST malice (specialists see only part of the
# evidence and not the classifier proposal, yet they judged malice). 'descriptive' asks them to describe their own evidence only.
DESCRIPTIVE = (' You do not see the classifier proposal or the other evidence families. Describe only what YOUR evidence shows or does not show. '
               'Do not state, imply or rule out that the vehicle is malicious or benign overall; that judgement is made elsewhere.')


def prompt(role, variant='v3_1'):
    if variant not in {'v3_1', 'descriptive'}: raise ValueError('Unknown prompt_variant ' + str(variant))
    return PROMPTS[role] + (DESCRIPTIVE if variant == 'descriptive' and role in {'forwarding', 'network', 'audit'} else '')

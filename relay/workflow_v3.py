"""Arbitrated workflow (v3). Dispatched from Runner.run for systems starting with 'arb'.

Systems (all share the v2 evidence boundary; targets are never arguments here):
  arbitrated      forwarding + network specialists, auditor, coordinator; selective recheck; arbitration
  arb_no_recheck  same, raw inspection disabled (role/tool ablation)
  arb_single      ONE reviewer with all evidence, same triggers/recheck/arbitration (matched single-agent baseline)
  arb_no_agents   no LLM calls: deterministic checks + selective recheck + arbitration (isolates what the LLMs add)

What changed relative to v2 (see docs/V3_CHANGES.md):
  1. Specialist verdicts come AFTER their reasoning, use role-appropriate vocabularies, and are verified
     against the measurements; unsupported claims are rejected and logged.
  2. The coordinator no longer rechecks by default. A recheck needs a concrete trigger (low classifier margin or a
     measured contradiction); with no trigger the case is finalised without a coordinator call.
  2b. (v3.1) Agents see a tool assessment of named states and their schema offers only the options the measurements permit;
     with no recheck trigger the only legal coordinator/single action is 'accept' (fixes 155 single-reviewer failures).
  3. A constrained arbitration step may challenge the classifier proposal (only toward 'uncertain') and records the
     rule, evidence and agent claim responsible.
  4. The justification's factual part is rendered from measured values.
The missing-evidence-family abstention guard is unchanged and applied last.
"""
import copy
import time
from iov.evidence import Evidence
from iov.schemas import UNCERTAIN, group
from .common import now
from .features import compact_records, factual_summary, extract
from . import checks, arbitration, contracts_v3 as C

ARB_SYSTEMS = {'arbitrated', 'arb_no_recheck', 'arb_single', 'arb_no_agents'}


def run_arbitrated(runner, case, system, seed=42, on_event=None):
    if system not in ARB_SYSTEMS:
        raise ValueError('Unknown arbitrated system ' + system)
    cfg = runner.config
    acfg = {**arbitration.DEFAULTS, **cfg.get('arbitration', {})}
    start = time.perf_counter(); events = []; calls = tools = outputs = inputs = repairs = 0; callback_active = on_event
    trace = {'schema_version': 3, 'case_id': case.case_id, 'condition': case.condition, 'system': system, 'seed': seed,
             'created_at': now(), 'execution_status': 'failed', 'diagnosis': None, 'grouped_diagnosis': None,
             'backend': runner.backend, 'events': events, 'recheck_used': False, 'error': None,
             'facts': factual_summary(case),
             'class_ownership': 'Classifier proposes; evidence-constrained arbitration may only challenge (abstain); agents cannot create an accusation.'}
    e = Evidence(case, cfg['stale_report_seconds'])
    records = compact_records(case)

    def event(kind, name, output):
        nonlocal callback_active
        v = {'sequence': len(events) + 1, 'kind': kind, 'name': name, 'output': copy.deepcopy(output)}; events.append(v)   # snapshot: later mutation must not rewrite history
        if callback_active:
            try: callback_active(copy.deepcopy(v))
            except Exception as exc:
                callback_active = None
                events.append({'sequence': len(events) + 1, 'kind': 'observer_error', 'name': 'event_callback',
                               'output': {'error': type(exc).__name__ + ': ' + str(exc)[:300], 'policy': 'Callback disabled; diagnosis and stored trace continue.'}})

    def usage(u):
        nonlocal outputs, inputs
        outputs += int(u.get('output_tokens', 0)); inputs += int(u.get('input_tokens', 0))

    def toolcall(name, fn):
        nonlocal tools
        if tools >= cfg['max_tool_calls']: raise RuntimeError('Tool-call budget reached')
        tools += 1; result = fn(); event('tool', name, result); return result

    def diagnose(detailed=False):
        nonlocal calls, tools
        if runner.backend == 'telemetry':
            return toolcall('learned_diagnosis_' + ('detail' if detailed else 'summary'), lambda: runner.tool.predict(case, detailed))
        if calls >= cfg['max_model_calls'] or tools >= cfg['max_tool_calls']: raise RuntimeError('Budget reached')
        tools += 1; calls += 1
        result, u = runner.client.classify(case, detailed, adapted=runner.backend == 'adapted'); usage(u)
        event('model_usage', 'diagnostic_classifier', u); event('tool', runner.backend + '_diagnosis', result)
        if not result.get('diagnosis'): raise ValueError(result.get('error', 'Invalid classifier output'))
        return result

    def agent(role, payload, allowed, codes=(), options=None):
        nonlocal calls, repairs
        allowed_ids = sorted(set(allowed)); attempt = 0
        while True:
            if calls >= cfg['max_model_calls'] or outputs >= cfg['total_output_budget']: raise RuntimeError('Model/output budget reached')
            calls += 1
            text, u = runner.client.review(C.prompt(role, cfg.get('prompt_variant', 'v3_1')), payload, C.schema(role, allowed_ids, codes, options), seed + calls * 1009,
                                           min(cfg['max_output_tokens'], cfg['total_output_budget'] - outputs))
            usage(u); event('model_usage', role, u)
            try:
                if u.get('done_reason') == 'length': raise ValueError('Review response hit its token limit')
                out = C.validate(role, text, allowed_ids, codes, options); event('agent', role, out); return out
            except ValueError as exc:
                event('validation_error', role, {'error': str(exc)[:400], 'response': text[:1500]})
                if repairs >= 1 or attempt >= 1: raise
                repairs += 1; attempt += 1
                payload = {**payload, 'allowed_evidence_ids': allowed_ids, 'repair_instruction': 'Return a complete valid object. ' + str(exc)[:180]}

    claims, interpretations, verified_network, rejected = {}, [], None, False
    try:
        proposal = diagnose()
        sig = toolcall('compute_verified_signals', lambda: checks.signals(records))
        triggers = arbitration.recheck_triggers(proposal, sig, acfg)
        options = checks.permitted_options(sig)
        record = arbitration.track_record([t['code'] for t in triggers])
        codes = [t['code'] for t in triggers]
        event('decision', 'recheck_triggers', {'triggers': triggers, 'rule': 'A recheck requires at least one concrete trigger.'})
        recheck_allowed = system != 'arb_no_recheck'
        want_recheck = False

        if system == 'arb_no_agents':
            want_recheck = bool(triggers)
        else:
            fwd_view = toolcall('summarise_forwarding', lambda: compact_records(case, ['forwarding', 'external', 'quality']))
            net_view = toolcall('inspect_conditions', lambda: compact_records(case, ['conditions', 'quality']))
            if system == 'arb_single':
                r = agent('single', {'evidence': records, 'tool_assessment': checks.assessment(sig, ['forwarding', 'queue', 'link', 'external_gap']),
                                     'proposal': {'label': proposal['diagnosis'], 'margin': proposal.get('margin')},
                                     'recheck_triggers': triggers, 'recheck_track_record': record, 'rechecked': False,
                                     'raw_tool_enabled': recheck_allowed}, records, codes, options)
                fa, na = r['forwarding_stance'], r['benign_explanation']; interpretations += [r['interpretation']]
                want_recheck = r['action'] == 'inspect_raw' and bool(triggers) and r['reason'] in codes
                reviews = {'single': r}
            else:
                a = agent('forwarding', {'evidence': fwd_view, 'tool_assessment': checks.assessment(sig, ['forwarding', 'external_gap'])}, fwd_view, (), options)
                b = agent('network', {'evidence': net_view, 'tool_assessment': checks.assessment(sig, ['queue', 'link'])}, net_view, (), options)
                fa, na = a['forwarding_stance'], b['benign_explanation']; interpretations += [a['interpretation'], b['interpretation']]
                reviews = {'forwarding': a, 'network': b}
            okf, eff_f, why_f = checks.verify_forwarding(fa, sig)
            okn, eff_n, why_n = checks.verify_network(na, sig)
            claims = {'forwarding': {'claimed': fa, 'accepted': okf, 'effective': eff_f, 'rejection_reason': why_f, 'cited': reviews.get('forwarding', reviews.get('single'))['evidence_ids']},
                      'network': {'claimed': na, 'accepted': okn, 'effective': eff_n, 'rejection_reason': why_n, 'cited': reviews.get('network', reviews.get('single'))['evidence_ids']}}
            rejected = not (okf and okn)
            event('claim_check', 'specialist_claims', claims)
            verified_network = na if okn else None
            if system != 'arb_single':
                au = agent('audit', {'evidence': records, 'forwarding_review': reviews['forwarding'], 'network_review': reviews['network']}, records)
                eff_audit = checks.verify_audit(au['issue'], au['material_issue'], sig, records, rejected)
                claims['audit'] = {'claimed': au['issue'], 'material_claimed': au['material_issue'], **eff_audit}
                event('claim_check', 'audit_claim', claims['audit']); interpretations.append(au['interpretation'])
                if triggers:
                    co = agent('coordinator', {'evidence': records, 'proposal': {'label': proposal['diagnosis'], 'margin': proposal.get('margin')},
                                               'verified_findings': {'forwarding': eff_f, 'network': eff_n, 'audit_issue': eff_audit['issue']},
                                               'recheck_triggers': triggers, 'recheck_track_record': record, 'rechecked': False, 'raw_tool_enabled': recheck_allowed}, records, codes if recheck_allowed else ())
                    want_recheck = co['action'] == 'inspect_raw' and co['reason'] in codes
                    interpretations.append(co['interpretation'])
                else:
                    event('decision', 'coordinator_skipped', {'reason': 'No configured recheck trigger; retain the proposal subject to arbitration and availability checks.'})

        before = proposal['diagnosis']
        if want_recheck and recheck_allowed:
            trace['recheck_used'] = True
            detail = toolcall('inspect_raw', lambda: {'triggers': codes,
                'additional_features': {k: v for k, v in extract(case, True).items() if k.startswith('D.')},
                'raw_series_available': sorted(k for k in e.raw if k.endswith('.raw')),
                'note': 'The detailed classifier consumes all additional features regardless of which trigger fired.'})
            proposal = diagnose(True)
            event('decision', 'recheck_outcome', {'before': before, 'after': proposal['diagnosis'], 'changed': before != proposal['diagnosis']})
        elif want_recheck:
            event('ablation', 'recheck_disabled', {'requested': True})

        decision_arb = arbitration.arbitrate(proposal, sig, verified_network, acfg)
        event('arbitration', 'constrained_arbitration', decision_arb)
        final = decision_arb['final_diagnosis']
        proposal_out = {**proposal, 'diagnosis': final, 'classifier_diagnosis': decision_arb['original_diagnosis']}
        if case.condition in {'no_external', 'no_conditions'}:
            event('quality_guard', 'missing_family', {'policy': 'Abstain when an entire trained evidence family is removed.'})
            proposal_out = {**proposal_out, 'diagnosis': UNCERTAIN, 'quality_guard': case.condition}
        trace.update(execution_status='ok', diagnosis=proposal_out['diagnosis'], grouped_diagnosis=group(proposal_out['diagnosis']),
                     proposal=proposal_out, arbitration=decision_arb, claims=claims, signals=sig, permitted_options=options, recheck_triggers=triggers,
                     recheck_reason=codes if trace['recheck_used'] else None, specialist_claim_rejected=rejected)
        grounded = arbitration.grounded_justification(decision_arb, sig, trace['recheck_used'], interpretations, proposal_out.get('quality_guard'))
        refs = sorted({i for r in decision_arb['rules_fired'] for i in r['evidence_ids']} |
                      {'F.ratio', 'C.queue.mean', 'C.queue_drop', 'Q.local_rssi.mean'})
        trace['decision'] = {'diagnosis': proposal_out['diagnosis'],
            'uncertainty': 'abstained' if proposal_out['diagnosis'] == UNCERTAIN else 'substantive; classifier margin is not a calibrated probability',
            'supporting_evidence_ids': refs[:10], 'agent_disagreement': bool(rejected or decision_arb['overridden']),
            'justification': grounded['outcome'] + ' ' + ' '.join(grounded['observed_facts']), 'grounded_justification': grounded,
            'aggregation_rule': 'Classifier proposes; verified-evidence arbitration may only challenge toward insufficient evidence; missing-family guard may abstain.',
            'limitations': ['Synthetic generator limits generalization.', 'Aggregate counters do not authenticate packet matching.',
                            'LLM interpretations are unverified hypotheses; only claims that pass the evidence check influence the decision.']}
    except Exception as exc:
        trace.update(execution_status='failed', diagnosis=None, grouped_diagnosis=None)
        trace['error'] = type(exc).__name__ + ': ' + str(exc)[:700]; event('failure', system, {'error': trace['error']})
    trace.update(runtime_seconds=time.perf_counter() - start, model_calls=calls, tool_calls=tools,
                 input_tokens=inputs, output_tokens=outputs, repairs=repairs, model_api_cost_usd=0)
    return trace

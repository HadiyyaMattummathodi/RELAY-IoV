"""A versioned, evidence-grounded workflow with matched role/tool ablations.

New inference must be validated locally. Historical V3.1 scores do not measure it.
No data from a held-out target enters this module. No new classifier is trained.
"""
import copy
import time
from iov.evidence import Evidence
from iov.schemas import LABELS, UNCERTAIN, group
from .common import now
from .features import extract, factual_summary, physical_flags
from . import arbitration, checks, reviewed as R


def run_reviewed(runner, case, system, seed=42, on_event=None):
    if system not in R.SYSTEMS: raise ValueError('Unknown reviewed system ' + system)
    cfg = runner.config
    started = time.perf_counter(); calls = tools = inputs = outputs = repairs = 0
    events = []; callback_active = on_event
    trace = {'schema_version': 4, 'policy_version': R.VERSION, 'case_id': case.case_id,
             'condition': case.condition, 'system': system, 'seed': seed, 'created_at': now(),
             'execution_status': 'failed', 'diagnosis': None, 'grouped_diagnosis': None,
             'backend': runner.backend, 'events': events, 'recheck_used': False, 'error': None,
             'evaluation_status': 'Evaluation scope is determined by the recorded run plan and data partition; historical results do not measure this policy.',
             'class_ownership': 'Learned classifier owns the diagnosis; reviewers control one evidence inspection. Empirical signatures are review flags, not label vetoes.'}

    def event(kind, name, output):
        nonlocal callback_active
        item = {'sequence': len(events) + 1, 'kind': kind, 'name': name, 'output': copy.deepcopy(output)}
        events.append(item)
        if callback_active:
            try: callback_active(copy.deepcopy(item))
            except Exception as exc:
                callback_active = None
                events.append({'sequence': len(events) + 1, 'kind': 'observer_error', 'name': 'event_callback',
                               'output': {'error': type(exc).__name__ + ': ' + str(exc)[:300], 'policy': 'Callback disabled; diagnosis and stored trace continue.'}})

    def tool(name, fn):
        nonlocal tools
        if tools >= cfg['max_tool_calls']: raise RuntimeError('Tool-call budget reached')
        tools += 1; result = fn(); event('tool', name, result); return result

    def usage(u):
        nonlocal inputs, outputs
        inputs += int(u.get('input_tokens', 0)); outputs += int(u.get('output_tokens', 0))
        if outputs > cfg['total_output_budget']: raise RuntimeError('Model exceeded total output-token budget')

    def diagnose(detailed=False):
        nonlocal calls, tools
        if runner.backend == 'telemetry':
            result = tool('learned_diagnosis_' + ('detail' if detailed else 'summary'), lambda: runner.tool.predict(case, detailed))
        else:
            if calls >= cfg['max_model_calls'] or tools >= cfg['max_tool_calls'] or outputs >= cfg['total_output_budget']:
                raise RuntimeError('Model/tool/output budget reached')
            calls += 1; tools += 1
            result, u = runner.client.classify(case, detailed, adapted=runner.backend == 'adapted')
            usage(u); event('model_usage', 'diagnostic_classifier', u); event('tool', runner.backend + '_diagnosis', result)
        if result.get('diagnosis') not in LABELS: raise ValueError('Classifier returned an invalid diagnosis')
        return result

    def agent(role, payload, records, sig, codes=(), options=None):
        nonlocal calls, repairs
        payload = {**payload, 'evidence': records, 'citation_requirements': R.citation_requirements(role, sig)}
        bundle = R.bound_evidence_ids(role, records, sig, options)
        if bundle is not None:
            payload['bound_evidence_ids'] = bundle
        if role == 'audit':
            payload['audit_choices'] = R.audit_choices(records, sig)
        if role in {'single', 'coordinator'}:
            payload['allowed_decisions'] = [{'action': 'accept', 'reason': 'none'}] + [
                {'action': 'inspect_raw', 'reason': code} for code in codes]
        response_schema = R.schema(role, records, sig, codes, options)
        for attempt in range(2):
            if calls >= cfg['max_model_calls'] or outputs >= cfg['total_output_budget']:
                raise RuntimeError('Model/output budget reached')
            calls += 1
            text, u = runner.client.review(R.PROMPTS[role], payload, response_schema,
                    seed + calls * 1009, min(cfg['max_output_tokens'], cfg['total_output_budget'] - outputs))
            usage(u); event('model_usage', role, u)
            try:
                if u.get('done_reason') == 'length': raise ValueError('Review response hit its token limit')
                answer = R.validate(role, text, records, sig, codes, options, require_bound_citations=True)
                answer = {**answer, 'structured_summary': R.measured_summary(role, answer),
                          'summary_origin': 'deterministic rendering of structured selections',
                          'citation_policy': ('schema-bound measurement support; emitted by the model'
                                              if bundle is not None or role == 'audit' else 'model-selected citations; checked independently'),
                          'commentary_status': 'unverified model commentary'}
                event('agent', role, answer)
                return answer
            except ValueError as exc:
                event('validation_error', role, {'error': str(exc), 'response': text[:1500]})
                if repairs >= 1 or attempt: raise
                repairs += 1
                payload = {**payload, 'repair_instruction': 'Return a complete valid object. ' + str(exc), 'allowed_evidence_ids': sorted(records)}

    try:
        evidence = Evidence(case, cfg['stale_report_seconds'])
        records = {k: {'value': v['value'], 'unit': v['unit']} for k, v in evidence.records.items()
                   if not k.startswith('H.') and k != 'C.willingness'}
        records['Q.flags']['value'] = physical_flags(records['Q.flags']['value'])
        trace['facts'] = factual_summary(case)
        proposal = diagnose()
        thresholds = {**checks.THRESHOLDS, 'stale_seconds': cfg['stale_report_seconds']}
        sig = tool('compute_verified_signals', lambda: checks.signals(records, thresholds))
        options = checks.permitted_options(sig)
        acfg = {**arbitration.DEFAULTS, **cfg.get('arbitration', {})}
        triggers = arbitration.recheck_triggers(proposal, sig, acfg)
        raw = {k: v for k, v in evidence.raw.items() if k.endswith('.raw') and isinstance(v, list) and v}
        missing = R.unavailable_families(records, case.condition)
        raw_enabled = bool(raw) and system != 'reviewed_no_recheck' and not missing
        claims, reviews, comments = {}, {}, []
        recheck = False; selected_reason = None
        if missing:
            event('quality_guard', 'missing_family', {'families': missing,
                  'policy': 'Whole evidence family absent; the fitted full-evidence model is outside its supported input conditions.'})
        elif system == 'reviewed_no_agents':
            recheck = bool(triggers) and raw_enabled
            selected_reason = 'deterministic_any_available_trigger' if recheck else None
        else:
            if system == 'reviewed_single':
                codes = [t['code'] for t in triggers] if raw_enabled else []
                a = agent('single', {'classifier_assessment': R.reviewer_proposal(proposal), 'tool_assessment': checks.assessment(sig, ['forwarding', 'queue', 'link', 'external_gap']),
                           'recheck_triggers': triggers, 'recheck_track_record': arbitration.track_record(codes),
                           'available_raw_series': sorted(raw),
                           'raw_tool_enabled': raw_enabled, 'rechecked': False}, records, sig, codes, options)
                reviews['single'] = a; fa = a['forwarding_stance']; na = a['benign_explanation']
                recheck = a['action'] == 'inspect_raw'
                selected_reason = a['reason'] if recheck else None
            else:
                fwd = tool('summarise_forwarding', lambda: {k: v for k, v in records.items() if evidence.records[k]['group'] in ['forwarding', 'external', 'quality']})
                net = tool('inspect_conditions', lambda: {k: v for k, v in records.items() if evidence.records[k]['group'] in ['conditions', 'quality']})
                a = agent('forwarding', {'tool_assessment': checks.assessment(sig, ['forwarding', 'external_gap'])}, fwd, sig, options=options)
                b = agent('network', {'tool_assessment': checks.assessment(sig, ['queue', 'link'])}, net, sig, options=options)
                reviews.update(forwarding=a, network=b); fa = a['forwarding_stance']; na = b['benign_explanation']
            okf, efff, whyf = checks.verify_forwarding(fa, sig)
            okn, effn, whyn = checks.verify_network(na, sig)
            claims = {'forwarding': {'claimed': fa, 'accepted': okf, 'effective': efff, 'rejection_reason': whyf,
                                    'cited': reviews.get('forwarding', reviews.get('single'))['evidence_ids']},
                      'network': {'claimed': na, 'accepted': okn, 'effective': effn, 'rejection_reason': whyn,
                                  'cited': reviews.get('network', reviews.get('single'))['evidence_ids']}}
            event('claim_check', 'specialist_claims', claims)
            if system != 'reviewed_single':
                audit = agent('audit', {
                    'forwarding_review': {k: a[k] for k in ('forwarding_stance', 'evidence_ids')},
                    'network_review': {k: b[k] for k in ('benign_explanation', 'evidence_ids')},
                    'claim_checks': claims}, records, sig)
                effective = R.audit_support(audit, records, sig, not (okf and okn))
                claims['audit'] = {'claimed': audit['issue'], 'material_claimed': audit['material_issue'], **effective}
                reviews['audit'] = audit; event('claim_check', 'audit_claim', claims['audit'])
                # Staleness cannot be repaired by rereading old samples. A measured conflict
                # can justify inspecting available conditions, without fabricating packet timing.
                if effective['material_issue'] and effective['issue'] == 'conflicting' and raw_enabled:
                    triggers.append({'code': 'auditor_verified_conflict', 'detail': 'Auditor identified and cited a measured conflict; raw conditions can provide context, not authenticate packet matching.', 'evidence_ids': audit['evidence_ids']})
                if triggers:
                    codes = [t['code'] for t in triggers] if raw_enabled else []
                    co = agent('coordinator', {'classifier_assessment': R.reviewer_proposal(proposal), 'verified_findings': claims, 'recheck_triggers': triggers,
                               'recheck_track_record': arbitration.track_record(codes), 'raw_tool_enabled': raw_enabled,
                               'available_raw_series': sorted(raw), 'rechecked': False}, records, sig, codes)
                    reviews['coordinator'] = co; recheck = co['action'] == 'inspect_raw'
                    selected_reason = co['reason'] if recheck else None
                else:
                    event('decision', 'coordinator_skipped', {'reason': 'No configured or verified-auditor recheck trigger.'})
        event('decision', 'recheck_triggers', {'triggers': triggers, 'raw_tool_enabled': raw_enabled,
              'available_raw_series': sorted(raw), 'forwarding_packet_timeline_available': False})
        before = proposal['diagnosis']
        if recheck and raw_enabled:
            trace['recheck_used'] = True
            detail = tool('inspect_raw', lambda: {'samples': raw,
                'additional_features': {k: v for k, v in extract(case, True).items() if k.startswith('D.')},
                'note': 'Only actual queue/RSSI/mobility samples and valid derived features. Aggregate forwarding counters have no packet-level time series.'})
            proposal = diagnose(True)
            event('decision', 'recheck_outcome', {'before': before, 'after': proposal['diagnosis'], 'changed': before != proposal['diagnosis']})
            if system != 'reviewed_no_agents':
                detail_records = {**records, **{k: {'value': v, 'unit': 'raw samples'} for k, v in detail['samples'].items()},
                                  **{k: {'value': v, 'unit': 'derived'} for k, v in detail['additional_features'].items()}}
                role = 'single' if system == 'reviewed_single' else 'coordinator'
                after = agent(role, {'classifier_assessment': R.reviewer_proposal(proposal), 'raw_inspection': detail, 'rechecked': True,
                              'raw_tool_enabled': False, 'recheck_triggers': [], 'verified_findings': claims}, detail_records, sig, (), options)
                reviews['post_inspection'] = after
                event('decision', 'inspection_closed', {'reason': 'The one permitted raw inspection is complete; another is unrepresentable in the schema.'})
        old_rules = arbitration.arbitrate(proposal, sig, claims.get('network', {}).get('effective'), acfg)
        decision = R.review_decision(proposal, old_rules, missing)
        event('arbitration', 'evidence_review_policy', decision)
        final = decision['final_diagnosis']
        for role, review in reviews.items():
            comments.append({'role': role, 'text': review['interpretation'], 'status': 'unverified model commentary',
                             'structured_summary': review['structured_summary'],
                             'triage_flags': R.commentary_flags(review['interpretation'])})
        observed = arbitration.grounded_justification({**decision, 'overridden': False}, sig, trace['recheck_used'], [])['observed_facts']
        outcome = ('The selected ' + ('detail' if trace['recheck_used'] else 'summary') + ' classifier proposed ' + proposal['diagnosis'] + '. ')
        outcome += ('The final result is insufficient evidence because these evidence families are unavailable: ' + ', '.join(missing) + '.'
                    if missing else 'The proposal is retained. Descriptive review flags do not establish a different diagnosis.')
        ids = [f['evidence_id'] for f in trace['facts'] if f['value'] is not None]
        trace.update(execution_status='ok', diagnosis=final, grouped_diagnosis=group(final),
                     proposal={**proposal, 'diagnosis': final, 'classifier_diagnosis': proposal['diagnosis'],
                               **({'quality_guard': ', '.join(missing)} if missing else {})},
                     arbitration=decision, signals=sig, claims=claims, permitted_options=options,
                     recheck_triggers=triggers, recheck_reason=selected_reason if trace['recheck_used'] else None,
                     specialist_claim_rejected=any(not c.get('accepted', c.get('claim_accepted', True)) for c in claims.values()),
                     agent_commentary=comments,
                     decision={'diagnosis': final, 'uncertainty': 'abstained' if final == UNCERTAIN else 'substantive; classifier score is not a calibrated probability',
                        'supporting_evidence_ids': ids[:10],
                        'agent_disagreement': False, 'agent_disagreement_applicable': False,
                        'agent_disagreement_note': 'Reviewers have different descriptive tasks and do not vote on a common class label.',
                        'descriptive_review_flags_present': bool(old_rules['rules_fired']),
                        'justification': outcome + ' ' + ' '.join(observed),
                        'grounded_justification': {'outcome': outcome, 'observed_facts': observed,
                            'interpretation_hypotheses': [arbitration.clean_sentence(c['text']) for c in comments],
                            'note': 'Facts come from measurements; separate model commentary is unverified and never used as a measured fact.'},
                        'aggregation_rule': decision['permitted_change'],
                        'limitations': ['Synthetic data; no real-vehicle deployment validation.',
                                        'Aggregate counters do not authenticate packet matching or intent.',
                                        'A successful individual execution does not establish diagnostic accuracy or a benefit from review.']})
    except Exception as exc:
        trace.update(execution_status='failed', diagnosis=None, grouped_diagnosis=None,
                     error=type(exc).__name__ + ': ' + str(exc)[:700])
        event('failure', system, {'error': trace['error']})
    trace.update(runtime_seconds=time.perf_counter() - started, model_calls=calls, tool_calls=tools,
                 input_tokens=inputs, output_tokens=outputs, repairs=repairs, model_api_cost_usd=0)
    return trace

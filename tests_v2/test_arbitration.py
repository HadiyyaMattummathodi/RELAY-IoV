"""Regression tests for the v3 fixes (specialist collapse, arbitration, selective recheck, grounded text).

Runs on CPU with no Ollama: the classifier is replayed from the saved validation CSVs and the LLM roles are
scripted. Live-model behaviour is measured by `python -m relay revalidate`, not here.
"""
import json
import unittest
import numpy as np
import pandas as pd
from iov.data import load_dataset, masked
from iov.schemas import LABELS, UNCERTAIN, group
from relay.common import ROOT, read
from relay import checks, arbitration, contracts_v3 as C
from relay.features import compact_records
from relay.workflow import Runner
from relay.revised import collapse_report, summarize, rule_effectiveness, paired_vs_baseline


class CsvTool:
    """Replays the saved validation-set classifier outputs (same scores/margins the real tool produced)."""
    def __init__(self, cases):
        self.index = {c.case_id: i for i, c in enumerate(cases)}
        self.view = {}
        for v in ['summary', 'detail']:
            df = pd.read_csv(ROOT / f'artifacts/learned/{v}_validation.csv')
            self.view[v] = (df, df[['score_' + l for l in LABELS]].values)

    def predict(self, case, detailed=False):
        v = 'detail' if detailed else 'summary'; df, S = self.view[v]; i = self.index[case.case_id]
        order = np.argsort(-S[i])
        return {'diagnosis': LABELS[order[0]], 'scores': {l: float(S[i][k]) for k, l in enumerate(LABELS)},
                'margin': float(S[i][order[0]] - S[i][order[1]]), 'view': v, 'score_kind': 'replayed saved validation output'}


class Scripted:
    """Scripted LLM. `mode`: 'collapsed' (always the v2 failure pattern), 'oracle' (claims follow the measurements)."""
    def __init__(self, mode='oracle', coordinator='inspect_when_possible'):
        self.mode, self.coordinator, self.calls, self.payloads = mode, coordinator, 0, []

    def review(self, system, payload, schema, seed, max_tokens):
        self.calls += 1; self.payloads.append((tuple(schema['properties']), payload)); props = schema['properties']; ids = list(payload['evidence'])[:1]
        r = {'evidence_ids': ids, 'interpretation': 'Scripted review.'}
        sig = checks.signals(payload['evidence'])
        if 'forwarding_stance' in props:
            enum = props['forwarding_stance']['enum']
            r['forwarding_stance'] = enum[0]
        if 'benign_explanation' in props:
            enum = props['benign_explanation']['enum']                      # a constrained decoder can only emit offered options
            if self.mode == 'collapsed': r['benign_explanation'] = 'none_supported' if 'none_supported' in enum else enum[0]
            else: r['benign_explanation'] = next((o for o in ['congestion', 'link_degradation', 'none_supported'] if o in enum), 'indeterminate')
        if 'issue' in props: r.update(issue='none', material_issue=False)
        if 'action' in props:
            codes = [c for c in props['reason']['enum'] if c != 'none']
            if self.coordinator == 'always_inspect': r.update(action='inspect_raw', reason='none')        # the v3.0 single-agent failure pattern
            elif codes and self.coordinator == 'inspect_when_possible': r.update(action='inspect_raw', reason=codes[0])
            elif 'inspect_raw' in props['action']['enum'] and self.coordinator == 'constrained_decoder': r.update(action='inspect_raw', reason='none')
            else: r.update(action='accept', reason='none')
        return json.dumps({k: r[k] for k in props}), {'input_tokens': 10, 'output_tokens': 20, 'done_reason': 'stop'}


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases, cls.targets = load_dataset(ROOT / 'monitoring-dataset/medium_validation_sft.jsonl')
        cls.cfg = read(ROOT / 'config.json'); cls.tool = CsvTool(cls.cases)
        cls.by_label = {l: [i for i, t in enumerate(cls.targets) if t.label == l] for l in LABELS}

    def run_case(self, i, system, client=None, case=None):
        t = Runner(self.cfg, self.tool, client or Scripted(), 'telemetry', threshold=.8).run(case or self.cases[i], system, 42)
        t['reference'] = {'label': self.targets[i].label, 'split': 'validation', 'index': i, 'sample_id': str(i), 'session': str(i)}
        return t


class SpecialistTests(Base):
    def test_verdict_field_is_last_and_vocabularies_are_role_specific(self):
        for role, last in [('forwarding', 'forwarding_stance'), ('network', 'benign_explanation')]:
            s = C.schema(role, ['F.ratio'])
            self.assertEqual(list(s['properties'])[-1], last); self.assertLess(list(s['properties']).index('interpretation'), list(s['properties']).index(last))
        self.assertNotIn('candidate', C.schema('forwarding', ['F.ratio'])['properties'])
        self.assertIn('indeterminate', C.schema('network', ['F.ratio'])['properties']['benign_explanation']['enum'])

    def test_permitted_options_follow_the_measurements(self):
        rec = lambda f, qm, qd, rssi: {k: {'value': v} for k, v in {'F.ratio': f, 'X.ratio': f, 'C.queue.mean': qm, 'C.queue_drop': qd, 'Q.local_rssi.mean': rssi, 'Q.flags': []}.items()}
        o = checks.permitted_options(checks.signals(rec(.95, 20, 3, -60)))
        self.assertEqual(o['forwarding_stance'], ['no_forwarding_anomaly', 'indeterminate']); self.assertEqual(o['benign_explanation'], ['none_supported', 'indeterminate'])
        self.assertEqual(checks.permitted_options(checks.signals(rec(.5, 20, 3, -80)))['benign_explanation'], ['link_degradation', 'none_supported', 'indeterminate'])
        self.assertEqual(checks.permitted_options(checks.signals(rec(.5, 90, 70, -60)))['benign_explanation'], ['congestion', 'indeterminate'])
        self.assertEqual(checks.permitted_options(checks.signals(rec(.05, 20, 3, -60)))['forwarding_stance'], ['near_total_forwarding_loss', 'indeterminate'])

    def test_unsupported_claims_are_unrepresentable_and_still_caught_if_bypassed(self):
        """v2 failure mode: the same verdict for every class. Out-of-evidence verdicts are neither offered nor accepted."""
        rejected = 0
        for l in LABELS:
            for k in range(6):
                case = self.cases[self.by_label[l][k]]; sig = checks.signals(compact_records(case)); opts = checks.permitted_options(sig)
                self.assertIn('indeterminate', opts['forwarding_stance'])
                ok, eff, _ = checks.verify_forwarding('near_total_forwarding_loss', sig)       # the v2 collapsed verdict
                okn, _, _ = checks.verify_network('none_supported', sig)
                rejected += (not ok) + (not okn)
                body = {'evidence_ids': ['F.ratio'], 'interpretation': 'x', 'forwarding_stance': 'near_total_forwarding_loss'}
                if 'near_total_forwarding_loss' not in opts['forwarding_stance']:
                    with self.assertRaises(ValueError): C.validate('forwarding', json.dumps(body), ['F.ratio'], (), opts)
                    self.assertFalse(ok)
        self.assertGreater(rejected, 10)

    def test_collapse_monitor_flags_a_constant_verdict_and_passes_diverse_ones(self):
        def fake(label, claim, role='forwarding'):
            return {'system': 'arbitrated', 'reference': {'label': label}, 'claims': {'forwarding': {'claimed': claim, 'accepted': True}, 'network': {'claimed': claim, 'accepted': True}}}
        const = [fake(l, 'near_total_forwarding_loss') for l in LABELS for _ in range(5)]
        self.assertTrue(collapse_report(const)['forwarding']['collapsed'])
        div = [fake(l, c) for l, c in zip(LABELS * 5, ['no_forwarding_anomaly', 'partial_forwarding_loss', 'partial_forwarding_loss', 'near_total_forwarding_loss', 'partial_forwarding_loss', 'indeterminate'] * 5)]
        self.assertFalse(collapse_report(div)['forwarding']['collapsed'])

    def test_evidence_supported_specialists_differ_across_classes_and_are_accepted(self):
        traces = [self.run_case(self.by_label[l][k], 'arbitrated', Scripted('oracle')) for l in LABELS for k in range(6)]
        self.assertTrue(all(t['execution_status'] == 'ok' for t in traces)); self.assertFalse(any(t['specialist_claim_rejected'] for t in traces))
        rep = collapse_report(traces)
        self.assertFalse(rep['forwarding']['collapsed']); self.assertFalse(rep['network']['collapsed'])
        by = rep['forwarding']['claimed_by_true_class']
        self.assertNotEqual(set(by['honest_normal']), set(by['malicious_blackhole']))
        self.assertIn('congestion', rep['network']['claimed_by_true_class']['honest_congestion_full_queue'])

    def test_specialists_receive_the_tool_assessment(self):
        c = Scripted('oracle'); self.run_case(self.by_label['honest_normal'][0], 'arbitrated', c)
        got = {tuple(sorted(p['tool_assessment'])) for names, p in c.payloads if 'tool_assessment' in p}
        self.assertIn(('external_gap', 'forwarding'), got); self.assertIn(('link', 'queue'), got)

    def test_unsupported_benign_claim_has_no_effect_on_arbitration(self):
        sig = checks.signals({'F.ratio': {'value': .4}, 'X.ratio': {'value': .4}, 'C.queue.mean': {'value': 10}, 'C.queue_drop': {'value': 5}, 'Q.local_rssi.mean': {'value': -60}, 'Q.flags': {'value': []}})
        ok, eff, why = checks.verify_network('link_degradation', sig)
        self.assertFalse(ok); self.assertEqual(eff, 'indeterminate'); self.assertTrue(why)
        self.assertFalse(checks.verify_network('congestion', sig)[0])

    def test_audit_issue_requires_data(self):
        recs = {k: {'value': v} for k, v in {'F.ratio': .5, 'X.ratio': .5, 'C.queue.mean': 10, 'C.queue_drop': 5, 'Q.local_rssi.mean': -60, 'Q.flags': []}.items()}
        sig = checks.signals(recs)
        self.assertFalse(checks.verify_audit('missing', True, sig, recs, False)['claim_accepted'])
        recs['X.ratio']['value'] = None
        self.assertTrue(checks.verify_audit('missing', True, checks.signals(recs), recs, False)['claim_accepted'])


class V31Regression(Base):
    """One test per defect confirmed in the 2,040-run validation of v3.0."""
    def no_trigger_cases(self, n):
        out = []
        for i, c in enumerate(self.cases):
            if not arbitration.recheck_triggers(self.tool.predict(c), checks.signals(compact_records(c))): out.append(i)
            if len(out) == n: break
        return out

    def test_single_agent_cannot_request_raw_inspection_without_a_trigger(self):       # 155/360 arb_single failures
        i = self.no_trigger_cases(1)[0]
        self.assertEqual(C.schema('single', ['F.ratio'], ())['properties']['action']['enum'], ['accept'])
        self.assertEqual(C.schema('single', ['F.ratio'], ['low_margin'])['properties']['action']['enum'], ['accept', 'inspect_raw'])
        c = Scripted('oracle', 'constrained_decoder')           # picks inspect_raw whenever the schema offers it
        t = self.run_case(i, 'arb_single', c); self.assertEqual(t['execution_status'], 'ok'); self.assertFalse(t['recheck_used'])
        self.assertEqual(t['model_calls'], 1)

    def test_every_no_trigger_case_completes_for_single_agent(self):
        for i in self.no_trigger_cases(60):
            t = self.run_case(i, 'arb_single', Scripted('oracle', 'constrained_decoder')); self.assertEqual(t['execution_status'], 'ok', i)

    def test_unconstrained_invalid_request_still_fails_loudly_not_silently(self):
        t = self.run_case(self.no_trigger_cases(1)[0], 'arb_single', Scripted('oracle', 'always_inspect'))
        self.assertEqual(t['execution_status'], 'failed'); self.assertIsNone(t['diagnosis'])

    def test_true_congestion_below_old_threshold_is_not_challenged(self):          # queue 82.5 / drop 68.85 was flagged as 'invalid congestion'
        recs = {k: {'value': v} for k, v in {'F.ratio': .5, 'X.ratio': .5, 'C.queue.mean': 82.5, 'C.queue_drop': 68.85, 'Q.local_rssi.mean': -60, 'Q.flags': []}.items()}
        sig = checks.signals(recs); prop = {'diagnosis': LABELS[2], 'margin': 1.0}
        self.assertEqual(sig['queue']['state'], 'full'); self.assertEqual(arbitration.recheck_triggers(prop, sig), [])
        self.assertTrue(checks.verify_network('congestion', sig)[0]); self.assertFalse(arbitration.arbitrate(prop, sig, 'congestion')['overridden'])

    def test_no_trigger_fires_for_a_label_merely_lacking_the_congestion_signature(self):
        recs = {k: {'value': v} for k, v in {'F.ratio': .5, 'X.ratio': .5, 'C.queue.mean': 60, 'C.queue_drop': 30, 'Q.local_rssi.mean': -60, 'Q.flags': []}.items()}
        self.assertEqual(arbitration.recheck_triggers({'diagnosis': LABELS[2], 'margin': 0.9}, checks.signals(recs)), [])

    def test_r5_keeps_the_real_attack_it_used_to_suppress(self):                   # margin 0.546, RSSI -75.27 (true selective forwarding)
        recs = {k: {'value': v} for k, v in {'F.ratio': .40796, 'X.ratio': .303, 'C.queue.mean': 22.76, 'C.queue_drop': 33.81, 'Q.local_rssi.mean': -75.27, 'Q.flags': []}.items()}
        sig = checks.signals(recs); self.assertTrue(checks.verify_network('link_degradation', sig)[0])
        kept = arbitration.arbitrate({'diagnosis': LABELS[4], 'margin': 0.546}, sig, 'link_degradation')
        self.assertFalse(kept['overridden']); self.assertEqual(kept['final_diagnosis'], LABELS[4])
        fired = arbitration.arbitrate({'diagnosis': LABELS[4], 'margin': 0.45}, sig, 'link_degradation')
        self.assertIn('R5_verified_link_degradation_alternative', [r['code'] for r in fired['rules_fired']])

    def test_coordinator_and_single_are_given_the_development_recheck_record(self):
        i = next(i for i, c in enumerate(self.cases) if arbitration.recheck_triggers(self.tool.predict(c), checks.signals(compact_records(c))))
        c = Scripted('oracle'); t = self.run_case(i, 'arbitrated', c)
        pay = [p for names, p in c.payloads if 'recheck_track_record' in p]
        self.assertTrue(pay); self.assertIn('low_margin', pay[0]['recheck_track_record']); self.assertEqual(pay[0]['recheck_track_record']['low_margin']['corrected'], 12)
        self.assertTrue(t['recheck_used'])                                              # a coordinator that asks for it can recheck
        c2 = Scripted('oracle'); self.run_case(i, 'arb_single', c2); self.assertTrue([p for n, p in c2.payloads if 'recheck_track_record' in p])

    def test_truncated_interpretations_are_never_shown_mid_sentence(self):          # 95% of v3.0 interpretations hit the 260-char cap
        self.assertEqual(arbitration.clean_sentence('Ratio is low. The queue is not full, suggesting a '), 'Ratio is low.')
        self.assertTrue(arbitration.clean_sentence('suggesting a reduced forwarding rate that is consistent with').endswith('[cut off]'))
        self.assertEqual(arbitration.clean_sentence('Complete sentence.'), 'Complete sentence.')
        self.assertGreater(C.MAX_TEXT, 260)

    def test_event_records_are_snapshots_not_live_references(self):                  # specialist_claims later gained an 'audit' key
        t = self.run_case(self.by_label['honest_normal'][0], 'arbitrated', Scripted('oracle'))
        ev = [e for e in t['events'] if e['kind'] == 'claim_check' and e['name'] == 'specialist_claims'][0]
        self.assertEqual(set(ev['output']), {'forwarding', 'network'}); self.assertIn('audit', t['claims'])

    def test_rule_accounting_separates_sole_and_shared_causes(self):
        def tr(rules, ref='honest_link_degradation'):
            return {'system': 'arbitrated', 'execution_status': 'ok', 'reference': {'label': ref},
                    'arbitration': {'overridden': True, 'original_diagnosis': LABELS[4], 'rules_fired': rules}}
        out = rule_effectiveness([tr([{'code': 'R4', 'sole_cause': False}, {'code': 'R5', 'sole_cause': False}]), tr([{'code': 'R5', 'sole_cause': True}], 'malicious_selective_forwarding')])
        self.assertIn('prevented_false_or_unsupported_accusation_shared_with_other_rule', out['arbitrated:R5']); self.assertIn('lost_true_detection', out['arbitrated:R5'])

    def test_paired_comparison_counts_cases_not_runs(self):
        def tr(sys_, cid, label, pred, seed):
            return {'system': sys_, 'case_id': cid, 'seed': seed, 'execution_status': 'ok', 'diagnosis': pred, 'reference': {'label': label}}
        traces = [tr('telemetry', 'a', LABELS[0], LABELS[0], 1), tr('telemetry', 'b', LABELS[3], LABELS[5], 1)] + \
                 [tr('x', 'a', LABELS[0], LABELS[0], sd) for sd in (1, 2, 3)] + [tr('x', 'b', LABELS[3], LABELS[3], sd) for sd in (1, 2, 3)]
        r = paired_vs_baseline(traces)['x']; self.assertEqual(r['matched_cases'], 2); self.assertEqual(r['six_class_accuracy']['cases'], 2)
        self.assertEqual(r['six_class_accuracy']['cases_better'], 1)


class ArbitrationTests(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.det = [cls.run_det(cls, i) for i in range(len(cls.cases))]

    def run_det(self, i):
        return Runner(self.cfg, self.tool, None, 'telemetry', threshold=.8).run(self.cases[i], 'arb_no_agents', 42)

    def test_arbitration_can_only_abstain_never_accuse(self):
        for t in self.det:
            orig, final = t['arbitration']['original_diagnosis'], t['arbitration']['final_diagnosis']
            self.assertTrue(final == orig or final == UNCERTAIN)
            if group(final) == 'malicious': self.assertEqual(orig, final)

    def test_every_override_cites_rule_evidence_and_measurements(self):
        fired = [t for t in self.det if t['arbitration']['overridden']]
        self.assertGreater(len(fired), 5)
        for t in fired:
            for r in t['arbitration']['rules_fired']: self.assertTrue(r['code'] and r['evidence_ids'] and r['measurements'])

    def test_selective_recheck_is_rare_and_has_a_reason(self):
        used = [t for t in self.det if t['recheck_used']]
        self.assertLess(len(used) / len(self.det), 0.20)        # v2: 99.7% of collaborative runs rechecked
        for t in used: self.assertTrue(t['recheck_reason'])
        for t in self.det:
            if not t['recheck_triggers']: self.assertFalse(t['recheck_used'])

    def test_false_accusations_fall_without_collapsing_recall_on_validation(self):
        ref = [t.label for t in self.targets]; ben = [group(r) == 'benign' for r in ref]; mal = [group(r) == 'malicious' for r in ref]
        fa = sum(b and t['grouped_diagnosis'] == 'malicious' for b, t in zip(ben, self.det)); tp = sum(m and t['grouped_diagnosis'] == 'malicious' for m, t in zip(mal, self.det))
        self.assertLessEqual(fa, 10)            # saved summary classifier: 15/501; recheck-always (detail): 20/501
        self.assertGreaterEqual(tp / sum(mal), 0.90)

    def test_grounded_justification_quotes_real_values(self):
        t = self.det[0]; f = t['decision']['grounded_justification']['observed_facts'][0]
        self.assertIn(f"{t['facts'][2]['value']:.3g}", f)

    def test_missing_family_guard_still_applies(self):
        t = Runner(self.cfg, self.tool, None, 'telemetry', threshold=.8).run(masked(self.cases[0], 'no_external'), 'arb_no_agents', 42)
        self.assertEqual(t['diagnosis'], UNCERTAIN); self.assertEqual(t['execution_status'], 'ok')


class PromptVariantAndReportTests(Base):
    def test_default_prompts_are_unchanged_and_the_variant_is_opt_in(self):
        for role in C.PROMPTS: self.assertEqual(C.prompt(role), C.PROMPTS[role])
        self.assertNotEqual(C.prompt('network', 'descriptive'), C.PROMPTS['network']); self.assertEqual(C.prompt('coordinator', 'descriptive'), C.PROMPTS['coordinator'])
        with self.assertRaises(ValueError): C.prompt('network', 'bogus')

    def test_prompt_variant_reaches_the_model(self):
        class Spy(Scripted):
            def review(self, system, *a, **k): self.systems = getattr(self, 'systems', []) + [system]; return super().review(system, *a, **k)
        spy = Spy('oracle'); cfg = {**self.cfg, 'prompt_variant': 'descriptive'}
        Runner(cfg, self.tool, spy, 'telemetry', threshold=.8).run(self.cases[0], 'arbitrated', 42)
        self.assertTrue(any('Describe only what YOUR evidence shows' in x for x in spy.systems))

    def test_report_generators_run_on_real_workflow_traces(self):
        from relay.v3report import tables, case_studies
        traces = []
        for l in LABELS:
            for i in self.by_label[l][:6]:
                for system in ['telemetry', 'arb_no_agents', 'arbitrated', 'arb_single']:
                    t = self.run_case(i, system, Scripted('oracle') if system in {'arbitrated', 'arb_single'} else None); t['seed'] = 17; traces.append(t)
        text = tables(traces); studies = case_studies(traces)
        for needle in ['System comparison', 'Per-class precision', 'Execution cost', 'Agent roles', '5b.', 'Reproducibility']: self.assertIn(needle, text)
        for needle in ['Case 1 ', 'Case 2 ', 'Case 4 ', 'Evidence (measured by tools)', 'ground truth, used for scoring only']: self.assertIn(needle, studies)
        self.assertNotIn('not_congestion', studies)


class MissingEvidenceTests(Base):
    def test_every_v3_system_completes_and_abstains_when_a_whole_family_is_removed(self):
        for cond in ['no_external', 'no_conditions']:
            for i in [self.by_label[l][0] for l in LABELS]:
                for system in ['arbitrated', 'arb_no_recheck', 'arb_single', 'arb_no_agents']:
                    t = self.run_case(i, system, Scripted('oracle'), masked(self.cases[i], cond))
                    self.assertEqual(t['execution_status'], 'ok', (cond, system, t['error'])); self.assertEqual(t['diagnosis'], UNCERTAIN)
                    self.assertEqual(t['proposal']['quality_guard'], cond)


class WorkflowBoundaryTests(Base):
    def test_no_trigger_means_no_coordinator_call_and_no_recheck(self):
        i = next(i for i in self.by_label['honest_normal'] if not arbitration.recheck_triggers(self.tool.predict(self.cases[i]), checks.signals(compact_records(self.cases[i]))))
        t = self.run_case(i, 'arbitrated')
        self.assertFalse(t['recheck_used']); self.assertNotIn('coordinator', {e['name'] for e in t['events'] if e['kind'] == 'agent'})
        self.assertEqual(t['model_calls'], 3)

    def test_recheck_requires_trigger_reason(self):
        with self.assertRaises(ValueError): C.validate('coordinator', json.dumps({'evidence_ids': ['F.ratio'], 'interpretation': 'x', 'reason': 'none', 'action': 'inspect_raw'}), ['F.ratio'], ['low_margin'])

    def test_invalid_output_fails_without_silent_label(self):
        class Bad(Scripted):
            def review(self, *a, **k): return '{bad', {'input_tokens': 1, 'output_tokens': 1, 'done_reason': 'stop'}
        t = self.run_case(0, 'arbitrated', Bad()); self.assertEqual(t['execution_status'], 'failed'); self.assertIsNone(t['diagnosis'])

    def test_model_budget_enforced_and_single_agent_baseline_runs(self):
        t = self.run_case(0, 'arbitrated'); self.assertLessEqual(t['model_calls'], self.cfg['max_model_calls'])
        s = self.run_case(0, 'arb_single'); self.assertEqual(s['execution_status'], 'ok'); self.assertEqual(s['model_calls'], 1)
        self.assertNotIn('reference', Runner(self.cfg, self.tool, Scripted(), 'telemetry').run(self.cases[0], 'arbitrated', 1))

    def test_summary_reports_all_systems(self):
        ts = [self.run_case(i, s) for i in [self.by_label[l][0] for l in LABELS] for s in ['arbitrated', 'arb_no_recheck', 'arb_single']]
        out = summarize(ts); self.assertEqual(set(out['systems']), {'arbitrated', 'arb_no_recheck', 'arb_single'})


class ThresholdProvenance(unittest.TestCase):
    def test_thresholds_match_development_training_distribution(self):
        from relay.data import development
        train, tt, *_ = development()
        d = checks.derive_thresholds(train, [t.label for t in tt], compact_records)
        T = checks.THRESHOLDS
        self.assertGreaterEqual(d['normal_f_p10'], T['forwarding_normal_min']); self.assertLessEqual(d['blackhole_f_p90'], T['near_total_loss_max'])
        self.assertGreaterEqual(d['congestion_queue_p01'], T['full_queue_mean_min']); self.assertGreaterEqual(d['congestion_drop_p01'], T['full_queue_drop_min'])
        self.assertEqual(d['malicious_with_signature'], 0.0)       # the congestion signature never co-occurs with malicious forwarding


if __name__ == '__main__':
    unittest.main()

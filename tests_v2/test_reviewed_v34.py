"""Regressions for the observed V3.3 single-agent failures.

These use the real validation inputs and saved response shapes. Scripted control
flow is not a claim about a real model's accuracy or schema implementation.
"""
import copy
import json
import unittest

from iov.data import load_dataset
from relay.common import ROOT, read
from relay.features import compact_records
from relay.workflow import Runner
from relay import checks, contracts_v3, reviewed
from tests_v2.test_reviewed import Reviewer, Tool


class ReviewedContractRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases, _ = load_dataset(ROOT / 'monitoring-dataset/medium_validation_sft.jsonl')
        cls.cfg = read(ROOT / 'config.json')

    def context(self, index=51):
        records = compact_records(self.cases[index])
        sig = checks.signals(records)
        return records, sig, checks.permitted_options(sig)

    def test_both_observed_failure_modes_remain_rejected_without_schema_enforcement(self):
        # Every terminal failure first emitted inspect_raw/none, then its one
        # repair omitted F.ratio. Inputs 51 and 254 are the two affected cases.
        for index in (51, 254):
            records, sig, options = self.context(index)
            common = {'forwarding_stance': 'partial_forwarding_loss',
                      'benign_explanation': 'none_supported',
                      'interpretation': 'The forwarding and queue measurements need review.',
                      'action': 'inspect_raw'}
            first = {**common, 'reason': 'none', 'evidence_ids':
                     ['F.ratio', 'C.queue.mean', 'C.queue_drop', 'Q.local_rssi.mean']}
            repair = {**common, 'reason': 'low_margin', 'evidence_ids':
                      ['C.queue.mean', 'C.queue_drop', 'Q.local_rssi.mean']}
            with self.subTest(index=index, response='first'):
                with self.assertRaisesRegex(ValueError, 'listed trigger'):
                    reviewed.validate('single', json.dumps(first), records, sig, ['low_margin'], options,
                                      require_bound_citations=True)
            with self.subTest(index=index, response='repair'):
                with self.assertRaisesRegex(ValueError, 'supporting IDs'):
                    reviewed.validate('single', json.dumps(repair), records, sig, ['low_margin'], options,
                                      require_bound_citations=True)

    def test_single_decisions_are_disjoint_complete_objects_and_support_is_bound(self):
        records, sig, options = self.context()
        schema = reviewed.schema('single', records, sig, ['low_margin'], options)
        self.assertEqual(set(schema), {'oneOf'})
        self.assertEqual(len(schema['oneOf']), 2)
        for branch in schema['oneOf']:
            props = branch['properties']
            self.assertEqual(branch['type'], 'object')
            self.assertFalse(branch['additionalProperties'])
            self.assertEqual(set(branch['required']), set(props))
            bundle = props['evidence_ids']['const']
            self.assertEqual(bundle, ['C.queue.mean', 'C.queue_drop', 'F.ratio'])
            if props['action']['enum'] == ['accept']:
                self.assertEqual(props['reason']['enum'], ['none'])
            else:
                self.assertEqual(props['action']['enum'], ['inspect_raw'])
                self.assertEqual(props['reason']['enum'], ['low_margin'])

    def test_no_trigger_and_post_inspection_offer_only_accept(self):
        records, sig, options = self.context()
        for role in ('single', 'coordinator'):
            schema = reviewed.schema(role, records, sig, (), options)
            self.assertNotIn('oneOf', schema)
            self.assertEqual(schema['properties']['action']['enum'], ['accept'])
            self.assertEqual(schema['properties']['reason']['enum'], ['none'])

    def test_support_binding_does_not_add_or_rewrite_any_returned_citation(self):
        records, sig, options = self.context()
        answer = {'forwarding_stance': 'partial_forwarding_loss', 'benign_explanation': 'none_supported',
                  'interpretation': 'The available measurements support descriptive review.',
                  'action': 'accept', 'reason': 'none',
                  'evidence_ids': reviewed.bound_evidence_ids('single', records, sig, options)}
        original = copy.deepcopy(answer)
        accepted = reviewed.validate('single', json.dumps(answer), records, sig, ['low_margin'], options,
                                     require_bound_citations=True)
        self.assertEqual(accepted, original)
        answer['evidence_ids'] = list(reversed(answer['evidence_ids']))
        with self.assertRaisesRegex(ValueError, 'exactly match'):
            reviewed.validate('single', json.dumps(answer), records, sig, ['low_margin'], options,
                              require_bound_citations=True)
        self.assertEqual(original['evidence_ids'], reviewed.bound_evidence_ids('single', records, sig, options))

    def test_missing_measurement_can_only_support_an_indeterminate_claim(self):
        records, _, _ = self.context()
        records['F.ratio']['value'] = None
        sig = checks.signals(records); options = checks.permitted_options(sig)
        self.assertEqual(options['forwarding_stance'], ['indeterminate'])
        self.assertEqual(reviewed.bound_evidence_ids('forwarding', records, sig, options), ['F.ratio'])
        response = {'forwarding_stance': 'indeterminate', 'evidence_ids': ['F.ratio'],
                    'interpretation': 'The forwarding ratio is unavailable.'}
        reviewed.validate('forwarding', json.dumps(response), records, sig, options=options,
                          require_bound_citations=True)
        response['forwarding_stance'] = 'partial_forwarding_loss'
        with self.assertRaises(ValueError):
            reviewed.validate('forwarding', json.dumps(response), records, sig, options=options,
                              require_bound_citations=True)

    def test_class_label_and_other_agents_commentary_do_not_enter_review_payloads(self):
        class Narrative(Reviewer):
            def review(self, *args, **kwargs):
                text, usage = super().review(*args, **kwargs)
                obj = json.loads(text)
                obj['interpretation'] = 'MARKER_COMMENTARY claims an overall malicious diagnosis.'
                return json.dumps(obj), usage

        for system in ('reviewed', 'reviewed_single'):
            client = Narrative()
            trace = Runner(self.cfg, Tool(margin=.1), client, threshold=.8).run(
                self.cases[51], system, 42)
            self.assertEqual(trace['execution_status'], 'ok', trace['error'])
            for _, payload, _ in client.seen:
                serialized = json.dumps(payload)
                self.assertNotIn('MARKER_COMMENTARY', serialized)
                self.assertNotIn('diagnosis', payload)
                self.assertNotIn('proposal', payload)
                assessment = payload.get('classifier_assessment')
                if assessment:
                    self.assertNotIn('diagnosis', assessment)
                    self.assertNotIn('scores', assessment)
                    self.assertEqual(set(assessment), {'view', 'margin', 'score_kind'})
            for event in trace['events']:
                if event['kind'] == 'agent':
                    self.assertNotIn('MARKER_COMMENTARY', event['output']['structured_summary'])
                    self.assertEqual(event['output']['commentary_status'], 'unverified model commentary')
            self.assertIn('MARKER_COMMENTARY', trace['agent_commentary'][0]['text'])
            self.assertNotIn('MARKER_COMMENTARY', trace['decision']['justification'])

    def test_no_agent_decision_is_fabricated_to_show_an_inspection(self):
        for inspect in (False, True):
            client = Reviewer(inspect=inspect)
            trace = Runner(self.cfg, Tool(margin=.1), client, threshold=.8).run(
                self.cases[51], 'reviewed_single', 42)
            self.assertEqual(trace['execution_status'], 'ok', trace['error'])
            self.assertEqual(trace['recheck_used'], inspect)
            self.assertEqual(sum(e['name'] == 'inspect_raw' for e in trace['events']), int(inspect))
            self.assertEqual(trace['repairs'], 0)

    def test_empirical_review_flags_are_not_mislabeled_as_agent_disagreement(self):
        trace = Runner(self.cfg, Tool(margin=.99), Reviewer(inspect=False), threshold=.8).run(
            self.cases[51], 'reviewed_no_agents', 42)
        self.assertEqual(trace['execution_status'], 'ok', trace['error'])
        self.assertFalse(trace['decision']['agent_disagreement'])
        self.assertFalse(trace['decision']['agent_disagreement_applicable'])
        self.assertEqual(trace['decision']['descriptive_review_flags_present'],
                         bool(trace['arbitration']['review_flags']))

    def test_broken_decoder_is_not_allowed_to_turn_a_bad_response_into_success(self):
        class Broken(Reviewer):
            def review(self, *args, **kwargs):
                text, usage = super().review(*args, **kwargs)
                obj = json.loads(text)
                obj['evidence_ids'] = ['C.queue.mean', 'C.queue_drop']
                return json.dumps(obj), usage

        trace = Runner(self.cfg, Tool(margin=.1), Broken(), threshold=.8).run(
            self.cases[51], 'reviewed_single', 42)
        self.assertEqual(trace['execution_status'], 'failed')
        self.assertIsNone(trace['diagnosis'])
        self.assertFalse(trace['recheck_used'])
        self.assertEqual(trace['repairs'], 1)
        self.assertEqual(trace['model_calls'], 2)
        self.assertEqual(sum(e['kind'] == 'validation_error' for e in trace['events']), 2)
        self.assertEqual(trace['events'][-1]['kind'], 'failure')

    def test_historical_contract_remains_unmodified(self):
        records, sig, options = self.context()
        old = contracts_v3.schema('single', records, ['low_margin'], options)
        self.assertNotIn('oneOf', old)
        self.assertEqual(old['properties']['action']['enum'], ['accept', 'inspect_raw'])
        self.assertIn('items', old['properties']['evidence_ids'])
        self.assertNotIn('const', old['properties']['evidence_ids'])

    def test_auditor_catalog_does_not_offer_missing_when_no_core_value_is_missing(self):
        records, sig, _ = self.context()
        self.assertTrue(all(checks.val(records, k) is not None for k in checks.CORE_IDS))
        choices = reviewed.audit_choices(records, sig)
        self.assertNotIn('missing', [c['issue'] for c in choices])
        none = next(c for c in choices if c['issue'] == 'none')
        self.assertEqual(none['material_issue_options'], [False])
        schema = reviewed.schema('audit', records, sig)
        for branch in schema.get('oneOf', [schema]):
            self.assertNotEqual(branch['properties']['issue']['enum'], ['missing'])
        old_response = {'evidence_ids': ['F.ratio', 'X.ratio', 'F.rx', 'F.tx'],
                        'interpretation': 'The forwarding ratio shows partial loss.',
                        'issue': 'missing', 'material_issue': False}
        with self.assertRaisesRegex(ValueError, 'supplied issue'):
            reviewed.validate('audit', json.dumps(old_response), records, sig,
                              require_bound_citations=True)

    def test_every_audit_candidate_has_independent_measurement_support(self):
        records, _, _ = self.context()
        records['Q.local_rssi.mean']['value'] = None
        records['X.w7.age'] = {'value': 50, 'unit': 'seconds'}
        records['F.ratio']['value'] = .95
        records['X.ratio']['value'] = .1
        records['C.queue.mean']['value'] = 95
        records['C.queue_drop']['value'] = 80
        sig = checks.signals(records)
        choices = reviewed.audit_choices(records, sig)
        self.assertEqual({c['issue'] for c in choices}, {'none', 'missing', 'stale', 'conflicting'})
        self.assertEqual(sum(c['issue'] == 'conflicting' for c in choices), 2)
        for choice in choices:
            for material in choice['material_issue_options']:
                out = {'issue': choice['issue'], 'material_issue': material,
                       'evidence_ids': choice['evidence_ids'], 'interpretation': 'Review the listed measured issue.'}
                checked = reviewed.validate('audit', json.dumps(out), records, sig, require_bound_citations=True)
                self.assertTrue(reviewed.audit_support(checked, records, sig)['claim_accepted'])

    def test_auditor_cannot_mark_none_as_material_even_if_schema_is_ignored(self):
        records, sig, _ = self.context()
        out = {'issue': 'none', 'material_issue': True, 'evidence_ids': ['F.ratio'],
               'interpretation': 'No measured issue is present.'}
        with self.assertRaisesRegex(ValueError, 'supplied issue'):
            reviewed.validate('audit', json.dumps(out), records, sig, require_bound_citations=True)


if __name__ == '__main__':
    unittest.main()

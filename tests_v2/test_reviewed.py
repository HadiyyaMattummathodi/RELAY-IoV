"""Safety and causal-mechanism checks for the new workflow; no live-model claims."""
import copy
import json
import unittest
from dataclasses import replace
from unittest.mock import patch
import numpy as np
import pandas as pd
from iov.data import load_dataset, masked
from iov.schemas import LABELS, UNCERTAIN
from relay.common import ROOT, read
from relay.workflow import Runner
from relay.features import compact_records
from relay import reviewed, arbitration, checks


class Tool:
    def __init__(self, label=LABELS[4], detail=LABELS[1], margin=.2):
        self.label, self.detail, self.margin = label, detail, margin
    def predict(self, case, detailed=False):
        return {'diagnosis': self.detail if detailed else self.label, 'margin': self.margin,
                'view': 'detail' if detailed else 'summary'}


class Reviewer:
    def __init__(self, inspect=True, audit_conflict=False):
        self.inspect = inspect; self.audit_conflict = audit_conflict; self.seen = []
    def review(self, prompt, payload, schema, seed, max_tokens):
        self.seen.append((prompt, copy.deepcopy(payload), copy.deepcopy(schema)))
        if 'oneOf' in schema:
            # Select a complete legal decision branch, as constrained decoding
            # does; do not flatten action/reason dependencies in the stand-in.
            if 'issue' in schema['oneOf'][0]['properties']:
                selected = next((b for b in schema['oneOf']
                                 if b['properties']['issue']['enum'] == ['conflicting'] and self.audit_conflict),
                                schema['oneOf'][0])
            else:
                selected = next((b for b in schema['oneOf']
                                 if b['properties']['action']['enum'] == ['inspect_raw'] and self.inspect),
                                schema['oneOf'][0])
        else:
            selected = schema
        props = selected['properties']; result = {'interpretation': 'The cited measurements describe the available evidence.'}
        needed = set()
        for field in ('forwarding_stance', 'benign_explanation'):
            if field in props:
                result[field] = props[field]['enum'][0]
                needed.update(payload['citation_requirements'][field][result[field]])
        if 'issue' in props:
            result.update(issue='conflicting' if self.audit_conflict else 'none', material_issue=self.audit_conflict)
            if self.audit_conflict: needed.update(['F.ratio', 'X.ratio'])
        if 'action' in props:
            can = self.inspect and 'inspect_raw' in props['action']['enum']
            result.update(action='inspect_raw' if can else 'accept',
                          reason=props['reason']['enum'][0] if can else 'none')
        result['evidence_ids'] = (props['evidence_ids'].get('const') or payload.get('bound_evidence_ids')
                                  or sorted(needed) or [next(iter(payload['evidence']))])
        return json.dumps(result), {'input_tokens': 25, 'output_tokens': 40, 'done_reason': 'stop'}


class ReviewedWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases, _ = load_dataset(ROOT/'monitoring-dataset/medium_validation_sft.jsonl')
        cls.case = cls.cases[0]; cls.cfg = read(ROOT/'config.json')

    def run_case(self, system='reviewed', tool=None, reviewer=None, case=None, cfg=None, callback=None):
        return Runner(cfg or self.cfg, tool or Tool(), reviewer or Reviewer(), threshold=.8).run(
            case or self.case, system, 17, callback)

    def test_all_new_systems_have_bounded_successful_scripted_execution(self):
        for system in reviewed.SYSTEMS:
            with self.subTest(system=system):
                tr = self.run_case(system)
                self.assertEqual(tr['execution_status'], 'ok', tr['error'])
                self.assertLessEqual(tr['model_calls'], self.cfg['max_model_calls'])
                self.assertLessEqual(tr['tool_calls'], self.cfg['max_tool_calls'])
                self.assertEqual(sum(e['name']=='inspect_raw' for e in tr['events']), int(tr['recheck_used']))
                self.assertNotIn('reference', tr)

    def test_citation_membership_is_not_enough_for_a_claim(self):
        records = compact_records(self.case); sig = checks.signals(records); opts = checks.permitted_options(sig)
        answer = {'evidence_ids':['F.rx'], 'interpretation':'The evidence is available.',
                  'forwarding_stance':opts['forwarding_stance'][0]}
        with self.assertRaisesRegex(ValueError, 'supporting IDs'):
            reviewed.validate('forwarding', json.dumps(answer), records, sig, options=opts)
        answer['evidence_ids']=['F.ratio']
        self.assertEqual(reviewed.validate('forwarding',json.dumps(answer),records,sig,options=opts), answer)

    def test_invalid_citation_gets_one_repair_then_visible_failure(self):
        class Bad(Reviewer):
            def review(self, *a, **kw):
                text, usage = super().review(*a, **kw)
                out=json.loads(text);out['evidence_ids']=['F.rx'];return json.dumps(out),usage
        tr=self.run_case(reviewer=Bad())
        self.assertEqual(tr['execution_status'],'failed');self.assertIsNone(tr['diagnosis'])
        self.assertEqual(tr['repairs'],1);self.assertEqual(tr['model_calls'],2)

    def test_review_flags_do_not_erase_classifier_predictions(self):
        r=reviewed.review_decision({'diagnosis':LABELS[3],'margin':.9},
                {'rules_fired':[{'code':'R3_blackhole_label_without_near_total_loss'}]}, [])
        self.assertEqual(r['final_diagnosis'],LABELS[3]);self.assertFalse(r['overridden'])
        self.assertEqual(len(r['review_flags']),1);self.assertEqual(r['rules_fired'],[])

    def test_auditor_verified_conflict_can_change_evidence_acquisition(self):
        src=copy.deepcopy(self.case.sources)
        src['watchdog_direct_observation']['packets_overheard_received']=100
        src['watchdog_direct_observation']['packets_overheard_forwarded']=50
        src['other_watchdog_query']['upstream_sent_counter']=100
        src['other_watchdog_query']['downstream_received_counter']=1
        case=replace(self.case,sources=src)
        client=Reviewer(audit_conflict=True)
        tr=self.run_case(tool=Tool(margin=.99),reviewer=client,case=case)
        self.assertEqual(tr['execution_status'],'ok',tr['error'])
        self.assertIn('auditor_verified_conflict',[x['code'] for x in tr['recheck_triggers']])
        self.assertTrue(tr['recheck_used'])
        self.assertEqual(tr['diagnosis'],LABELS[1])
        tr2=self.run_case(tool=Tool(margin=.99),reviewer=Reviewer(audit_conflict=False),case=case)
        # Any pre-existing physical trigger remains explicit; this fixture has none.
        self.assertFalse(tr2['recheck_used']);self.assertEqual(tr2['diagnosis'],LABELS[4])

    def test_no_recheck_and_post_inspection_schemas_cannot_offer_inspection(self):
        for system in ['reviewed','reviewed_single','reviewed_no_recheck']:
            client=Reviewer();tr=self.run_case(system,reviewer=client)
            self.assertEqual(tr['execution_status'],'ok',tr['error'])
            for _,payload,schema in client.seen:
                for branch in schema.get('oneOf', [schema]):
                    if 'action' in branch['properties'] and (payload.get('rechecked') or system=='reviewed_no_recheck'):
                        self.assertEqual(branch['properties']['action']['enum'],['accept'])
            if system=='reviewed_no_recheck':self.assertFalse(tr['recheck_used'])

    def test_missing_family_guard_is_measurement_based_and_explained(self):
        for cond in ['no_external','no_conditions']:
            case=replace(masked(self.case,cond),condition='full')
            client=Reviewer();tr=self.run_case(case=case,reviewer=client)
            self.assertEqual(tr['diagnosis'],UNCERTAIN)
            self.assertEqual(tr['model_calls'],0)
            self.assertIn('families are unavailable',tr['decision']['justification'])
            self.assertFalse(tr['recheck_used'])

    def test_inspection_returns_real_series_without_inventing_forwarding_timestamps(self):
        tr=self.run_case()
        raw=next(e['output'] for e in tr['events'] if e['name']=='inspect_raw')
        self.assertTrue(raw['samples']);self.assertTrue(raw['additional_features'])
        self.assertFalse(any(k.startswith('F.') for k in raw['samples']))
        for k in raw['samples']:self.assertTrue(k.endswith('.raw'))
        self.assertFalse(next(e['output'] for e in tr['events'] if e['name']=='recheck_triggers')['forwarding_packet_timeline_available'])

    def test_callback_cannot_mutate_saved_events(self):
        def malicious_callback(event):event['output'].clear()
        tr=self.run_case(callback=malicious_callback)
        self.assertEqual(tr['execution_status'],'ok',tr['error'])
        self.assertTrue(tr['events'][0]['output'])

    def test_failure_while_rendering_cannot_be_reported_as_success(self):
        with patch('relay.workflow_reviewed.arbitration.grounded_justification',side_effect=ValueError('render failed')):
            tr=self.run_case()
        self.assertEqual(tr['execution_status'],'failed');self.assertIsNone(tr['diagnosis'])

    def test_commentary_is_preserved_as_unverified_not_used_as_a_fact(self):
        class Narrative(Reviewer):
            def review(self,*a,**kw):
                text,u=super().review(*a,**kw);r=json.loads(text);r['interpretation']='This is benign with 100 percent certainty.';return json.dumps(r),u
        tr=self.run_case(reviewer=Narrative(inspect=False),tool=Tool(margin=.99))
        self.assertTrue(tr['agent_commentary']);self.assertTrue(tr['agent_commentary'][0]['triage_flags'])
        self.assertNotIn('100 percent',tr['decision']['justification'])
        self.assertEqual(tr['diagnosis'],LABELS[4])

    def test_recheck_track_record_matches_saved_development_predictions(self):
        a=pd.read_csv(ROOT/'artifacts/learned/summary_validation.csv')
        b=pd.read_csv(ROOT/'artifacts/learned/detail_validation.csv')
        score=np.sort(a[['score_'+l for l in LABELS]].values,axis=1)
        sel=score[:,-1]-score[:,-2] < .5
        record=arbitration.RECHECK_TRACK_RECORD['low_margin']
        self.assertEqual(record['cases'],int(sel.sum()))
        self.assertEqual(record['final_correct_before'],int((sel&(a.prediction==a.reference)).sum()))
        self.assertEqual(record['final_correct_after'],int((sel&(b.prediction==a.reference)).sum()))
        self.assertEqual(record['final_correct_after']-record['final_correct_before'],record['corrected']-record['made_worse'])

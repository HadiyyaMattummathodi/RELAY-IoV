import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
from iov.data import load_dataset,parse_record,masked,Case
from iov.schemas import LABELS,group
from iov.evidence import Evidence
from relay.common import ROOT,read,write,digest,contained,verify_artifact
from relay.data import development,check_data_plan
from relay.features import extract,factual_summary
from relay.classification import prompt,decode
from relay.learning import DiagnosticTool,classification_metrics,frame
from relay.workflow import Runner
from relay.report import metrics,paired_bootstrap
from relay.train_a100 import batches,lr_factor

class Fixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases,cls.targets=load_dataset(ROOT/'monitoring-dataset/medium_validation_sft.jsonl')
        cls.case=cls.cases[0];cls.cfg=read(ROOT/'config.json')

class BoundaryTests(Fixtures):
    def test_target_changes_do_not_change_inference(self):
        record=json.loads((ROOT/'monitoring-dataset/medium_validation_sft.jsonl').read_text().splitlines()[0])
        original=record.copy();c,t=parse_record(original)
        record=copy.deepcopy(record);record['ground_truth']['true_behavior']=LABELS[(LABELS.index(t.label)+1)%6]
        record['sample_id']='FORBIDDEN_SENTINEL';record['metadata']={'generation_case':'FORBIDDEN_SENTINEL'}
        for m in record['messages']:
            if m['role']!='user':m['content']='FORBIDDEN_SENTINEL'
        d,u=parse_record(record)
        self.assertEqual(prompt(c),prompt(d));self.assertNotIn('FORBIDDEN_SENTINEL',prompt(d));self.assertNotEqual(t.label,u.label)

    def test_history_and_willingness_are_excluded(self):
        sources=copy.deepcopy(self.case.sources)
        sources['blockchain_read']={'historical_reputation_score':0.001,'payment_status':'unpaid','historical_por_summary':'malicious_blackhole'}
        for p in (sources.get('protocol_message') or {}).get('willingness_samples') or []:p['value']='low'
        changed=Case('private-id',self.case.window,sources,self.case.warnings)
        self.assertEqual(extract(self.case,True),extract(changed,True));self.assertEqual(prompt(self.case),prompt(changed))
        self.assertEqual(extract(self.case,True),extract(masked(self.case,'no_history'),True))

    def test_absolute_time_is_not_a_feature(self):
        sources=copy.deepcopy(self.case.sources)
        def shift(x):
            if isinstance(x,dict):
                for k,v in x.items():
                    if k=='t_s' and v is not None:x[k]=v+10000
                    else:shift(v)
            elif isinstance(x,list):
                for v in x:shift(v)
        shift(sources);window={**self.case.window,'start_s':self.case.window['start_s']+10000,'end_s':self.case.window['end_s']+10000}
        self.assertEqual(extract(self.case,True),extract(Case('new',window,sources,()),True))

    def test_missing_is_not_zero(self):
        missing=extract(masked(self.case,'no_external'))
        self.assertIsNone(missing['X.sent']);self.assertIsNone(missing['X.ratio'])
        src=copy.deepcopy(self.case.sources);src['other_watchdog_query']['upstream_sent_counter']=10;src['other_watchdog_query']['downstream_received_counter']=0
        zero=extract(Case('zero',self.case.window,src,()))
        self.assertEqual(zero['X.ratio'],0)

    def test_facts_use_exact_ledger_values(self):
        for case in self.cases[:30]:
            e=Evidence(case)
            for fact in factual_summary(case):self.assertEqual(fact['value'],e.records[fact['evidence_id']]['value'])

    def test_letter_decoder_rejects_nonanswers(self):
        for code,label in zip('ABCDEF',LABELS):self.assertEqual(decode('\n'+code+' '),label)
        for bad in ['','AA','B because','{}','G','A\nF']:
            with self.assertRaises(ValueError):decode(bad)

    def test_path_escape_rejected(self):
        with self.assertRaises(ValueError):contained(ROOT,'../outside')

class DataTests(Fixtures):
    def test_development_sessions_disjoint(self):
        train,tt,val,vt,counts=development()
        self.assertEqual(counts['training_n'],6924);self.assertEqual(counts['purged_training_n'],76)
        self.assertFalse({t.session for t in tt}&{t.session for t in vt})
        self.assertFalse({c.case_id for c in train}&{c.case_id for c in val})

    def test_fresh_selection_excludes_retired_and_development(self):
        plan=read(ROOT/'artifacts/data_plan.json');check_data_plan(plan);retired=read(ROOT/'provenance/retired_test_indices.json')
        train,tt,val,vt,_=development();sessions={t.session for t in tt+vt};hashes={c.case_id for c in train+val}
        # Test only membership/identifiers. No fresh-test predictions are made.
        for name,spec in plan['splits'].items():
            cases,targets=load_dataset(ROOT/'monitoring-dataset'/name)
            self.assertFalse(set(spec['indices'])&set(retired[name]));self.assertEqual(len(spec['indices']),50)
            for i in spec['indices']:
                self.assertNotIn(targets[i].session,sessions);self.assertNotIn(cases[i].case_id,hashes)
                sessions.add(targets[i].session);hashes.add(cases[i].case_id)

    def test_real_artifact_validation_reproduces_recorded_score(self):
        tool=DiagnosticTool();selected=read(ROOT/'artifacts/learned/selection.json');y=[t.label for t in self.targets]
        for view in ['summary','detail']:
            b=tool.bundle[view];pred=b['model'].predict(frame(self.cases,view=='detail',b['columns']))
            m=classification_metrics(y,pred)
            self.assertAlmostEqual(m['six_class_macro_f1'],selected[view]['metrics']['six_class_macro_f1'],places=12)
            self.assertEqual(m['confusion_matrix'],selected[view]['metrics']['confusion_matrix'])

class FakeTool:
    def predict(self,case,detailed=False):
        return {'diagnosis':LABELS[4] if detailed else LABELS[0],'scores':{},'score_kind':'TEST ONLY','view':'detail' if detailed else 'summary','margin':.1}

class FakeClient:
    def __init__(self,route='inspect_raw',bad_first=False,always_bad=False):
        self.route=route;self.bad_first=bad_first;self.always_bad=always_bad;self.calls=0;self.payloads=[]
    def review(self,system,payload,schema,seed,max_tokens):
        self.calls+=1;self.payloads.append(payload);props=schema['properties'];ids=list(payload['evidence'])[:1]
        if self.always_bad or self.bad_first and self.calls==1:return '{bad',{'input_tokens':10,'output_tokens':4,'done_reason':'stop'}
        if 'candidate' in props:r={'candidate':LABELS[0],'evidence_ids':ids,'concern':'none','interpretation':'Synthetic test review.'}
        elif 'material_issue' in props:r={'evidence_ids':ids,'material_issue':False,'issue':'none','interpretation':'Synthetic test audit.'}
        else:r={'action':'accept' if payload.get('rechecked') else self.route,'focus':'network','evidence_ids':ids,'interpretation':'Synthetic test route.'}
        return json.dumps(r),{'input_tokens':10,'output_tokens':35,'done_reason':'stop'}
    def classify(self,case,detailed=False,adapted=True):
        return FakeTool().predict(case,detailed),{'input_tokens':50,'output_tokens':1,'done_reason':'length'}

class WorkflowTests(Fixtures):
    def run_trace(self,system='collaborative',client=None,backend='telemetry',case=None):
        return Runner(self.cfg,FakeTool(),client or FakeClient(),backend,threshold=.8).run(case or self.case,system,42)
    def test_four_roles_and_raw_inspection_change_prediction(self):
        r=self.run_trace();self.assertEqual(r['execution_status'],'ok');self.assertTrue(r['recheck_used']);self.assertEqual(r['diagnosis'],LABELS[4])
        self.assertEqual({e['name'] for e in r['events'] if e['kind']=='agent'},{'forwarding','network','audit','coordinator'})
        self.assertEqual(r['model_calls'],6);self.assertEqual(r['tool_calls'],5)
    def test_no_recheck_removes_only_inspection_path(self):
        r=self.run_trace('no_recheck');self.assertFalse(r['recheck_used']);self.assertEqual(r['diagnosis'],LABELS[0]);self.assertEqual(r['model_calls'],4)
    def test_single_has_same_optional_raw_tool(self):
        r=self.run_trace('single');self.assertTrue(r['recheck_used']);self.assertEqual(r['diagnosis'],LABELS[4]);self.assertEqual(r['model_calls'],2)
    def test_one_shared_repair_recovers(self):
        r=self.run_trace(client=FakeClient(bad_first=True));self.assertEqual(r['execution_status'],'ok');self.assertEqual(r['repairs'],1);self.assertEqual(r['model_calls'],7)
    def test_invalid_model_response_fails_without_silent_class(self):
        r=self.run_trace(client=FakeClient(always_bad=True));self.assertEqual(r['execution_status'],'failed');self.assertIsNone(r['diagnosis']);self.assertEqual(r['model_calls'],2)
    def test_missing_family_is_explicit_abstention(self):
        for condition in ['no_external','no_conditions']:
            r=self.run_trace('telemetry',case=masked(self.case,condition));self.assertEqual(r['diagnosis'],LABELS[-1]);self.assertEqual(r['execution_status'],'ok')
    def test_adapted_classifier_and_reviews_fit_budget(self):
        r=self.run_trace(backend='adapted',client=FakeClient(bad_first=True));self.assertEqual(r['execution_status'],'ok');self.assertEqual(r['model_calls'],9);self.assertEqual(r['tool_calls'],5)
    def test_specialists_see_different_views_without_proposals(self):
        client=FakeClient(route='accept');self.run_trace(client=client)
        a,b=client.payloads[:2];self.assertIn('F.ratio',a['evidence']);self.assertNotIn('C.queue.mean',a['evidence']);self.assertIn('C.queue.mean',b['evidence']);self.assertNotIn('F.ratio',b['evidence'])
        self.assertNotIn('proposal',a);self.assertNotIn('proposal',b)
    def test_unknown_evidence_ids_do_not_pass(self):
        class BadIds(FakeClient):
            def review(self,*a,**kw):
                s,u=super().review(*a,**kw);r=json.loads(s);r['evidence_ids']=['FORBIDDEN_TARGET'];return json.dumps(r),u
        r=self.run_trace(client=BadIds());self.assertEqual(r['execution_status'],'failed')
    def test_no_implicit_reference_in_trace(self):
        r=self.run_trace();self.assertNotIn('reference',r)
    def test_model_call_budget_enforced(self):
        cfg={**self.cfg,'max_model_calls':2}
        r=Runner(cfg,FakeTool(),FakeClient(),threshold=.8).run(self.case)
        self.assertEqual(r['execution_status'],'failed');self.assertEqual(r['model_calls'],2)

def row(truth,pred,system='collaborative',seed=42,index=0):
    return {'reference':{'label':truth,'sample_id':str(index),'split':'validation','index':index,'session':str(index)},
        'diagnosis':pred,'grouped_diagnosis':group(pred) if pred else None,'system':system,'seed':seed,'condition':'full',
        'execution_status':'ok' if pred else 'failed','runtime_seconds':1.,'model_calls':4,'tool_calls':3,'input_tokens':100,'output_tokens':100,'events':[]}

class EvaluationTests(Fixtures):
    def test_failures_keep_scheduled_denominator(self):
        rows=[row(LABELS[0],None,index=0),row(LABELS[3],LABELS[3],index=1),row(LABELS[-1],LABELS[-1],index=2)]
        m=metrics(rows);self.assertEqual(m['failure_rate'],1/3);self.assertEqual(m['coverage'],1/3);self.assertEqual(m['false_accusations']['denominator'],1);self.assertEqual(sum(map(sum,m['confusion_matrix'])),3)
    def test_binary_baseline_has_no_six_class_score(self):
        r=row(LABELS[0],None,system='threshold');r.update(execution_status='ok',grouped_diagnosis='benign')
        m=metrics([r]);self.assertIsNone(m['six_class_macro_f1']);self.assertEqual(m['coverage'],1);self.assertEqual(m['failure_rate'],0)
    def test_false_accusations_use_benign_denominator(self):
        m=metrics([row(LABELS[0],LABELS[3]),row(LABELS[3],LABELS[3],index=1),row(LABELS[-1],LABELS[3],index=2)])
        self.assertEqual(m['false_accusations'],{'numerator':1,'denominator':1,'rate':1.})
    def test_bootstrap_clusters_repeated_cases(self):
        rows=[row(label,label,system=s,seed=seed,index=i) for i,label in enumerate(LABELS) for seed in [17,42,73] for s in ['single','collaborative']]
        r=paired_bootstrap(rows,'single','collaborative',100);self.assertEqual(r['distinct_cases'],6);self.assertEqual(r['case_bootstrap_95_percentile_interval'],[0.,0.])
    def test_training_batches_have_no_omissions_or_duplicates(self):
        lengths=[20+i%23 for i in range(1003)]
        for epoch in range(3):
            out=batches(lengths,epoch);flat=[i for b in out for i in b]
            self.assertEqual(sorted(flat),list(range(1003)));self.assertTrue(all(0<len(b)<=32 for b in out))
        self.assertNotEqual(batches(lengths,0),batches(lengths,1));self.assertEqual(batches(lengths,0),batches(lengths,0))
    def test_lr_warmup_and_decay_are_bounded(self):
        values=[lr_factor(i,1300) for i in range(1300)];self.assertGreater(values[1],values[0]);self.assertLess(values[-1],values[100]);self.assertTrue(all(0<v<=1 for v in values))
    def test_resume_keeps_failure_and_rejects_modified_trace(self):
        from relay import experiments
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);jobs=[(self.case,self.targets[0],'validation',0,'single',42,'full')]
            class FailingRunner:
                count=0
                def __init__(self,*args):pass
                def run(self,*args):
                    FailingRunner.count+=1;r=row(LABELS[0],None,system='single');r.pop('reference');return r
            with patch.object(experiments,'ROOT',root),patch.object(experiments,'DiagnosticTool',FakeTool),patch.object(experiments,'Client',lambda c:FakeClient()),patch.object(experiments,'Runner',FailingRunner):
                r=experiments.execute_jobs(jobs,root/'run/traces',self.cfg,context='frozen')
                experiments.execute_jobs(jobs,root/'run/traces',self.cfg,context='frozen');self.assertEqual(FailingRunner.count,1)
                file=next((root/'run/traces').glob('*.json'));bad=read(file);bad['diagnosis']=LABELS[0];write(file,bad)
                with self.assertRaises(ValueError):experiments.execute_jobs(jobs,root/'run/traces',self.cfg,context='frozen')

if __name__=='__main__':unittest.main()

import ast
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
import urllib.request
from http.server import ThreadingHTTPServer
from relay.common import ROOT,read,write,verify_artifact,seal
from relay.common import digest
from relay.dashboard import State,handler
from relay.report import report
from test_research import row
from iov.schemas import LABELS
from test_research import FakeTool,FakeClient
from iov.data import load_dataset

class IntegrationTests(unittest.TestCase):
    def test_manifest_detects_corruption(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'weights.txt').write_text('verified');seal(p,{'scope':'test'})
            verify_artifact(p);(p/'weights.txt').write_text('changed')
            with self.assertRaises(ValueError):verify_artifact(p)

    def test_notebook_code_is_valid_and_outputs_are_empty(self):
        nb=read(ROOT/'notebooks/START_A100.ipynb');self.assertEqual(nb['nbformat'],4)
        for i,cell in enumerate(nb['cells']):
            source=''.join(cell['source'])
            if cell['cell_type']=='code':ast.parse(source,filename=f'cell_{i}')
        self.assertFalse(any(c.get('outputs') for c in nb['cells']))

    def test_report_outputs_recountable_predictions(self):
        rows=[row(label,label,system=system,seed=seed,index=i) for i,label in enumerate(LABELS) for seed in [17,42,73] for system in ['single','collaborative','no_recheck']]
        with tempfile.TemporaryDirectory() as d:
            result=report(rows,Path(d),scope='TEST FIXTURE — NOT RESEARCH RESULTS',expected=len(rows))
            self.assertTrue(result['complete']);self.assertEqual(result['completed'],54)
            self.assertEqual(len((Path(d)/'predictions.csv').read_text().splitlines()),55)
            self.assertIn('Synthetic dataset',(Path(d)/'report.html').read_text())
            self.assertEqual(len(read(Path(d)/'case_studies.json')),3)
            self.assertTrue((Path(d)/'collaborative_confusion.png').stat().st_size>1000)

    def test_real_http_dashboard_run_and_label_boundary(self):
        state=State();server=ThreadingHTTPServer(('127.0.0.1',0),handler(state))
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        url=f'http://127.0.0.1:{server.server_port}'
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        def get(path):
            with opener.open(url+path,timeout=10) as r:return json.load(r)
        try:
            with tempfile.TemporaryDirectory() as d:
                root=Path(d);write(root/'config.json',read(ROOT/'config.json'))
                with patch('relay.dashboard.ROOT',root):
                    cases=get('/api/cases');self.assertEqual(len(cases['cases']),1000);self.assertNotIn('label',cases['cases'][0])
                    req=urllib.request.Request(url+'/api/run',data=json.dumps({'index':0,'system':'telemetry','seed':42}).encode(),headers={'Content-Type':'application/json'},method='POST')
                    with opener.open(req,timeout=10) as response:self.assertEqual(response.status,202)
                    deadline=time.time()+10
                    while time.time()<deadline:
                        status=get('/api/status')
                        if not status['running']:break
                        time.sleep(.05)
                    self.assertFalse(status['running']);self.assertEqual(status['result']['execution_status'],'ok')
                    self.assertIn('reference',status['result']);self.assertTrue((root/'runs/demo/latest.json').exists())
                    # Agent/tool inputs have no reference target; only the completed outer trace does.
                    self.assertNotIn('sample_id',json.dumps(status['result']['events']))
        finally:server.shutdown();server.server_close();thread.join(timeout=2)

    def test_validation_final_and_resume_orchestration_with_mock_models(self):
        """Exercise the whole expensive-stage control flow without claiming GPU execution."""
        from relay import experiments as ex
        cases,targets=load_dataset(ROOT/'monitoring-dataset/medium_validation_sft.jsonl')
        indices=[next(i for i,t in enumerate(targets) if t.label==label) for label in LABELS]
        cases=[cases[i] for i in indices];targets=[targets[i] for i in indices]
        truth={c.case_id:t.label for c,t in zip(cases,targets)}
        class Model(FakeClient):
            def __init__(self,cfg):super().__init__()
            def probe(self):return {'test':True}
        class Workflow:
            calls=0
            def __init__(self,*args):pass
            def run(self,c,system,seed):
                Workflow.calls+=1;r=row(truth[c.case_id],truth[c.case_id],system=system,seed=seed)
                r.pop('reference');r.update(case_id=c.case_id,condition=c.condition,recheck_used=False,error=None)
                return r
        cfg={**read(ROOT/'config.json'),'validation_cases_per_class':1,'run_robustness':False}
        from contextlib import ExitStack
        with tempfile.TemporaryDirectory() as d,ExitStack() as stack:
            root=Path(d);write(root/'artifacts/learned/selection.json',read(ROOT/'artifacts/learned/selection.json'))
            write(root/'artifacts/learned/manifest.json',{'test':True})
            fake_plan={'splits':{'fixture.jsonl':{'indices':list(range(6))}}}
            replacements={'ROOT':root,'config':lambda:cfg,'identity':lambda c:{'model':'MOCK — NO GPU'},
                          'development':lambda:(cases,targets,cases,targets,{'fixture':6}),
                          'DiagnosticTool':FakeTool,'Client':Model,'Runner':Workflow,
                          'prepare':lambda **kw:fake_plan,'check_data_plan':lambda p:None,
                          'load_dataset':lambda p:(cases,targets)}
            for name,value in replacements.items():stack.enter_context(patch.object(ex,name,value))
            gate=ex.validation(workers=2);self.assertTrue(gate['passed']);first_calls=Workflow.calls
            policy_before=(root/'artifacts/policy.json').read_bytes()
            ex.validation(workers=2);self.assertEqual(Workflow.calls,first_calls)
            self.assertEqual(policy_before,(root/'artifacts/policy.json').read_bytes())
            ex.final(workers=2);after_final=Workflow.calls;complete=read(root/'runs/final/completed.json')
            self.assertEqual(complete['actual'],84);self.assertEqual(complete['expected'],84)
            ex.final(workers=2);self.assertEqual(Workflow.calls,after_final)
            cfg['temperature']=.2
            with self.assertRaises(ValueError):ex.final(workers=2)

    def test_finished_package_is_self_contained_and_detects_trace_changes(self):
        import zipfile
        from relay import package as packager
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'project with spaces';root.mkdir()
            (root/'00_START_HERE.html').write_text('TEST GUIDE')
            (root/'config.json').write_text('{}')
            for name in ['artifacts/export','artifacts/learned']:
                folder=root/name;folder.mkdir(parents=True)
                (folder/('relay-iov-q4_k_m.gguf' if name.endswith('export') else 'models.joblib')).write_bytes(b'TEST FIXTURE - NOT A MODEL')
                seal(folder,{'test_fixture':True})
            r=row(LABELS[0],LABELS[0]);r['trace_sha256']=digest(r)
            write(root/'runs/final/traces/fixture.json',r)
            write(root/'runs/final/completed.json',{'actual':1,'expected':1})
            write(root/'runs/final/frozen_plan.json',{'identity':{'code':'fixture'}})
            with patch.object(packager,'ROOT',root),patch.object(packager,'code_hash',lambda:'fixture'):
                output=packager.package(Path(d)/'finished.zip')
                with zipfile.ZipFile(output) as z:
                    self.assertIsNone(z.testzip());self.assertIn('relay-iov/00_START_HERE.html',z.namelist())
                    self.assertIn('relay-iov/artifacts/export/relay-iov-q4_k_m.gguf',z.namelist())
                    self.assertIn('relay-iov/FINISHED_MANIFEST.json',z.namelist())
                packager.verify()
                r['diagnosis']=LABELS[3];write(root/'runs/final/traces/fixture.json',r)
                with self.assertRaises(ValueError):packager.package(Path(d)/'changed.zip')

if __name__=='__main__':unittest.main()

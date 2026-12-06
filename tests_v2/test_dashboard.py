"""Dashboard integration: real HTTP server, v3 systems runnable, v3 replays listed, no path traversal."""
import json
import shutil
import threading
import time
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from relay import dashboard
from relay.common import ROOT, write
from tests_v2.test_arbitration import CsvTool, Scripted, load_dataset


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cases, targets = load_dataset(ROOT / 'monitoring-dataset/medium_validation_sft.jsonl')
        state = dashboard.State.__new__(dashboard.State)
        state.cases, state.targets, state.tool = cases, targets, CsvTool(cases)
        state.lock = threading.Lock(); state.running = False; state.events = []; state.result = None; state.error = None; state.replays = None
        cls.temporary = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temporary.name)
        write(cls.root / 'config.json', json.loads((ROOT / 'config.json').read_text()))
        shutil.copytree(ROOT / 'relay/web', cls.root / 'relay/web')
        cls.root_patch = patch.object(dashboard, 'ROOT', cls.root)
        cls.root_patch.start()
        cls.state = state; cls._client = dashboard.Client; dashboard.Client = lambda cfg: Scripted('oracle')
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), dashboard.handler(state)); cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.folder = cls.root / 'runs/fresh_test_unittest'; (cls.folder / 'traces').mkdir(parents=True, exist_ok=True)
        cls.leaf = 'a' * 24 + '.json'
        write(cls.folder / 'traces' / cls.leaf, {'condition': 'full', 'system': 'arbitrated', 'seed': 17, 'diagnosis': 'uncertain_needs_more_evidence',
                                                  'reference': {'sample_id': 'demo-1', 'label': 'x'}, 'arbitration': {'overridden': True}, 'events': []})

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); dashboard.Client = cls._client; cls.root_patch.stop(); cls.temporary.cleanup()

    def get(self, path):
        try:
            with urllib.request.urlopen(f'http://127.0.0.1:{self.port}{path}', timeout=20) as r: return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e: return e.code, json.loads(e.read())

    def post(self, body, headers=None):
        req = urllib.request.Request(f'http://127.0.0.1:{self.port}/api/run', json.dumps(body).encode(), {'Content-Type': 'application/json', **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=20) as r: return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e: return e.code, json.loads(e.read())

    def wait(self):
        for _ in range(200):
            status, s = self.get('/api/status')
            if not s['running']: return s
            time.sleep(.1)
        self.fail('run did not finish')

    def test_every_v3_system_is_runnable_and_returns_the_v3_record(self):
        for system in ['arbitrated', 'arb_single', 'arb_no_recheck', 'arb_no_agents']:
            self.assertEqual(self.post({'index': 3, 'system': system, 'seed': 42})[0], 202, system)
            s = self.wait(); self.assertIsNone(s['error']); r = s['result']
            self.assertEqual(s['request'], {'index': 3, 'system': system, 'seed': 42})
            self.assertIsInstance(s['run_id'], str)
            self.assertEqual(r['execution_status'], 'ok'); self.assertIn('arbitration', r); self.assertIn('grounded_justification', r['decision'])
            self.assertIn('permitted_options', r) if system in {'arbitrated', 'arb_single', 'arb_no_recheck'} else None

    def test_unknown_system_and_bad_index_are_rejected(self):
        self.assertEqual(self.post({'index': 0, 'system': 'nonsense'})[0], 400)
        self.assertEqual(self.post({'index': 10 ** 6, 'system': 'arbitrated'})[0], 400)

    def test_v3_replays_are_listed_flagged_and_loadable(self):
        status, rows = self.get('/api/replays'); self.assertEqual(status, 200)
        mine = [r for r in rows if r['file'] == 'fresh_test_unittest/' + self.leaf]
        self.assertEqual(len(mine), 1); self.assertIn('⚑', mine[0]['name'])
        status, trace = self.get('/api/replay?file=' + urllib.request.quote(mine[0]['file'])); self.assertEqual(status, 200); self.assertEqual(trace['system'], 'arbitrated')

    def test_replay_rejects_traversal_and_foreign_folders(self):
        for bad in ['../final/' + self.leaf, 'final/../../config.json', 'evil/' + self.leaf, 'final/' + 'z' * 24 + '.json', 'fresh_test_unittest/../../relay/common.py',
                    'fresh_test_unittest/%2e%2e/x.json', '/etc/passwd']:
            self.assertEqual(self.get('/api/replay?file=' + urllib.request.quote(bad, safe=''))[0], 400, bad)

    def test_static_page_offers_current_methods_without_historical_choices(self):
        page = (ROOT / 'relay/web/index.html').read_text(encoding='utf-8')
        for system in ['reviewed', 'reviewed_single', 'reviewed_no_recheck', 'reviewed_no_agents', 'telemetry']:
            self.assertIn(f'value="{system}"', page)
        for system in ['arbitrated', 'arb_single', 'arb_no_recheck', 'arb_no_agents', 'collaborative', 'adapted']:
            self.assertNotIn(f'value="{system}"', page)
        self.assertLess(page.index('value="reviewed"'), page.index('value="telemetry"'))
        self.assertNotIn('id="seed"', page)



    def test_replay_metadata_does_not_modify_saved_trace(self):
        path = self.folder / 'traces' / self.leaf
        before = path.read_bytes()
        status, trace = self.get('/api/replay?file=fresh_test_unittest/' + self.leaf)
        self.assertEqual(status, 200)
        self.assertEqual(trace['_display']['source_folder'], 'fresh_test_unittest')
        self.assertEqual(trace['_display']['trace_integrity'], 'not sealed')
        self.assertEqual(before, path.read_bytes())

    def test_corrupt_sealed_replay_is_refused(self):
        name = 'b' * 24 + '.json'
        path = self.folder / 'traces' / name
        write(path, {'trace_sha256': '0' * 64, 'diagnosis': 'tampered'})
        try:
            status, body = self.get('/api/replay?file=fresh_test_unittest/' + name)
            self.assertEqual(status, 400)
            self.assertIn('integrity', body['error'])
        finally:
            path.unlink()

    def test_invalid_seed_fractional_index_and_foreign_origin_are_rejected(self):
        for body in [{'index': .5, 'system': 'telemetry'}, {'index': True, 'system': 'telemetry'},
                     {'index': 1, 'system': 'telemetry', 'seed': -1}, {'index': 1, 'system': 'telemetry', 'seed': True}]:
            self.assertEqual(self.post(body)[0], 400)
        self.assertEqual(self.post({'index': 0, 'system': 'telemetry'}, {'Origin': 'https://example.invalid'})[0], 400)
        self.assertEqual(self.post({'index': 0, 'system': 'telemetry'}, {'Origin': 'http://localhost:1'})[0], 400)

    def test_results_route_does_not_expose_arbitrary_project_files(self):
        for name in ['config.json', 'runs/final/../../config.json', 'reports/v3_3_audit/../../../config.json']:
            self.assertEqual(self.get('/results/' + name)[0], 400)
        with urllib.request.urlopen(f'http://127.0.0.1:{self.port}/results') as response:
            text = response.read().decode()
            self.assertIn('Performance evaluation', text)
            self.assertIn('id="page-evaluation"', text)


if __name__ == '__main__':
    unittest.main()

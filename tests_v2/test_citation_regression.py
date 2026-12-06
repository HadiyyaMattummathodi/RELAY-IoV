"""Regressions for the validation-pilot citation failure, without GPU inference."""
import json
import os
import unittest
from unittest.mock import patch

from relay.contracts import Review, Audit, Route
from test_research import Fixtures, FakeClient, FakeTool
from relay.workflow import Runner


class CitationRegressionTests(Fixtures):
    def run_client(self, client, system='collaborative'):
        return Runner(self.cfg, FakeTool(), client, threshold=.8).run(self.case, system, 42)

    def test_all_post_inspection_roles_can_cite_supplied_raw_and_derived_values(self):
        class RawClient(FakeClient):
            seen = []
            def review(self, system, payload, schema, seed, max_tokens):
                text, usage = super().review(system, payload, schema, seed, max_tokens)
                answer = json.loads(text)
                allowed = schema['properties']['evidence_ids']['items']['enum']
                expected = set(payload['evidence'])
                if 'raw_inspection' in payload:
                    raw = payload['raw_inspection']
                    expected |= set(raw['samples']) | set(raw['additional_features'])
                    ids = [next(iter(raw['samples'])), next(iter(raw['additional_features']))]
                    answer['evidence_ids'] = ids
                    self.seen.append(ids)
                assert set(allowed) == expected
                return json.dumps(answer), usage
        for system, expected_calls in [('single', 1), ('collaborative', 2)]:
            with self.subTest(system=system):
                client = RawClient(); client.seen = []
                trace = self.run_client(client, system)
                self.assertEqual(trace['execution_status'], 'ok', trace['error'])
                self.assertEqual(len(client.seen), expected_calls)
                self.assertEqual(trace['repairs'], 0)

    def test_raw_id_is_rejected_before_inspection_even_if_model_ignores_schema(self):
        class Premature(FakeClient):
            def review(self, *args):
                text, usage = super().review(*args)
                answer = json.loads(text); answer['evidence_ids'] = ['C.queue.raw']
                return json.dumps(answer), usage
        trace = self.run_client(Premature())
        self.assertEqual(trace['execution_status'], 'failed')
        self.assertFalse(trace['recheck_used'])

    def test_unseen_id_is_rejected_after_inspection(self):
        class Unseen(FakeClient):
            def review(self, system, payload, *args):
                text, usage = super().review(system, payload, *args)
                if 'raw_inspection' in payload:
                    answer = json.loads(text); answer['evidence_ids'] = ['C.invented.raw']
                    text = json.dumps(answer)
                return text, usage
        trace = self.run_client(Unseen())
        self.assertEqual(trace['execution_status'], 'failed')
        self.assertTrue(trace['recheck_used'])

    def test_role_schema_excludes_other_roles_evidence_and_abbreviated_ids(self):
        class Inspect(FakeClient):
            def review(self, system, payload, schema, *args):
                allowed = schema['properties']['evidence_ids']['items']['enum']
                assert set(allowed) == set(payload['evidence'])
                assert 'C.downstream_rssi' not in allowed
                assert 'C.upstream_rssi' not in allowed
                assert not any(x.endswith('.raw') for x in allowed)
                return super().review(system, payload, schema, *args)
        trace = self.run_client(Inspect(route='accept'), 'no_recheck')
        self.assertEqual(trace['execution_status'], 'ok')
        # A role-specific enum must not mutate shared contracts for the next role/case.
        for contract in (Review, Audit, Route):
            self.assertNotIn('enum', contract.model_json_schema()['properties']['evidence_ids']['items'])

    def test_repair_supplies_exact_allowed_ids_and_keeps_one_repair_budget(self):
        class Abbreviated(FakeClient):
            def review(self, system, payload, schema, *args):
                text, usage = super().review(system, payload, schema, *args)
                if self.calls == 1:
                    answer = json.loads(text); answer['evidence_ids'] = ['C.downstream_rssi']
                    text = json.dumps(answer)
                elif self.calls == 2:
                    assert payload['allowed_evidence_ids'] == schema['properties']['evidence_ids']['items']['enum']
                return text, usage
        trace = self.run_client(Abbreviated(route='accept'))
        self.assertEqual(trace['execution_status'], 'ok')
        self.assertEqual(trace['repairs'], 1)

    def test_recorded_failures_distinguish_visible_raw_ids_from_invalid_abbreviations(self):
        from relay.common import ROOT, read
        from relay.learning import DiagnosticTool
        fixture = read(ROOT/'tests_v2/fixtures/citation_failures.json')
        self.assertEqual(len(fixture['cases']), 14)
        class Replay:
            def __init__(self, responses):
                self.responses = iter(responses); self.schema_rejections = 0
            def review(self, system, payload, schema, *args):
                text = next(self.responses)
                ids = json.loads(text)['evidence_ids']
                allowed = schema['properties']['evidence_ids']['items']['enum']
                self.schema_rejections += bool(set(ids)-set(allowed))
                # Deliberately bypass schema generation to test independent validation.
                return text, {'input_tokens': 0, 'output_tokens': 0, 'done_reason': 'stop'}
        tool = DiagnosticTool()
        for item in fixture['cases']:
            with self.subTest(validation_index=item['index']):
                client = Replay(item['responses'])
                trace = Runner(self.cfg, tool, client, threshold=.8).run(
                    self.cases[item['index']], 'collaborative', 42)
                if item['index'] in {41, 310, 367}:
                    self.assertEqual(trace['execution_status'], 'failed')
                    self.assertEqual(client.schema_rejections, 2)
                else:
                    self.assertEqual(trace['execution_status'], 'ok', trace['error'])
                    self.assertTrue(trace['recheck_used'])
                    self.assertEqual(trace['repairs'], int(item['index'] == 8))

    def test_report_overrides_unavailable_notebook_backend_before_import(self):
        # A fresh interpreter is necessary: matplotlib might already be imported here.
        import subprocess
        import sys
        from relay.common import ROOT
        code = """
import tempfile
from pathlib import Path
from relay.report import report
from test_research import row
from iov.schemas import LABELS
with tempfile.TemporaryDirectory() as d:
    report([row(x,x,index=i) for i,x in enumerate(LABELS)],Path(d),scope='TEST FIXTURE')
    assert (Path(d)/'collaborative_confusion.png').is_file()
"""
        env = {**os.environ, 'MPLBACKEND': 'module://nonexistent_notebook_backend',
               'PYTHONPATH': os.pathsep.join([str(ROOT), str(ROOT/'tests_v2')])}
        result = subprocess.run([sys.executable, '-c', code], cwd=ROOT, env=env,
                                text=True, capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()

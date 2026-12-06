"""Regression coverage for the actual reviewed-run reporting omissions."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from relay.common import digest
from relay.evaluation_view import evaluation_summary
from relay.revised import collapse_report, execution_diagnostics
from relay.report import paired_bootstrap
from relay.v3report import _check_plan, evaluation_scope, v3report
from tests_v2.test_reporting_integrity import row


class ReportingV34Tests(unittest.TestCase):
    def test_new_workflow_claims_are_observed_and_separated_by_method(self):
        traces = [row(i, s, seed) for i in range(3) for s in ['reviewed', 'reviewed_single'] for seed in [17, 42]]
        for t in traces:
            t['claims'] = {'forwarding': {'claimed': ['no_anomaly', 'partial_loss', 'near_total_loss'][t['reference']['index']], 'accepted': True},
                           'network': {'claimed': 'none_supported', 'accepted': t['seed'] == 17}}
        result = collapse_report(traces)
        self.assertEqual(result['forwarding']['claim_records'], 12)
        self.assertEqual(result['forwarding']['distinct_cases'], 3)
        self.assertFalse(result['forwarding']['collapsed'])
        self.assertEqual(result['network']['rejected_claim_rate'], .5)
        self.assertEqual(result['network']['by_system']['reviewed_single']['claim_records'], 6)

    def test_repair_cost_does_not_hide_recovered_runs_or_terminal_failures(self):
        good, bad = row(0, 'reviewed_single'), row(1, 'reviewed_single')
        good['repairs'] = bad['repairs'] = 1; bad['execution_status'] = 'failed'
        good['events'] = [{'kind': 'validation_error', 'name': 'single', 'output': {'error': 'Missing citation'}},
                          {'kind': 'agent', 'name': 'single', 'output': {}}]
        d = execution_diagnostics([good, bad])['reviewed_single']
        self.assertEqual((d['repair_attempts'], d['repaired_successes'], d['failed_runs']), (2, 1, 1))
        self.assertEqual(d['validation_errors'], {'Missing citation': 1})

    def test_scope_comes_from_data_not_workflow_name(self):
        test = row(system='reviewed')
        dev = row(system='telemetry'); dev['reference']['split'] = 'medium_validation_sft.jsonl'
        self.assertEqual(evaluation_scope([test])['kind'], 'test')
        self.assertEqual(evaluation_scope([dev])['kind'], 'development')

    def test_conflicting_session_identity_cannot_change_bootstrap_units(self):
        a, b = row(system='reviewed'), row(system='telemetry')
        b['reference']['session'] = 'different-session'
        with self.assertRaisesRegex(ValueError, 'Conflicting reference sessions'):
            paired_bootstrap([a, b], 'reviewed', 'telemetry', 100)

    def test_explicit_final_schedule_catches_missing_case_and_duplicate_jobs(self):
        plan = {'stage': 'assessment_v3_4', 'scheduled_jobs': [['test', 0, 'reviewed', 17, 'full']]}
        t = row(system='reviewed', seed=17); t['context'] = digest(plan)
        self.assertEqual(_check_plan([t], plan)['expected_jobs'], 1)
        plan['scheduled_jobs'].append(['test', 1, 'reviewed', 17, 'full']); t['context'] = digest(plan)
        with self.assertRaisesRegex(ValueError, '1 missing jobs'): _check_plan([t], plan)
        plan['scheduled_jobs'] = [plan['scheduled_jobs'][0]] * 2; t['context'] = digest(plan)
        with self.assertRaisesRegex(ValueError, 'Duplicate job'): _check_plan([t], plan)

    def _make_report(self, root):
        source = root / 'runs' / 'revised_validation_example'; source.mkdir(parents=True)
        (source / 'traces').mkdir()
        plan = {'stage': 'revised_validation', 'indices': [0], 'systems': ['reviewed', 'telemetry'],
                'seeds': [17], 'code': 'recorded-code'}
        (source / 'plan.json').write_text(json.dumps(plan))
        for system, seed in [('reviewed', 17), ('telemetry', 2026)]:
            t = row(0, system, seed); t['reference']['split'] = 'medium_validation_sft.jsonl'; t['context'] = digest(plan)
            t['trace_sha256'] = digest(t); (source / 'traces' / f'{system}.json').write_text(json.dumps(t))
        with patch('relay.v3report.ROOT', root), patch('relay.v3report.export_figures', return_value=[]):
            v3report(source)
        return source, root / 'reports/v3_4_audit/revised_validation_example'

    def test_dashboard_distinguishes_prior_source_and_checks_trace_mutations(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); source, report = self._make_report(root)
            with patch('relay.evaluation_view.code_hash', return_value='current-code'):
                out = evaluation_summary(root)
                self.assertEqual(out['status'], 'available')
                self.assertFalse(out['source']['source_matches_current'])
                self.assertEqual({s['id'] for s in out['systems']}, {'reviewed', 'telemetry'})
                self.assertTrue((report / 'system_comparison.csv').is_file())
                self.assertTrue((report / 'report_manifest.json').is_file())
                trace = source / 'traces/reviewed.json'; t = json.loads(trace.read_text()); t['seed'] = 42; trace.write_text(json.dumps(t))
                self.assertEqual(evaluation_summary(root)['status'], 'error')

    def test_dashboard_rejects_changed_derived_metric_even_when_traces_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); source, report = self._make_report(root)
            path = report / 'analysis.json'; a = json.loads(path.read_text())
            a['matched']['systems']['reviewed']['six_class_macro_f1'] = .999
            path.write_text(json.dumps(a))
            out = evaluation_summary(root)
            self.assertEqual(out['status'], 'error')
            self.assertIn('metrics differ', out['error'])


if __name__ == '__main__': unittest.main()

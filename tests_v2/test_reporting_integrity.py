"""Reporting regressions: cohorts, failure denominators, repeats and provenance."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from iov.schemas import LABELS, group
from relay.common import digest
from relay.report import metrics, paired_bootstrap, validate_comparison_rows
from relay.revised import paired_vs_baseline, recheck_effectiveness, seed_stability
from relay.v3report import analysis, case_level, case_studies, cohorts, load, tables, v3report, _check_plan


def row(index=0, system='telemetry', seed=2026, label=None, diagnosis=None):
    label = label or LABELS[index % len(LABELS)]
    diagnosis = diagnosis or label
    return {'reference': {'label': label, 'split': 'test', 'index': index, 'session': f'S{index}', 'sample_id': f'C{index}'},
            'case_id': f'case{index}', 'system': system, 'seed': seed, 'condition': 'full',
            'diagnosis': diagnosis, 'grouped_diagnosis': group(diagnosis), 'execution_status': 'ok',
            'recheck_used': False, 'events': [], 'runtime_seconds': 1.0, 'model_calls': 0,
            'tool_calls': 1, 'input_tokens': 0, 'output_tokens': 0, 'repairs': 0,
            'backend': 'telemetry', 'context': 'test-context', 'created_at': '2026-12-01T00:00:00+00:00'}


class ReportingIntegrityTests(unittest.TestCase):
    def test_threshold_has_grouped_metrics_without_fake_six_class_failures(self):
        traces = [row(0), row(3)]
        for index in [0, 3]:
            trace = row(index, 'threshold')
            trace.update(diagnosis=None, grouped_diagnosis='malicious')
            traces.append(trace)
        result = analysis(traces)
        threshold = result['matched']['systems']['threshold']
        self.assertIsNone(threshold['six_class_macro_f1'])
        self.assertIsNone(threshold['six_class_accuracy'])
        self.assertEqual(threshold['failure_rate'], 0.0)
        self.assertEqual(threshold['false_accusations']['numerator'], 1)
        self.assertEqual(threshold['malicious_detection']['recall'], 1.0)
        paired = result['matched']['paired_vs_telemetry']['threshold']
        self.assertNotIn('six_class_accuracy', paired)
        self.assertNotIn('six_class_macro_f1', paired)
        self.assertEqual(paired['grouped_accuracy']['mean_difference_vs_telemetry'], -.5)
        self.assertIn('N/A (grouped only)', tables(traces, result=result))

    def test_optional_cpu_baselines_are_scheduled_once_per_case(self):
        from types import SimpleNamespace
        from relay import revised
        from relay.common import ROOT as project_root, read
        cfg = read(project_root / 'config.json')
        capture = {}
        def execute(jobs, *args): capture['jobs'] = jobs; return []
        def plan(folder, *args): folder.mkdir(parents=True, exist_ok=True); return 'test'
        with tempfile.TemporaryDirectory() as temp, \
             patch('relay.revised.ROOT', Path(temp)), \
             patch('relay.data.development', return_value=([], [], list(range(6)), [SimpleNamespace(label=x) for x in LABELS], {})), \
             patch('relay.experiments.config', return_value=cfg), \
             patch('relay.experiments.evaluation_identity', return_value={}), \
             patch('relay.experiments.guarded_plan', side_effect=plan), \
             patch('relay.experiments.execute_jobs', side_effect=execute):
            (Path(temp) / 'artifacts').mkdir()
            (Path(temp) / 'artifacts/policy.json').write_text('{"backend":"telemetry"}')
            revised.revalidate(per_class=1, offline=True, systems=['threshold', 'telemetry_detail'], tag='cpu')
        for system in ['threshold', 'telemetry_detail']:
            jobs = [job for job in capture['jobs'] if job[4] == system]
            self.assertEqual(len(jobs), 6)
            self.assertEqual({job[5] for job in jobs}, {2026})

    def test_failed_run_with_leftover_label_cannot_score_as_correct(self):
        failed = row(label=LABELS[3]); failed['execution_status'] = 'failed'
        result = metrics([failed])
        self.assertEqual(result['failure_rate'], 1.0)
        self.assertEqual(result['malicious_detection']['recall'], 0.0)
        self.assertEqual(result['confusion_matrix'][3][-1], 1)
        self.assertEqual(result['six_class_macro_f1'], 0.0)

    def test_failed_run_does_not_disappear_from_paired_denominator(self):
        failed = row(system='arbitrated', seed=17, label=LABELS[3]); failed['execution_status'] = 'failed'
        result = paired_vs_baseline([row(label=LABELS[3]), failed], resamples=100)['arbitrated']
        self.assertEqual(result['malicious_recall']['mean_difference_vs_telemetry'], -1.0)
        self.assertEqual(result['failed_run_fraction'], 1.0)

    def test_single_seed_cannot_establish_stability(self):
        result = seed_stability([row()])['telemetry']
        self.assertEqual(result['assessment'], 'not_tested_single_seed')
        self.assertIsNone(result['cases_with_identical_label_across_seeds'])

    def test_failed_repeat_does_not_look_stable(self):
        failed = row(seed=42); failed['execution_status'] = 'failed'
        result = seed_stability([row(seed=17), failed])['telemetry']
        self.assertEqual(result['assessment'], 'incomplete_or_failed')
        self.assertEqual(result['cases_with_failed_runs'], 1)

    def test_duplicate_jobs_and_missing_seed_panels_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            validate_comparison_rows([row(), row()])
        with self.assertRaisesRegex(ValueError, 'Incomplete seed'):
            validate_comparison_rows([row(seed=17), row(seed=42), row(index=1, seed=17)])

    def test_conflicting_truth_for_a_paired_case_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Conflicting reference'):
            paired_vs_baseline([row(), row(system='single', label=LABELS[1])], resamples=100)

    def test_macro_f1_bootstrap_averages_repeats_within_case(self):
        rows = [row(i) for i in range(6)] + [row(i, 'single', seed) for i in range(6) for seed in [17, 42, 73]]
        result = paired_bootstrap(rows, 'single', 'telemetry', 100)
        self.assertEqual(result['distinct_cases'], 6)
        self.assertEqual(result['macro_f1_difference'], 0.0)
        self.assertEqual(result['case_bootstrap_95_percentile_interval'], [0.0, 0.0])

    def test_bootstrap_keeps_cases_from_one_session_together(self):
        rows = [row(0, diagnosis=LABELS[1]), row(1),
                row(0, 'single', 17), row(1, 'single', 17, diagnosis=LABELS[0])]
        for trace in rows: trace['reference']['session'] = 'one-session'
        result = paired_vs_baseline(rows, resamples=100)['single']
        self.assertEqual(result['distinct_sessions'], 1)
        self.assertEqual(result['bootstrap_unit'], 'session')
        self.assertEqual(result['six_class_accuracy']['ci95'], [0.0, 0.0])
        f1 = paired_bootstrap(rows, 'single', 'telemetry', 100)
        self.assertEqual(f1['distinct_sessions'], 1)

    def test_reviewed_no_agent_report_has_case_studies_without_claim_records(self):
        trace = row(3, 'reviewed_no_agents')
        trace['schema_version'] = 4
        trace['arbitration'] = {'original_diagnosis': LABELS[3], 'classifier_margin': None,
                                'overridden': False, 'rules_fired': [], 'review_flags': [],
                                'action': 'retain_learned_proposal'}
        trace['claims'] = {}
        trace['signals'] = {
            'forwarding': {'state': 'near_total_loss', 'measurements': {'F.ratio': .01}},
            'external_gap': {'state': 'consistent', 'measurements': {'X.ratio': .03}},
            'queue': {'state': 'not_full', 'measurements': {'C.queue.mean': 10., 'C.queue_drop': 2.}},
            'link': {'state': 'adequate', 'measurements': {'Q.local_rssi.mean': -60.}}}
        text = tables([trace]); studies = case_studies([trace])
        self.assertIn('Agent roles in the reviewed workflow', text)
        self.assertIn('Saved test results from their recorded source', studies)
        self.assertIn('No LLM specialist claim records', studies)
        self.assertIn('margin unavailable', studies)

    def test_cohort_expansion_is_not_mixed_into_primary_comparison(self):
        rows = [row(i, s) for i in range(8) for s in ['telemetry', 'arb_no_agents']]
        rows += [row(i, 'single', 17) for i in range(2)]
        matched, expanded, omitted = cohorts(rows)
        self.assertEqual(len(matched), 6)
        self.assertEqual(expanded[0]['cases'], 8)
        self.assertEqual(omitted, {'arb_no_agents': 6, 'single': 0, 'telemetry': 6})
        result = analysis(rows)
        self.assertEqual(result['matched']['systems']['telemetry']['distinct_cases'], 2)
        self.assertEqual(result['expansions'][0]['systems']['telemetry']['distinct_cases'], 8)

    def test_uninstrumented_v2_rechecks_have_unknown_effect(self):
        trace = row(system='single'); trace['recheck_used'] = True
        result = recheck_effectiveness([trace])['single']
        self.assertEqual(result['instrumentation'], 'not_recorded')
        self.assertIsNone(result['corrected'])
        self.assertIsNone(result['made_worse'])
        self.assertEqual(result['unobserved_outcome_runs'], 1)

    def test_recheck_repeats_are_counted_as_runs_and_one_case(self):
        rows = [row(system='arb_single', seed=s) for s in [17, 42, 73]]
        for trace in rows:
            trace['recheck_used'] = True
            trace['events'] = [{'kind': 'decision', 'name': 'recheck_outcome',
                                'output': {'before': LABELS[0], 'after': LABELS[1], 'changed': True}}]
        result = recheck_effectiveness(rows)['arb_single']
        self.assertEqual(result['runs'], 3)
        self.assertEqual(result['rechecked_distinct_cases'], 1)
        self.assertEqual(result['made_worse'], 3)

    def test_mixed_evidence_conditions_are_not_pooled_in_paired_comparison(self):
        masked = row(system='single'); masked['condition'] = 'no_external'
        with self.assertRaisesRegex(ValueError, 'conditions separately'):
            paired_vs_baseline([row(), masked], resamples=100)

    def test_report_uses_saved_run_config_and_does_not_claim_stability(self):
        text = tables([row()], {'config': {'model': 'saved-model'}, 'seeds': [17], 'code': 'old-code'})
        self.assertIn('saved-model', text)
        self.assertIn('not_tested_single_seed', text)
        self.assertNotIn('Diagnoses were identical across seeds in every system', text)
        self.assertIn('old-code', text)

    def test_exact_saved_plan_detects_a_whole_missing_case(self):
        plan = {'stage': 'revised_validation', 'indices': [0, 1], 'systems': ['telemetry'], 'seeds': [17]}
        trace = row(); trace['reference']['split'] = 'medium_validation_sft.jsonl'; trace['context'] = digest(plan)
        with self.assertRaisesRegex(ValueError, '1 missing jobs'):
            _check_plan([trace], plan)

    def test_report_checks_trace_hash_and_preserves_source_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); source = root / 'runs' / 'saved'; source.mkdir(parents=True)
            traces = source / 'traces'; traces.mkdir()
            trace = row(); trace['trace_sha256'] = digest(trace)
            path = traces / 'one.json'; path.write_text(json.dumps(trace))
            old = source / 'report_tables.md'; old.write_text('original report')
            before = {str(p.relative_to(source)): p.read_bytes() for p in source.rglob('*') if p.is_file()}
            with patch('relay.v3report.ROOT', root):
                result = v3report(source)
            self.assertEqual(result['matched']['distinct_cases'], 1)
            after = {str(p.relative_to(source)): p.read_bytes() for p in source.rglob('*') if p.is_file()}
            self.assertEqual(before, after)
            trace['diagnosis'] = LABELS[1]; path.write_text(json.dumps(trace))
            with self.assertRaisesRegex(ValueError, 'checksum mismatch'): load(source)


if __name__ == '__main__':
    unittest.main()

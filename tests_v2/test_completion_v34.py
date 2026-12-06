"""Completion/assessment safeguards, using synthetic fixtures only.

No real test cohort is selected or scored by this suite. The sole real-data
check confirms already-known development regression identities.
"""
import copy
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

from relay import completion as C
from relay.common import ROOT, code_hash, digest, file_hash, read, write


class LabelBlindTarget:
    def __init__(self, session): self.session = session
    @property
    def label(self): raise AssertionError('Selection accessed a reference label')


class CompletionSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cfg = {'seeds': [17, 42, 73], 'model': 'fixture'}
        write(self.root/'config.json', self.cfg)
        write(self.root/'artifacts/policy.json', {'backend': 'telemetry'})
        write(self.root/'provenance/retired_test_indices.json', {n: [] for n in C.SPLITS})
        for name in ['relay/a.py', 'iov/a.py', 'requirements.txt']:
            p = self.root/name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text('fixture\n')
        self.patches = [patch.object(C, 'ROOT', self.root), patch('relay.common.ROOT', self.root),
                        patch('relay.data.ROOT', self.root), patch('relay.package.verify', return_value={})]
        for p in self.patches: p.start(); self.addCleanup(p.stop)
        self.runtime = {'base_model': {'digest': 'fixture-model'}, 'learned_artifact': 'fixture-artifact'}

    def loaded(self, count=65):
        result = {}
        for name in C.SPLITS:
            p = self.root/'monitoring-dataset'/name; p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text('fixture dataset ' + name)
            result[name] = ([SimpleNamespace(case_id=name+str(i)) for i in range(count)],
                            [LabelBlindTarget(name+str(i)) for i in range(count)])
        return result

    def selection_patches(self, loaded):
        return (patch.object(C, 'load_dataset', side_effect=lambda p: loaded[Path(p).name]),
                patch.object(C, 'development', return_value=([], [], [], [], {'scope': 'fixture'})))

    def stage(self, validation=False):
        name = 'revised_validation_v3_4_validation' if validation else 'v3_4_preflight'
        folder = self.root/'runs'/name
        indices = list(range(120)) if validation else sorted(set(C.PREFLIGHT_CASES) | set(range(6)))
        plan = {'stage': 'revised_validation' if validation else 'preflight_v3_4',
                'tag': name, 'code': code_hash(), 'config': copy.deepcopy(self.cfg),
                'backend': 'telemetry', 'runtime_identity': copy.deepcopy(self.runtime),
                'indices': indices, 'seeds': [17, 42, 73]}
        if validation:
            plan['systems'] = C.LLM + C.CONTROLS
            jobs = [('medium_validation_sft.jsonl', i, s, seed, 'full') for i in indices for s in plan['systems']
                    for seed in (plan['seeds'] if s in C.LLM else [2026])]
        else:
            plan['control_indices'] = list(range(6))
            jobs = C._preflight_schedule(indices, plan['control_indices'], plan['seeds'])
            plan['scheduled_jobs'] = [list(j) for j in jobs]
        write(folder/'plan.json', plan)
        traces = [{'job': list(j), 'context': digest(plan), 'execution_status': 'ok', 'backend': 'telemetry',
                   'reference': {'split': j[0], 'index': j[1]}, 'system': j[2], 'seed': j[3], 'condition': j[4],
                   'diagnosis': 'honest_normal' if j[4] == 'full' else 'uncertain_needs_more_evidence',
                   'model_calls': 0} for j in jobs]
        return folder, plan, traces

    def receipt(self):
        check = {'success': True, 'code_hash': code_hash(), 'config_sha256': file_hash(self.root/'config.json'),
                 'steps': {'tests': {'exit_code': 0},
                           'live_preflight': {'passed': True, 'folder': 'runs/v3_4_preflight'}}}
        write(self.root/'reports/v3_4_local_checks/latest.json', check)
        return check

    def test_selection_is_label_blind_and_blocks_prior_sessions_and_telemetry(self):
        loaded = self.loaded(10); used = {n: {0} for n in C.SPLITS}
        first = C.SPLITS[0]
        loaded[first][1][1].session = 'development-session'
        loaded[first][0][2].case_id = 'development-content'
        # Sharing the session of an exposed case in another split is excluded.
        loaded[first][1][3].session = loaded[C.SPLITS[1]][1][0].session
        bs, bh = {'development-session'}, {'development-content'}
        result = C.choose_unscored(loaded, used, bs, bh, per_split=3)
        self.assertEqual(bs, {'development-session'}); self.assertEqual(bh, {'development-content'})
        self.assertFalse(set(result[first]['indices']) & {0, 1, 2, 3})
        sessions, hashes = [], []
        for name, spec in result.items():
            self.assertEqual(len(spec['indices']), 3)
            sessions.extend(loaded[name][1][i].session for i in spec['indices'])
            hashes.extend(loaded[name][0][i].case_id for i in spec['indices'])
        self.assertEqual(len(sessions), len(set(sessions)))
        self.assertEqual(len(hashes), len(set(hashes)))
        self.assertEqual(result, C.choose_unscored(loaded, used, bs, bh, per_split=3))

    def test_selection_deduplicates_between_new_splits_and_rejects_invalid_inputs(self):
        loaded = self.loaded(3); used = {n: set() for n in C.SPLITS}
        for name in C.SPLITS:
            for target in loaded[name][1]: target.session = 'shared-session'
        with self.assertRaisesRegex(ValueError, 'disjoint unscored'):
            C.choose_unscored(loaded, used, set(), set(), per_split=1)
        for bad in [0, -1, True, 1.5]:
            with self.assertRaisesRegex(ValueError, 'positive integer'):
                C.choose_unscored(loaded, used, set(), set(), per_split=bad)

    def test_prior_plan_formats_and_failed_trace_exposures_are_excluded(self):
        split = C.SPLITS[0]
        write(self.root/'artifacts/fresh_selection.json', {'splits': {split: {'indices': [1], 'llm_indices': [2]}}})
        write(self.root/'runs/old/plan.json', {'fresh_plan': {'splits': {split: {'extra_indices': [3]}}}})
        write(self.root/'provenance/older_plan.json', {'splits': {split: {'indices': [4]}}})
        tr = {'reference': {'split': split, 'index': 5}, 'execution_status': 'failed'}
        tr['trace_sha256'] = digest(tr); write(self.root/'runs/old/traces/failure.json', tr)
        used, sources = C.recorded_exclusions()
        self.assertEqual(used[split], {1, 2, 3, 4, 5}); self.assertEqual(len(sources), 3)
        tr['reference']['index'] = 6; write(self.root/'runs/old/traces/failure.json', tr)
        with self.assertRaisesRegex(ValueError, 'saved test trace changed'): C.recorded_exclusions()

    def test_boolean_indices_cannot_be_hidden_by_set_coercion(self):
        with self.assertRaisesRegex(ValueError, 'invalid indices'):
            C._selection_indices({'splits': {C.SPLITS[0]: {'indices': [1, True]}}})

    def test_frozen_selection_resumes_without_reselection_and_binds_protocol(self):
        loaded = self.loaded(); p1, p2 = self.selection_patches(loaded)
        with p1, p2:
            original = C.prepare_assessment(self.runtime)
            path = self.root/'artifacts/data_plan_v3_4_assessment.json'; before = path.read_bytes()
            self.assertEqual(C.prepare_assessment(self.runtime), original)
            self.assertEqual(path.read_bytes(), before)
            for changes in [{'tag': 'another-tag'}, {'runtime_identity': {'base_model': {'digest': 'changed'}}}]:
                with self.assertRaisesRegex(ValueError, 'changed after selection'):
                    C.prepare_assessment(**{'runtime_identity': self.runtime, **changes})
            write(self.root/'config.json', {**self.cfg, 'temperature': .9})
            with self.assertRaisesRegex(ValueError, 'changed after selection'):
                C.prepare_assessment(self.runtime)
            self.assertEqual(path.read_bytes(), before)

    def test_new_independent_exposure_invalidates_frozen_unseen_claim_but_own_resume_does_not(self):
        loaded = self.loaded(); p1, p2 = self.selection_patches(loaded)
        with p1, p2:
            original = C.prepare_assessment(self.runtime); split = C.SPLITS[0]
            index = original['splits'][split]['indices'][0]
            tr = {'reference': {'split': split, 'index': index}, 'execution_status': 'failed'}
            tr['trace_sha256'] = digest(tr)
            write(self.root/'runs/v3_4_assessment/traces/partial.json', tr)
            self.assertEqual(C.prepare_assessment(self.runtime), original)
            write(self.root/'runs/independent/traces/exposed.json', tr)
            with self.assertRaisesRegex(ValueError, 'Another recorded experiment'):
                C.prepare_assessment(self.runtime)

    def test_no_bare_success_boolean_is_a_completion_receipt(self):
        good = {'complete': True, 'scheduled_runs': 10, 'completed_runs': 10, 'failed_runs': {}}
        self.assertTrue(C.passed(good))
        for bad in [{}, {'complete': True}, {**good, 'failed_runs': {'reviewed': 1}},
                    {**good, 'completed_runs': 9}, {**good, 'scheduled_runs': 0, 'completed_runs': 0},
                    {**good, 'availability_guards': {'unexpected_model_calls': 1}}]:
            self.assertFalse(C.passed(bad), bad)

    def test_direct_assessment_and_complete_both_stop_before_work_when_checks_missing(self):
        with patch.object(C, 'prepare_assessment') as select, patch('relay.experiments.evaluation_identity') as identify:
            for fn in [C.assessment, C.complete]:
                with self.assertRaisesRegex(ValueError, '04_FINAL_CHECKS'):
                    fn()
            select.assert_not_called(); identify.assert_not_called()

    def test_receipt_requires_current_source_config_and_real_tests(self):
        _, _, traces = self.stage(); good = self.receipt()
        with patch('relay.v3report.load', return_value=traces):
            C.require_current_checks(self.runtime)
            for field, value in [('code_hash', 'old'), ('config_sha256', 'old'), ('success', False)]:
                write(self.root/'reports/v3_4_local_checks/latest.json', {**good, field: value})
                with self.assertRaisesRegex(ValueError, '04_FINAL_CHECKS'): C.require_current_checks()
            bad = copy.deepcopy(good); bad['steps']['tests'] = 'skipped'
            write(self.root/'reports/v3_4_local_checks/latest.json', bad)
            with self.assertRaisesRegex(ValueError, '04_FINAL_CHECKS'): C.require_current_checks()

    def test_preflight_actual_failures_masks_and_missing_runs_override_success_receipt(self):
        folder, plan, traces = self.stage(); self.receipt()
        for bad in [traces[:-1], [{**traces[0], 'execution_status': 'failed'}, *traces[1:]],
                    [*traces[:-1], {**traces[-1], 'model_calls': 1}],
                    [*traces[:-1], {**traces[-1], 'diagnosis': 'honest_normal'}]]:
            with patch('relay.v3report.load', return_value=bad):
                with self.assertRaises(ValueError): C.require_current_checks(self.runtime)
        # The source schedule itself cannot silently drop masked checks.
        plan['scheduled_jobs'] = plan['scheduled_jobs'][:-1]; write(folder/'plan.json', plan)
        with patch('relay.v3report.load', return_value=traces):
            with self.assertRaisesRegex(ValueError, 'complete unique schedule'): C.require_current_checks(self.runtime)

    def test_assessment_requires_current_matching_successful_validation(self):
        with self.assertRaisesRegex(ValueError, '05_COMPLETE_PROJECT'):
            C.require_current_validation(self.cfg, 'telemetry', self.runtime)
        _, _, traces = self.stage(validation=True)
        with patch('relay.v3report.load', return_value=traces):
            C.require_current_validation(self.cfg, 'telemetry', self.runtime)
            with self.assertRaisesRegex(ValueError, 'runtime changed'):
                C.require_current_validation(self.cfg, 'telemetry', {'base_model': {'digest': 'different'}})
        with patch('relay.v3report.load', return_value=[{**traces[0], 'execution_status': 'failed'}, *traces[1:]]):
            with self.assertRaisesRegex(ValueError, 'failed execution'):
                C.require_current_validation(self.cfg, 'telemetry', self.runtime)

    def test_direct_assessment_cannot_select_cases_before_validation_passes(self):
        with patch.object(C, 'require_current_checks'), patch('relay.experiments.config', return_value=self.cfg), \
                patch('relay.experiments.evaluation_identity', return_value=self.runtime), \
                patch.object(C, 'prepare_assessment') as select, patch.object(C, '_run') as run:
            with self.assertRaisesRegex(ValueError, '05_COMPLETE_PROJECT'):
                C.assessment()
            select.assert_not_called(); run.assert_not_called()

    def test_stage_reports_failures_without_changing_the_saved_result_to_success(self):
        folder = self.root/'runs/fixture'; plan = {'stage': 'fixture', 'code': code_hash(),
                                                 'config': self.cfg, 'backend': 'telemetry'}
        jobs = [(object(), object(), 'medium_validation_sft.jsonl', 0, 'reviewed', 42, 'full')]
        failed = {'condition': 'full', 'execution_status': 'failed', 'diagnosis': None, 'error': 'fixture failure'}
        original = copy.deepcopy(failed)
        with patch('relay.experiments.execute_jobs', return_value=[failed]), \
                patch('relay.revised.summarize', return_value={}), patch('relay.revised.markdown', return_value='fixture'), \
                patch('relay.v3report.v3report') as report:
            summary = C._run(folder, plan, jobs, self.cfg)
        self.assertEqual(failed, original)
        self.assertEqual(summary['execution']['failed_runs'], 1)
        self.assertTrue(summary['execution']['complete'])
        self.assertFalse(C.passed(summary))
        self.assertEqual(read(folder/'summary.json')['execution']['failed_runs'], 1)
        report.assert_called_once_with(folder)

    def test_bundle_failure_does_not_hide_original_evaluation_error(self):
        with patch.object(C, 'require_current_checks'), patch('relay.runtime.start'), \
                patch('relay.revised.revalidate', side_effect=RuntimeError('original model failure')), \
                patch('relay.materials.collect', side_effect=OSError('archive locked')):
            with self.assertRaisesRegex(RuntimeError, 'original model failure'): C.complete()
        receipt = read(self.root/'reports/v3_4_local_checks/completion.json')
        self.assertFalse(receipt['success'])
        self.assertIn('original model failure', receipt['error'])
        self.assertIn('archive locked', receipt['bundle_error'])

    def test_bundle_only_failure_requests_only_collection_again(self):
        good = {'complete': True, 'scheduled_runs': 10, 'completed_runs': 10, 'failed_runs': {}}
        with patch.object(C, 'require_current_checks'), patch('relay.runtime.start'), \
                patch('relay.revised.revalidate', return_value=good), patch('relay.v3report.v3report'), \
                patch.object(C, 'assessment', return_value=good), patch('relay.materials.materials'), \
                patch('relay.materials.collect', side_effect=OSError('archive locked')):
            with self.assertRaisesRegex(RuntimeError, 'Run only 07_COLLECT_RESULTS'): C.complete()
        receipt = read(self.root/'reports/v3_4_local_checks/completion.json')
        self.assertTrue(receipt['evaluation_and_materials_completed'])
        self.assertTrue(receipt['steps']['assessment']['passed'])
        self.assertIn('archive locked', receipt['bundle_error'])

    def test_validation_job_identity_and_plan_context_are_checked(self):
        _, _, traces = self.stage(validation=True)
        for field, value in [('context', 'different'), ('system', 'telemetry'), ('backend', 'adapted')]:
            altered = copy.deepcopy(traces); altered[0][field] = value
            with patch('relay.v3report.load', return_value=altered):
                with self.assertRaises(ValueError): C.require_current_validation(self.cfg, 'telemetry', self.runtime)

    def test_source_snapshot_is_immutable_and_validates_config_and_contents(self):
        folder = self.root/'runs/stage'; plan = {'code': code_hash(), 'config': self.cfg}
        C.freeze_source(folder, plan); path = folder/'source_snapshot.zip'; original = path.read_bytes()
        C.freeze_source(folder, plan); self.assertEqual(path.read_bytes(), original)
        with zipfile.ZipFile(path) as z: members = {n: z.read(n) for n in z.namelist()}
        for name, replacement in [('relay/a.py', b'changed'), ('config.json', b'{"seeds":[]}'),
                                  ('requirements.txt', b'changed')]:
            with zipfile.ZipFile(path, 'w') as z:
                for n, v in members.items(): z.writestr(n, replacement if n == name else v)
            with self.assertRaisesRegex(ValueError, 'snapshot'): C.freeze_source(folder, plan)
        path.write_bytes(original)
        with zipfile.ZipFile(path, 'a') as z: z.writestr('unexpected.txt', 'unexpected')
        with self.assertRaisesRegex(ValueError, 'unexpected entries'): C.freeze_source(folder, plan)

    def test_snapshot_write_failure_leaves_no_published_or_reusable_partial_archive(self):
        folder = self.root/'runs/stage'; plan = {'code': code_hash(), 'config': self.cfg}
        with patch.object(zipfile.ZipFile, 'writestr', side_effect=OSError('interrupted write')):
            with self.assertRaisesRegex(OSError, 'interrupted'): C.freeze_source(folder, plan)
        self.assertFalse((folder/'source_snapshot.zip').exists())
        self.assertFalse(list(folder.glob('*.incomplete')))
        C.freeze_source(folder, plan)
        self.assertTrue((folder/'source_snapshot.zip').exists())

    def test_snapshot_refuses_concurrent_writer_and_changed_source(self):
        from iov.locking import exclusive
        folder = self.root/'runs/stage'; plan = {'code': code_hash(), 'config': self.cfg}
        with exclusive(folder/'source_snapshot.zip.lock'):
            with self.assertRaisesRegex(ValueError, 'already running'): C.freeze_source(folder, plan)
        (self.root/'relay/a.py').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'Source changed'): C.freeze_source(folder, plan)
        self.assertFalse((folder/'source_snapshot.zip').exists())


class RecordedDevelopmentIdentityTests(unittest.TestCase):
    def test_regression_indices_match_supplied_development_cases(self):
        from iov.data import load_dataset
        cases, _ = load_dataset(ROOT/'monitoring-dataset/medium_validation_sft.jsonl')
        for index, identity in C.PREFLIGHT_CASES.items():
            self.assertEqual(cases[index].case_id, identity)


if __name__ == '__main__': unittest.main()

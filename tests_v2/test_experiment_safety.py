"""Regression tests for costly duplicate work and experiment provenance corruption."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
from unittest.mock import patch
import unittest

from iov.data import Case, Target
from iov.schemas import LABELS
from relay import experiments as ex
from relay.common import read


class ExperimentSafetyTests(unittest.TestCase):
    def setUp(self):
        self.cfg = {'seeds': [17, 42, 73], 'model': 'base', 'ft_model': 'adapted'}
        self.case = Case('unit-case', {'start_s': 0, 'end_s': 1, 'duration_s': 1}, {}, ())
        self.target = Target('unit', LABELS[0], 'unit', 'session-unit', 'node-unit')
        self.job = (self.case, self.target, 'validation', 0, 'single', 17, 'full')

    def test_invalid_seed_counts_and_path_tags_stop_before_a_run(self):
        for count in [0, -1, 4, True, 1.5]:
            with self.subTest(seeds=count), self.assertRaises(ValueError):
                ex.validate_run_options(self.cfg, seeds=count)
        for tag in ['../outside', 'a/b', 'a\\b', '', '.hidden', 'x' * 81]:
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                ex.validate_run_options(self.cfg, tag=tag)
        with self.assertRaises(ValueError): ex.validate_run_options({'seeds': [17, 17]})
        with self.assertRaises(ValueError): ex.validate_run_options(self.cfg, workers=0)
        self.assertEqual(ex.validate_run_options(self.cfg, seeds=2, tag='v3_3.dev-1'), [17, 42])

    def test_duplicate_scheduled_jobs_fail_before_inference_or_trace_creation(self):
        with TemporaryDirectory() as directory, patch.object(ex, 'DiagnosticTool') as tool:
            folder = Path(directory) / 'traces'
            with self.assertRaisesRegex(ValueError, 'Duplicate scheduled job'):
                ex.execute_jobs([self.job, self.job], folder, self.cfg, context='unit')
            tool.assert_not_called()
            self.assertFalse(folder.exists())

    @staticmethod
    def runner_class(started=None, release=None):
        class StubRunner:
            calls = 0
            def __init__(self, *args): pass
            def run(self, case, system, seed):
                StubRunner.calls += 1
                if started is not None:
                    started.set()
                    if not release.wait(5): raise TimeoutError('Concurrent test did not release inference')
                return {'case_id': case.case_id, 'system': system, 'seed': seed,
                        'condition': case.condition, 'execution_status': 'failed',
                        'diagnosis': None, 'events': []}
        return StubRunner

    def test_resume_retains_failures_but_rejects_changed_inputs_or_labels(self):
        runner = self.runner_class()
        with TemporaryDirectory() as directory, patch.object(ex, 'Runner', runner), \
             patch.object(ex, 'DiagnosticTool', return_value=object()), patch.object(ex, 'Client', return_value=object()):
            folder = Path(directory) / 'traces'
            first = ex.execute_jobs([self.job], folder, self.cfg, context='unit')
            second = ex.execute_jobs([self.job], folder, self.cfg, context='unit')
            self.assertEqual(runner.calls, 1)
            self.assertEqual(first, second)
            self.assertEqual(second[0]['execution_status'], 'failed')
            changed = (replace(self.case, sources={'different': 1}),) + self.job[1:]
            with self.assertRaisesRegex(ValueError, 'input changed'):
                ex.execute_jobs([changed], folder, self.cfg, context='unit')
            changed = (self.case, replace(self.target, label=LABELS[3])) + self.job[2:]
            with self.assertRaisesRegex(ValueError, 'reference changed'):
                ex.execute_jobs([changed], folder, self.cfg, context='unit')
            self.assertEqual(runner.calls, 1)

    def test_real_threshold_runner_preserves_scheduled_seed_and_resumes(self):
        # The legacy threshold helper uses seed=0 internally; the workflow must
        # preserve the scheduled identity even though this rule is deterministic.
        case = replace(self.case, sources={'watchdog_direct_observation': {
            'packets_overheard_received': 100, 'packets_overheard_forwarded': 95}})
        job = (case, self.target, 'validation', 0, 'threshold', 2026, 'full')
        with TemporaryDirectory() as directory, patch.object(ex, 'DiagnosticTool', return_value=object()), \
             patch.object(ex, 'Client', return_value=object()):
            folder = Path(directory) / 'traces'
            first = ex.execute_jobs([job], folder, self.cfg, context='threshold-unit')
            self.assertEqual(first[0]['system'], 'threshold')
            self.assertEqual(first[0]['seed'], 2026)
            self.assertEqual(first[0]['execution_status'], 'ok')
            self.assertEqual(first[0]['model_calls'], 0)
            self.assertEqual(ex.execute_jobs([job], folder, self.cfg, context='threshold-unit'), first)

    def test_concurrent_resume_cannot_reexecute_the_same_job(self):
        started, release = Event(), Event()
        runner = self.runner_class(started, release); errors = []
        with TemporaryDirectory() as directory, patch.object(ex, 'Runner', runner), \
             patch.object(ex, 'DiagnosticTool', return_value=object()), patch.object(ex, 'Client', return_value=object()):
            folder = Path(directory) / 'traces'
            def first_run():
                try: ex.execute_jobs([self.job], folder, self.cfg, context='unit')
                except BaseException as exc: errors.append(exc)
            thread = Thread(target=first_run); thread.start()
            try:
                self.assertTrue(started.wait(5), 'First inference did not start')
                with self.assertRaisesRegex(ValueError, 'already running'):
                    ex.execute_jobs([self.job], folder, self.cfg, context='unit')
            finally:
                release.set(); thread.join(5)
            self.assertFalse(thread.is_alive())
            self.assertEqual(errors, [])
            self.assertEqual(runner.calls, 1)
            ex.execute_jobs([self.job], folder, self.cfg, context='unit')
            self.assertEqual(runner.calls, 1)

    def test_changed_run_plan_never_overwrites_saved_protocol(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            first = {'model_digest': 'first', 'workers': 1}
            ex.guarded_plan(root, first)
            ex.guarded_plan(root, first)
            with self.assertRaises(ValueError): ex.guarded_plan(root, {**first, 'model_digest': 'changed'})
            self.assertEqual(read(root / 'plan.json'), first)
            with self.assertRaises(ValueError): ex.guarded_plan(root, {}, '../outside.json')

    def test_identity_uses_only_required_model_and_checks_learned_artifact(self):
        calls = []
        class Client:
            def __init__(self, config): pass
            def identity(self, model=None):
                calls.append(model or 'base')
                return {'model': model or 'base', 'digest': 'digest-' + (model or 'base')}
        with patch('relay.common.verify_artifact') as verify, patch.object(ex, 'file_hash', return_value='learned-digest'), \
             patch.object(ex, 'environment', return_value={'python': 'unit'}), patch.object(ex, 'Client', Client):
            identity = ex.evaluation_identity(self.cfg, 'telemetry', use_llm=True)
            self.assertEqual(calls, ['base'])
            self.assertEqual(identity['base_model']['digest'], 'digest-base')
            self.assertEqual(identity['learned_artifact'], 'learned-digest')
            verify.assert_called_once()
            calls.clear()
            offline = ex.evaluation_identity(self.cfg, 'telemetry', use_llm=False)
            self.assertEqual(calls, [])
            self.assertNotIn('base_model', offline)
            with self.assertRaises(ValueError): ex.evaluation_identity(self.cfg, 'adapted', use_llm=False)


if __name__ == '__main__':
    unittest.main()

"""Fresh untouched-test plan and report plumbing (no model, no GPU). Writes nothing into artifacts/."""
import shutil
import unittest
import tempfile
from pathlib import Path
from contextlib import contextmanager
from unittest.mock import patch
from collections import Counter
from iov.data import load_dataset
from iov.schemas import LABELS
from relay import fresh
from relay.common import ROOT, read, write, digest
from relay.workflow import Runner
from tests_v2.test_arbitration import CsvTool, Scripted


@contextmanager
def isolated_project():
    """A real disposable plan/output area; tests never patch away integrity checks."""
    import relay.experiments as experiments
    with tempfile.TemporaryDirectory(prefix='relay-fresh-test-') as directory:
        root = Path(directory)
        for relative in ['artifacts/data_plan.json', 'artifacts/policy.json',
                         'provenance/retired_test_indices.json', 'config.json']:
            destination = root / relative; destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, destination)
        shutil.copytree(ROOT / 'monitoring-dataset', root / 'monitoring-dataset')
        with patch.object(fresh, 'ROOT', root), patch.object(experiments, 'ROOT', root):
            yield root


class FreshPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.production_path = ROOT / 'artifacts/data_plan_fresh.json'
        cls.production_bytes = cls.production_path.read_bytes() if cls.production_path.exists() else None
        cls.fixture = isolated_project(); cls.root = cls.fixture.__enter__()
        cls.addClassCleanup(cls.fixture.__exit__, None, None, None)
        cls.plan = fresh.prepare_fresh(10, 20)

    def test_production_plan_is_untouched_even_when_one_already_exists(self):
        current = self.production_path.read_bytes() if self.production_path.exists() else None
        self.assertEqual(current, self.production_bytes)
        self.assertTrue((self.root / 'artifacts/data_plan_fresh.json').exists())
        # Same geometry resumes; a different one fails rather than overwriting.
        self.assertEqual(fresh.prepare_fresh(10, 20), self.plan)
        with self.assertRaisesRegex(ValueError, 'different fresh-test plan'):
            fresh.prepare_fresh(11, 20)
        self.assertEqual(read(self.root / 'artifacts/data_plan_fresh.json'), self.plan)

    def test_selection_is_disjoint_from_retired_and_first_plan_and_one_case_per_session(self):
        first, retired = read(self.root / 'artifacts/data_plan.json'), read(self.root / 'provenance/retired_test_indices.json'); sessions = Counter()
        for name, s in self.plan['splits'].items():
            chosen = set(s['llm_indices']) | set(s['extra_indices'])
            self.assertEqual((len(s['llm_indices']), len(s['extra_indices'])), (10, 20)); self.assertFalse(set(s['llm_indices']) & set(s['extra_indices']))
            self.assertFalse(chosen & set(first['splits'][name]['indices'])); self.assertFalse(chosen & set(retired[name]))
            _, targets = load_dataset(self.root / 'monitoring-dataset' / name); sessions.update(targets[i].session for i in chosen)
        self.assertEqual(max(sessions.values()), 1)

    def test_selection_is_deterministic_and_preregistered(self):
        again = fresh.prepare_fresh(10, 20)
        self.assertEqual(again, self.plan)
        self.assertIn('H1', self.plan['preregistered']); self.assertIn('rule', self.plan['preregistered'])

    def test_invalid_sample_sizes_are_rejected_without_writing(self):
        for per_split, extra in [(0, 20), (-1, 20), (10, -1), (True, 20), (10, False)]:
            with self.subTest(per_split=per_split, extra=extra), self.assertRaises(ValueError):
                fresh.prepare_fresh(per_split, extra)
        self.assertEqual(read(self.root / 'artifacts/data_plan_fresh.json'), self.plan)

    def test_modified_selection_checksum_is_rejected(self):
        path = self.root / 'artifacts/data_plan_fresh.json'
        corrupted = {**self.plan, 'plan_id': '0' * 16}
        try:
            write(path, corrupted)
            with self.assertRaisesRegex(ValueError, 'checksum'):
                fresh.prepare_fresh(10, 20)
        finally:
            write(path, self.plan)

    def test_missing_selection_with_prior_results_is_not_recreated(self):
        path = self.root / 'artifacts/data_plan_fresh.json'
        historical = self.root / 'runs/fresh_test_history/plan.json'
        try:
            path.unlink()
            write(historical, {'stage': 'fresh_test', 'fresh_plan': self.plan['plan_id']})
            with self.assertRaisesRegex(ValueError, 'Historical fresh-test runs'):
                fresh.prepare_fresh(10, 20)
            self.assertFalse(path.exists())
        finally:
            write(path, self.plan)
            historical.unlink(missing_ok=True)


class FreshSummaryTests(unittest.TestCase):
    def test_summary_and_markdown_on_replayed_validation_cases(self):
        """Replay validation outputs under a fake plan: exercises matched sample, expansion, per-split and robustness sections."""
        cases, targets = load_dataset(ROOT / 'monitoring-dataset/medium_validation_sft.jsonl'); tool = CsvTool(cases); cfg = read(ROOT / 'config.json')
        idx = list(range(0, 400, 4)); llm, extra = idx[:40], idx[40:90]
        plan = {'plan_id': 'unit', 'preregistered': fresh.PREREGISTERED, 'splits': {'v.jsonl': {'llm_indices': llm, 'extra_indices': extra}}}
        traces = []
        def add(i, system, cond='full', seed=2026):
            from iov.data import masked
            t = Runner(cfg, tool, Scripted('oracle') if system in {'arbitrated', 'arb_single'} else None, 'telemetry', threshold=.8).run(masked(cases[i], cond) if cond != 'full' else cases[i], system, seed)
            t['reference'] = {'label': targets[i].label, 'split': 'v.jsonl', 'index': i, 'sample_id': str(i), 'session': str(i)}; traces.append(t)
        for i in llm + extra:
            for s in fresh.DETERMINISTIC: add(i, s)
        for i in llm:
            for s in ['arbitrated', 'arb_single']: add(i, s, seed=17)
        for i in llm[:6]:
            for cond in fresh.ROBUSTNESS:
                for s in ['telemetry', 'arb_no_agents', 'arbitrated']: add(i, s, cond, 17 if s == 'arbitrated' else 2026)
        S = fresh.summarize_fresh(traces, plan); text = fresh.markdown_fresh(S)
        self.assertEqual(S['deterministic_expansion']['cases_per_system'], 90)
        self.assertEqual(S['matched_sample']['summary']['systems']['arbitrated']['distinct_cases'], 40)
        self.assertEqual(set(S['robustness']), set(fresh.ROBUSTNESS))
        for cond in fresh.ROBUSTNESS:
            for system, v in S['robustness'][cond].items(): self.assertEqual((v['failed'], v['uncertain_fraction']), (0, 1.0), (cond, system))
        for needle in ['A. Matched sample', 'B. Deterministic expansion', 'C. Evidence availability', 'Per test split', 'Pre-registered']: self.assertIn(needle.lower().split()[0], text.lower())

    def test_freshtest_builds_the_expected_jobs(self):
        import relay.experiments as ex, relay.client as cl
        captured = {}
        def capture(jobs, folder, *args, **kwargs):
            captured.update(jobs=jobs, folder=folder)
            return []
        class FakeClient:
            def __init__(self, config): pass
            def probe(self): return {}
        empty = {'plan_id': 'unit', 'preregistered': {}, 'matched_sample': {}, 'by_split': {}, 'deterministic_expansion': {}, 'robustness': {}}
        with isolated_project() as root, patch.object(ex, 'execute_jobs', capture), patch.object(cl, 'Client', FakeClient), \
             patch.object(ex, 'evaluation_identity', return_value={'unit_test': True}), \
             patch.object(fresh, 'summarize_fresh', return_value=empty):
            fresh.freshtest(per_split=10, extra=20, tag='unittest', seeds=1, systems=['arbitrated', 'arbitrated'], robustness=True)
            jobs = captured['jobs']; c = Counter((j[4], j[6]) for j in jobs)
            self.assertEqual(c[('arbitrated', 'full')], 40); self.assertEqual(c[('telemetry', 'full')], 120); self.assertEqual(c[('arb_no_agents', 'full')], 120)
            self.assertEqual(c[('arbitrated', 'no_external')], 40); self.assertEqual(c[('telemetry', 'no_conditions')], 40)
            self.assertNotIn(('arb_single', 'full'), c)
            self.assertEqual(len(jobs), len({tuple(j[2:]) for j in jobs}))
            self.assertTrue(captured['folder'].is_relative_to(root))
            plan = read(root / 'runs/fresh_test_unittest/plan.json')
            self.assertIn('fresh_selection', plan)
            self.assertIn('runtime_identity', plan)
            with self.assertRaises(SystemExit): fresh.freshtest(per_split=10, extra=20, tag='unittest', systems=['nonsense'])


if __name__ == '__main__':
    unittest.main()

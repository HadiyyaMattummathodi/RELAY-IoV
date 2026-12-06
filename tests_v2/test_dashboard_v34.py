"""Current dashboard contract: neutral cases, coherent replays and safe downloads."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from relay import dashboard
from relay.common import ROOT, write, digest


class DashboardCurrentTests(unittest.TestCase):
    def trace(self, index=2, system='reviewed', seed=42):
        return {'condition': 'full', 'system': system, 'seed': seed,
                'execution_status': 'ok', 'diagnosis': 'honest_normal',
                'reference': {'sample_id': 'MEDIUM_00003', 'index': index,
                              'split': 'medium_validation_sft.jsonl', 'label': 'honest_normal'},
                'events': [], 'recheck_used': False}

    def test_current_replay_selection_excludes_historical_and_preflight(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(dashboard, 'ROOT', Path(directory)):
            root = Path(directory)
            for folder, trace, stage in [('revised_validation_old', self.trace(system='arbitrated'), 'validation'),
                                         ('revised_validation_current', self.trace(), 'revised_validation'),
                                         ('revised_validation_new_smoke', self.trace(index=7), 'preflight_v3_4')]:
                write(root/'runs'/folder/'traces'/('a'*24+'.json'), trace)
                write(root/'runs'/folder/'plan.json', {'stage': stage})
            rows = dashboard.list_replays(current_only=True)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['source_folder'], 'revised_validation_current')
            self.assertEqual(rows[0]['name'], 'Monitoring case 0003')
            self.assertNotIn('honest_normal', rows[0]['name'])
            self.assertNotIn('seed', rows[0]['name'])
            self.assertNotIn('label', rows[0])

    def test_recorded_selection_keeps_one_seed_per_case(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(dashboard, 'ROOT', Path(directory)):
            root = Path(directory)
            for index in range(2):
                for seed in [17, 42, 73]:
                    row = self.trace(index=index, seed=seed)
                    leaf = digest([index, seed])[:24] + '.json'
                    write(root/'runs/revised_validation_current/traces'/leaf, row)
            rows = dashboard.list_replays(current_only=True)
            self.assertEqual(len(rows), 2)
            self.assertEqual({r['seed'] for r in rows}, {17})

    def test_new_final_assessment_replays_and_report_figures_allowed(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(dashboard, 'ROOT', Path(directory)):
            root = Path(directory)
            self.assertEqual(dashboard.replay_dir('v3_4_assessment'), root/'runs/v3_4_assessment/traces')
            path = dashboard.result_file('reports/v3_4_audit/v3_4_assessment/figures/classification_scores.svg')
            self.assertEqual(path, root/'reports/v3_4_audit/v3_4_assessment/figures/classification_scores.svg')
            for bad in ['reports/v3_4_audit/%2e%2e/%2e%2e/config.json', 'reports/v3_4_audit/a/private.py',
                        'reports/v3_4_submission/anything.json', 'runs/v3_4_assessment/config.json']:
                with self.assertRaises(ValueError, msg=bad):
                    dashboard.result_file(bad)

    def test_ui_source_has_no_external_scripts_or_truth_labels_in_selector(self):
        page=(ROOT/'relay/web/index.html').read_text()
        app=(ROOT/'relay/web/app.js').read_text()
        self.assertNotIn('<script src="http', page)
        self.assertNotIn('innerHTML', app)
        self.assertIn('seed:42', app)
        self.assertIn("source_matches_current", app)
        self.assertIn("current?.reference", app)
        for old in ['Ready when you are', 'Follow the evidence.', 'EVIDENCE LAB', 'id="seed"']:
            self.assertNotIn(old, page)

if __name__=='__main__':
    unittest.main()

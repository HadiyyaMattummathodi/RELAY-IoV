"""Report/slide attribution and review-bundle regressions."""
from html.parser import HTMLParser
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from iov.schemas import LABELS, group
from relay.common import digest, file_hash
from relay.materials import _comparison, _slides, collect, findings, materials, report_text
from relay.v3report import analysis
from tests_v2.test_reporting_integrity import row


def example_data():
    rows = [row(i, 'telemetry', 2026) for i in range(6)]
    for i in range(6):
        prediction = LABELS[3] if i == 0 else LABELS[5] if i == 3 else LABELS[i]
        for seed in [17, 42, 73]: rows.append(row(i, 'reviewed', seed, diagnosis=prediction))
    for t in rows: t['reference']['split'] = 'medium_validation_sft.jsonl'
    result = analysis(rows)
    result['source'] = {'folder': 'runs/example', 'source_plan': {'code': 'saved-source'},
                        'trace_set_sha256': 'test-trace-digest'}
    return result


class SlideParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.slides = []; self.external = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'section' and a.get('class') == 'slide': self.slides.append(a['id'])
        for field in ['src', 'href']:
            if a.get(field, '').startswith(('http:', 'https:')): self.external.append(a[field])


class MaterialsV34Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.data = example_data()

    def test_rates_use_their_correct_denominators_and_repeated_seeds_are_explicit(self):
        text = _comparison(self.data)
        self.assertIn('3/9 (33.3%)', text)
        self.assertIn('3/6 (50.0%)', text)
        statements = '\n'.join(findings(self.data))
        self.assertIn('3/9 benign executions', statements)
        self.assertIn('3/6 malicious executions', statements)
        self.assertIn('repeated seeds do not add independent monitoring cases', statements)
        self.assertIn('macro-F1 0.6111; telemetry achieved 1.0000', statements)
        self.assertIn('does not establish a macro-F1 improvement', statements)

    def test_earlier_source_notice_precedes_the_abstract(self):
        text = report_text(self.data, False)
        self.assertLess(text.index('These measurements belong to an earlier source snapshot'), text.index('## Abstract'))
        self.assertIn('source hash `saved-source`', text)
        self.assertNotIn('The measured source matches the installed release.', text)

    def test_deck_is_offline_has_twelve_slides_and_prior_source_notice_on_every_slide(self):
        html, outline, notes = _slides(self.data, False)
        parser = SlideParser(); parser.feed(html)
        self.assertEqual(parser.slides, [f'slide-{i}' for i in range(1, 13)])
        self.assertFalse(parser.external)
        self.assertEqual(html.count('Recorded earlier-source results'), 12)
        self.assertIn('33.3%', html); self.assertIn('50.0%', html)
        self.assertEqual(notes.count('## Slide '), 12)

    def test_stale_assessment_generates_preview_without_overwriting_final_materials(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); source = root / 'runs/v3_4_assessment'; (source / 'traces').mkdir(parents=True)
            plan = {'stage': 'assessment_v3_4', 'code': 'earlier-source',
                    'scheduled_jobs': [['test', 0, 'reviewed', 17, 'full'], ['test', 0, 'telemetry', 2026, 'full']]}
            (source / 'plan.json').write_text(json.dumps(plan))
            for system, seed in [('reviewed', 17), ('telemetry', 2026)]:
                t = row(0, system, seed); t['context'] = digest(plan); t['trace_sha256'] = digest(t)
                (source / 'traces' / (system + '.json')).write_text(json.dumps(t))
            final = root / 'reports/v3_4_submission'; final.mkdir(parents=True)
            (final / 'report_draft.md').write_text('Existing final document')
            original = {str(p.relative_to(source)): p.read_bytes() for p in source.rglob('*') if p.is_file()}
            with patch('relay.materials.ROOT', root), patch('relay.v3report.ROOT', root), \
                 patch('relay.materials.code_hash', return_value='installed-source'), \
                 patch('relay.v3report.export_figures', return_value=[]):
                destination = materials(source)
            self.assertEqual(destination.name, 'v3_4_submission_preview')
            self.assertEqual((final / 'report_draft.md').read_text(), 'Existing final document')
            manifest = json.loads((destination / 'materials_manifest.json').read_text())
            self.assertFalse(manifest['source_matches_installed'])
            for name, sha in manifest['files'].items(): self.assertEqual(file_hash(destination / name), sha)
            self.assertEqual(original, {str(p.relative_to(source)): p.read_bytes() for p in source.rglob('*') if p.is_file()})

    def test_collection_handles_no_run_directory_and_excludes_weights_environments_and_itself(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            content = {'relay/example.py': b'print(1)', 'config.json': b'{"model":"test"}',
                       '04_FINAL_CHECKS.cmd': b'echo checks', 'reports/v3_4_local_checks/check.log': b'checks',
                       'reports/v3_4_submission/presentation.html': b'<html></html>',
                       'reports/v3_4_submission/copied.gguf': b'weights',
                       'relay/.venv/hidden.py': b'venv', 'relay/__pycache__/example.pyc': b'cache'}
            for name, value in content.items():
                p = root / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(value)
            (root / 'RELAY_REVIEW_BUNDLE.zip').write_bytes(b'old bundle')
            with patch('relay.materials.ROOT', root), patch('relay.materials.code_hash', return_value='frozen-source'):
                result = collect()
            with zipfile.ZipFile(result) as z:
                self.assertIsNone(z.testzip()); names = set(z.namelist())
                self.assertIn('relay/example.py', names); self.assertIn('config.json', names)
                self.assertIn('04_FINAL_CHECKS.cmd', names); self.assertIn('reports/v3_4_local_checks/check.log', names)
                self.assertNotIn('RELAY_REVIEW_BUNDLE.zip', names)
                self.assertFalse(any('.venv/' in x or '__pycache__/' in x or x.endswith('.gguf') for x in names))
                inventory = json.loads(z.read('BUNDLE_MANIFEST.json'))
                self.assertEqual(inventory['source_code_hash'], digest({'relay/example.py': file_hash(root / 'relay/example.py')}))
                for name, metadata in inventory['files'].items():
                    self.assertEqual(metadata['sha256'], file_hash(root / name))
            self.assertEqual((root / 'relay/example.py').read_bytes(), content['relay/example.py'])

    def test_collection_preserves_historical_results_and_includes_current_failures(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            old = root / 'runs/final/traces/old.json'; old.parent.mkdir(parents=True); old.write_text('old result')
            new = root / 'runs/v3_4_assessment/traces/failure.json'; new.parent.mkdir(parents=True); new.write_text('{"execution_status":"failed"}')
            with patch('relay.materials.ROOT', root), patch('relay.materials.code_hash', return_value='frozen-source'):
                result = collect()
            with zipfile.ZipFile(result) as z:
                self.assertIn('runs/v3_4_assessment/traces/failure.json', z.namelist())
                self.assertNotIn('runs/final/traces/old.json', z.namelist())
            self.assertEqual(old.read_text(), 'old result')
            self.assertEqual(new.read_text(), '{"execution_status":"failed"}')

    def test_collection_does_not_replace_a_good_bundle_with_a_changing_source(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); source = root / 'relay/example.py'; source.parent.mkdir(); source.write_text('original source')
            existing = root / 'RELAY_REVIEW_BUNDLE.zip'
            with zipfile.ZipFile(existing, 'w') as z: z.writestr('saved.txt', 'previous bundle')
            original_bundle = existing.read_bytes()
            original_write = zipfile.ZipFile.write
            def changing_write(archive, filename, *args, **kwargs):
                if Path(filename) == source: source.write_text('source changed by another process')
                return original_write(archive, filename, *args, **kwargs)
            with patch('relay.materials.ROOT', root), patch('relay.materials.zipfile.ZipFile.write', new=changing_write):
                with self.assertRaisesRegex(ValueError, 'changed during collection'): collect()
            self.assertEqual(existing.read_bytes(), original_bundle)


if __name__ == '__main__': unittest.main()

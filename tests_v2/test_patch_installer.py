"""Install the real patch transaction into disposable projects, never this project."""
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'scripts/install_v3_3.py'
spec = importlib.util.spec_from_file_location('relay_patch_installer', SOURCE)
installer = importlib.util.module_from_spec(spec); spec.loader.exec_module(installer)


class PatchInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); self.project = self.root / 'project'; self.payload = self.root / 'patch'
        self.project.mkdir(); self.payload.mkdir()
        self.saved = {
            'config.json': b'{"base_url":"http://127.0.0.1:11434"}',
            'artifacts/data_plan_fresh.json': b'original selection',
            'runs/final/trace.json': b'original result',
            'provenance/original.json': b'original provenance',
            '.venv/placeholder': b'original environment',
            'FINISHED_MANIFEST.json': b'original manifest',
        }
        for name, data in {**self.saved, 'relay/__main__.py': b'old source'}.items():
            path = self.project / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(data)
        self.files = {
            'relay/__main__.py': b'new source',
            'new_directory/new_module.py': b'new module',
            installer.RELEASE_FILE: b'{"release":"3.3"}',
        }
        self.manifest = {'schema_version': 1, 'release': '3.3', 'files': {}}
        for name, data in self.files.items():
            source = self.payload / name; source.parent.mkdir(parents=True, exist_ok=True); source.write_bytes(data)
            previous = [installer.sha256(b'old source')] if name == 'relay/__main__.py' else []
            self.manifest['files'][name] = {'sha256': installer.sha256(data), 'accepted_previous_sha256': previous}
        self.save_manifest()

    def save_manifest(self):
        (self.payload / 'PATCH_MANIFEST.json').write_text(json.dumps(self.manifest), encoding='utf-8')

    def snapshot(self):
        return {p.relative_to(self.project).as_posix(): p.read_bytes() for p in self.project.rglob('*') if p.is_file()}

    def assert_original_preserved(self):
        for name, content in self.saved.items(): self.assertEqual((self.project / name).read_bytes(), content, name)

    def test_success_is_backed_up_protects_results_and_installs_manifest_last(self):
        calls = []; real = installer._atomic_write
        def observe(path, data):
            calls.append(path.relative_to(self.project).as_posix()); return real(path, data)
        with patch.object(installer, '_atomic_write', observe): result = installer.install(self.payload, self.project)
        self.assertEqual(calls[-1], installer.RELEASE_FILE)
        self.assert_original_preserved()
        for name, data in self.files.items(): self.assertEqual((self.project / name).read_bytes(), data)
        backup = Path(result['backup_dir'])
        self.assertEqual((backup / 'files/relay/__main__.py').read_bytes(), b'old source')
        self.assertEqual((backup / 'preserved_manifests/FINISHED_MANIFEST.json').read_bytes(), b'original manifest')
        self.assertEqual(json.loads((backup / 'result.json').read_text())['status'], 'installed')
        before = self.snapshot(); again = installer.install(self.payload, self.project)
        self.assertTrue(again['already_current']); self.assertEqual(self.snapshot(), before)

    def test_dry_run_has_no_filesystem_effect(self):
        before = self.snapshot(); result = installer.install(self.payload, self.project, dry_run=True)
        self.assertEqual(len(result['changes']), 3); self.assertTrue(result['dry_run'])
        self.assertEqual(before, self.snapshot()); self.assertFalse((self.project / '.relay_backups').exists())

    def test_unknown_local_change_aborts_before_any_install(self):
        (self.project / 'relay/__main__.py').write_bytes(b'my local improvements')
        before = self.snapshot()
        with self.assertRaisesRegex(installer.InstallError, 'Unrecognised local change'):
            installer.install(self.payload, self.project)
        self.assertEqual(self.snapshot(), before); self.assertFalse((self.project / '.relay_backups').exists())

    def test_new_file_conflict_also_preserves_the_local_file(self):
        path = self.project / 'new_directory/new_module.py'; path.parent.mkdir(); path.write_bytes(b'my existing module')
        before = self.snapshot()
        with self.assertRaisesRegex(installer.InstallError, 'Unrecognised local change'):
            installer.install(self.payload, self.project)
        self.assertEqual(self.snapshot(), before)

    def test_incomplete_or_modified_payload_aborts_before_any_install(self):
        (self.payload / 'relay/__main__.py').write_bytes(b'corrupted payload')
        before = self.snapshot()
        with self.assertRaisesRegex(installer.InstallError, 'checksum mismatch'):
            installer.install(self.payload, self.project)
        self.assertEqual(self.snapshot(), before)

    def test_path_escape_and_protected_data_entries_are_rejected(self):
        for name in ['../escape.py', '/absolute.py', 'relay\\..\\escape.py', 'config.json',
                     'runs/new_result.json', 'artifacts/new_model.joblib', 'provenance/replace.json',
                     '.venv/replace', 'relay/CON.py', 'relay/name.']:
            with self.subTest(path=name):
                self.manifest['files'][name] = {'sha256': installer.sha256(b'new'), 'accepted_previous_sha256': []}
                self.save_manifest(); before = self.snapshot()
                with self.assertRaises(installer.InstallError): installer.install(self.payload, self.project)
                self.assertEqual(self.snapshot(), before)
                del self.manifest['files'][name]

    def test_symlink_payload_and_destination_are_rejected(self):
        external = self.root / 'outside.py'; external.write_bytes(b'old source')
        target = self.project / 'relay/__main__.py'; target.unlink()
        try: target.symlink_to(external)
        except (OSError, NotImplementedError): self.skipTest('This operating system does not permit test symlinks')
        with self.assertRaisesRegex(installer.InstallError, 'Symlinks'):
            installer.install(self.payload, self.project)
        self.assertEqual(external.read_bytes(), b'old source')
        target.unlink(); target.write_bytes(b'old source')
        source = self.payload / 'relay/__main__.py'; source.unlink(); source.symlink_to(external)
        with self.assertRaisesRegex(installer.InstallError, 'Symlinks'):
            installer.install(self.payload, self.project)

    def test_mid_install_failure_rolls_back_and_keeps_backup(self):
        before = self.snapshot(); real = installer._atomic_write; counter = [0]
        def fail_once(path, data):
            counter[0] += 1
            if counter[0] == 2: raise OSError('simulated disk write failure')
            return real(path, data)
        with patch.object(installer, '_atomic_write', fail_once):
            with self.assertRaisesRegex(installer.InstallError, 'Original files were restored'):
                installer.install(self.payload, self.project)
        after = {k: v for k, v in self.snapshot().items() if not k.startswith('.relay_backups/')}
        self.assertEqual(after, before)
        backups = list((self.project / '.relay_backups').glob('v3_3_*'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(json.loads((backups[0] / 'result.json').read_text())['status'], 'rolled_back')
        self.assertEqual((backups[0] / 'files/relay/__main__.py').read_bytes(), b'old source')
        self.assertFalse((self.project / installer.RELEASE_FILE).exists())

    def test_case_collisions_are_rejected_for_windows_consistency(self):
        self.manifest['files']['RELAY/__main__.py'] = self.manifest['files']['relay/__main__.py']
        source = self.payload / 'RELAY/__main__.py'; source.parent.mkdir(exist_ok=True); source.write_bytes(b'new source')
        self.save_manifest()
        with self.assertRaisesRegex(installer.InstallError, 'duplicate payload path'):
            installer.install(self.payload, self.project)


if __name__ == '__main__': unittest.main()

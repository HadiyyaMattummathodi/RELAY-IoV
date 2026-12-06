"""Transactional V3.4 installation and portable-export regression checks."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from relay import package
from relay.common import file_hash, write

_SOURCE=Path(__file__).resolve().parents[1]/'scripts/install_v3_4.py'
_SPEC=importlib.util.spec_from_file_location('relay_installer_v34',_SOURCE)
installer=importlib.util.module_from_spec(_SPEC);_SPEC.loader.exec_module(installer)


class Release34Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.project=self.root/'project with spaces';self.payload=self.root/'patch'
        self.project.mkdir();self.payload.mkdir()
        self.saved={'config.json':b'{"base_url":"http://127.0.0.1:11434"}',
                    'artifacts/learned/model.bin':b'original fitted model',
                    'monitoring-dataset/cases.jsonl':b'original data',
                    'runs/revised_validation_v3_3_validation/traces/a.json':b'original results',
                    'reports/v3_3_audit/original.md':b'original report',
                    '.venv/keep.txt':b'local environment',
                    'RELEASE_MANIFEST_v3_3.json':b'{"release":"3.3"}'}
        for name,value in {**self.saved,'relay/__main__.py':b'old source'}.items():
            p=self.project/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(value)
        self.files={'relay/__main__.py':b'new source','relay/new.py':b'new module'}
        release={'schema_version':1,'release':'3.4','files':
                 {**{n:installer.sha256(v) for n,v in self.files.items()},
                  'artifacts/learned/model.bin':installer.sha256(self.saved['artifacts/learned/model.bin']),
                  'monitoring-dataset/cases.jsonl':installer.sha256(self.saved['monitoring-dataset/cases.jsonl'])}}
        self.files[installer.RELEASE_FILE]=json.dumps(release).encode()
        self.manifest={'schema_version':1,'release':'3.4','files':{}}
        for name,value in self.files.items():
            p=self.payload/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(value)
            previous=[installer.sha256(b'old source')] if name=='relay/__main__.py' else []
            self.manifest['files'][name]={'sha256':installer.sha256(value),'accepted_previous_sha256':previous}
        self.save_manifest()

    def save_manifest(self):
        (self.payload/'PATCH_MANIFEST.json').write_text(json.dumps(self.manifest))

    def snapshot(self):
        return {p.relative_to(self.project).as_posix():p.read_bytes() for p in self.project.rglob('*')
                if p.is_file() and '.relay_backups' not in p.parts}

    def test_upgrade_checks_protected_files_then_installs_release_last_and_is_idempotent(self):
        before={name:(self.project/name).read_bytes() for name in self.saved}
        observed=[];real=installer._atomic_write
        def capture(path,data):
            observed.append(path.relative_to(self.project).as_posix());return real(path,data)
        with patch.object(installer,'_atomic_write',capture):result=installer.install(self.payload,self.project)
        self.assertEqual(observed[-1],installer.RELEASE_FILE)
        self.assertEqual(before,{name:(self.project/name).read_bytes() for name in self.saved})
        self.assertTrue((Path(result['backup_dir'])/'files/relay/__main__.py').exists())
        with patch.object(package,'ROOT',self.project):
            self.assertEqual(package.verify()['release'],'3.4')
        again=installer.install(self.payload,self.project)
        self.assertTrue(again['already_current'])

    def test_unknown_source_change_stops_before_backup_or_mutation(self):
        (self.project/'relay/__main__.py').write_text('custom work')
        before=self.snapshot()
        with self.assertRaisesRegex(installer.InstallError,'Unrecognised local change'):
            installer.install(self.payload,self.project)
        self.assertEqual(before,self.snapshot());self.assertFalse((self.project/'.relay_backups').exists())

    def test_release_payload_internal_hash_disagreement_is_rejected_before_changes(self):
        release=json.loads(self.files[installer.RELEASE_FILE]);release['files']['relay/new.py']='0'*64
        value=json.dumps(release).encode();(self.payload/installer.RELEASE_FILE).write_bytes(value)
        self.manifest['files'][installer.RELEASE_FILE]['sha256']=installer.sha256(value);self.save_manifest()
        before=self.snapshot()
        with self.assertRaisesRegex(installer.InstallError,'does not match the proposed'):
            installer.install(self.payload,self.project)
        self.assertEqual(before,self.snapshot());self.assertFalse((self.project/'.relay_backups').exists())

    def test_missing_or_changed_protected_artifact_is_not_silently_replaced(self):
        model=self.project/'artifacts/learned/model.bin';model.write_bytes(b'modified model')
        before=self.snapshot()
        with self.assertRaisesRegex(installer.InstallError,'does not match the proposed'):
            installer.install(self.payload,self.project)
        self.assertEqual(before,self.snapshot());model.unlink();before=self.snapshot()
        with self.assertRaisesRegex(installer.InstallError,'Required release file is missing'):
            installer.install(self.payload,self.project)
        self.assertEqual(before,self.snapshot())

    def test_write_failure_rolls_back_new_source_and_keeps_old_manifest(self):
        before=self.snapshot();real=installer._atomic_write;count=[0]
        def fail_once(path,data):
            count[0]+=1
            if count[0]==2:raise OSError('simulated full disk')
            return real(path,data)
        with patch.object(installer,'_atomic_write',fail_once):
            with self.assertRaisesRegex(installer.InstallError,'Original files were restored'):
                installer.install(self.payload,self.project)
        self.assertEqual(before,self.snapshot());self.assertFalse((self.project/installer.RELEASE_FILE).exists())
        backup=next((self.project/'.relay_backups').glob('v3_4_*'))
        self.assertEqual(json.loads((backup/'result.json').read_text())['status'],'rolled_back')

    def test_new_release_never_falls_back_to_old_manifest_after_corruption(self):
        installer.install(self.payload,self.project)
        with patch.object(package,'ROOT',self.project):
            write(self.project/installer.RELEASE_FILE,{'schema_version':1,'release':'3.4','files':{'missing.py':'0'*64}})
            with self.assertRaisesRegex(ValueError,'missing: missing.py'):package.verify()
            (self.project/installer.RELEASE_FILE).write_text('{broken')
            with self.assertRaises(ValueError):package.verify()
            write(self.project/installer.RELEASE_FILE,{'schema_version':1,'release':'3.3','files':{'x':'0'*64}})
            with self.assertRaisesRegex(ValueError,'Unknown release manifest'):package.verify()

    def test_dangling_new_manifest_link_never_falls_back(self):
        path=self.project/installer.RELEASE_FILE
        try:path.symlink_to(self.root/'not-present.json')
        except (OSError,NotImplementedError):self.skipTest('Symlink creation unavailable')
        with patch.object(package,'ROOT',self.project),self.assertRaisesRegex(ValueError,'symlink'):
            package.verify()

    def test_export_preserves_source_and_omits_runtime_caches_optional_weights_and_itself(self):
        installer.install(self.payload,self.project)
        for name in ['artifacts/runtime/worker.txt','relay/__pycache__/old.pyc','reports/.cache/temp.json',
                     'artifacts/export/weights.gguf','runs/test/traces/temp.json.lock']:
            p=self.project/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'should not be exported')
        before=self.snapshot();output=self.project/'RELAY_SUBMISSION.zip'
        with patch.object(package,'ROOT',self.project):
            package.package_release(output)
            # A rerun must not embed its own previous checksum receipt.
            package.package_release(output)
        with zipfile.ZipFile(output) as archive:
            names=set(archive.namelist());self.assertIsNone(archive.testzip())
            self.assertIn('relay-iov/relay/__main__.py',names)
            self.assertIn('relay-iov/runs/revised_validation_v3_3_validation/traces/a.json',names)
            self.assertNotIn('relay-iov/RELAY_SUBMISSION.zip',names)
            self.assertNotIn('relay-iov/RELAY_SUBMISSION.sha256.json',names)
            self.assertFalse(any('runtime/' in n or '__pycache__/' in n or '.cache/' in n or n.endswith(('.lock','.gguf','.incomplete')) for n in names))
        for name,value in before.items():self.assertEqual((self.project/name).read_bytes(),value)

    def test_export_rejects_project_evidence_destinations_and_non_zip_outputs(self):
        installer.install(self.payload,self.project)
        with patch.object(package,'ROOT',self.project):
            for path in [self.project/'relay/source.py',self.project/'config.json',self.project/'runs/new.zip',
                         self.project/'artifacts/new.zip',self.project/'docs/new.zip']:
                with self.assertRaises(ValueError,msg=str(path)):package.package_release(path)
            bad=self.root/'not_an_archive.zip';bad.write_text('keep this text')
            with self.assertRaisesRegex(ValueError,'not a valid ZIP'):package.package_release(bad)
            self.assertEqual(bad.read_text(),'keep this text')

    def test_export_skips_linked_content(self):
        installer.install(self.payload,self.project)
        outside=self.root/'private.txt';outside.write_text('private fixture')
        try:(self.project/'reports/linked.txt').symlink_to(outside)
        except (OSError,NotImplementedError):self.skipTest('Symlink creation unavailable')
        output=self.root/'external output directory'/'export.zip'
        with patch.object(package,'ROOT',self.project):package.package_release(output)
        with zipfile.ZipFile(output) as archive:
            self.assertNotIn('relay-iov/reports/linked.txt',archive.namelist())

if __name__=='__main__':unittest.main()

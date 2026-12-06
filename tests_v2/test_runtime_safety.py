"""Runtime endpoint, optional fine-tune and manifest safety without a live model."""
from pathlib import Path
from types import SimpleNamespace
import importlib.util
import tempfile
import unittest
from unittest.mock import Mock, patch
from relay import runtime
from relay.client import Client
from relay.common import ROOT, read, write, file_hash
from iov.model_client import ModelError


class RuntimeSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cfg = {**read(ROOT / 'config.json'), 'base_url': 'http://127.0.0.1:11434'}
        write(self.root / 'config.json', self.cfg)
        write(self.root / 'artifacts/policy.json', {'backend': 'telemetry'})
        self.client = Mock()
        self.client.api.request.return_value = {'version': 'test'}
        self.client.identity.return_value = {'digest': 'base-digest'}
        self.client.probe.return_value = {'scope': 'test fixture, no live model'}
        self.patches = [patch.object(runtime, 'ROOT', self.root), patch.object(runtime, 'Client', return_value=self.client),
                        patch.object(runtime, 'environment', return_value={'test': True})]
        for item in self.patches:
            item.start(); self.addCleanup(item.stop)

    def test_existing_service_is_reused_without_cli_or_optional_gguf(self):
        write(self.root / 'artifacts/export/manifest.json', {'files': {'missing.gguf': 'not-present'}})
        with patch.object(runtime.shutil, 'which', return_value=None), patch.object(runtime.subprocess, 'run') as run, \
                patch.object(runtime.subprocess, 'Popen') as popen, patch.object(runtime, 'verify_artifact') as verify:
            runtime.start()
        run.assert_not_called(); popen.assert_not_called(); verify.assert_not_called()
        self.assertEqual(self.client.identity.call_count, 1)
        self.assertEqual(read(self.root / 'runs/runtime/health.json')['endpoint'], self.cfg['base_url'])
        self.assertFalse(any(c.args[0] == '/api/ps' for c in self.client.api.request.call_args_list))

    def test_new_service_uses_configured_endpoint(self):
        self.cfg['base_url'] = 'http://127.0.0.1:11555'; write(self.root / 'config.json', self.cfg)
        self.client.api.request.side_effect = [ModelError('connection refused'), {'version': 'test'}]
        process = Mock(pid=1234)
        with patch.object(runtime.shutil, 'which', return_value='ollama'), patch.object(runtime.subprocess, 'Popen', return_value=process) as popen:
            runtime.start()
        self.assertEqual(popen.call_args.kwargs['env']['OLLAMA_HOST'], '127.0.0.1:11555')
        self.assertEqual(read(self.root / 'runs/runtime/server.json')['endpoint'], self.cfg['base_url'])

    def test_transport_failure_is_not_treated_as_a_model_download(self):
        self.client.identity.side_effect = ModelError('Unsupported model capability')
        with patch.object(runtime.subprocess, 'run') as run:
            with self.assertRaisesRegex(ModelError, 'Unsupported'):
                runtime.start()
        run.assert_not_called()

    def test_adapted_backend_requires_real_weights_or_installed_model(self):
        write(self.root / 'artifacts/policy.json', {'backend': 'adapted'})
        self.client.identity.side_effect = [{'digest': 'base'}, ModelError('Model not downloaded. Run: ollama pull adapted')]
        with self.assertRaisesRegex(RuntimeError, 'fine-tuned model'):
            runtime.start()

    def test_adapted_installed_model_works_without_export(self):
        write(self.root / 'artifacts/policy.json', {'backend': 'adapted'})
        self.client.identity.side_effect = [{'digest': 'base'}, {'digest': 'adapted'}]
        with patch.object(runtime.subprocess, 'run') as run:
            runtime.start()
        run.assert_not_called()

    def test_missing_base_model_pull_uses_configured_port(self):
        self.client.identity.side_effect = [ModelError('Model not downloaded. Run: ollama pull base'), {'digest': 'base'}]
        with patch.object(runtime.shutil, 'which', return_value='ollama'), patch.object(runtime.subprocess, 'run') as run:
            runtime.start()
        self.assertEqual(run.call_args.args[0][:2], ['ollama', 'pull'])
        self.assertEqual(run.call_args.kwargs['env']['OLLAMA_HOST'], '127.0.0.1:11434')


class EndpointAndInventoryTests(unittest.TestCase):
    def test_loopback_url_rejects_routes_credentials_remote_and_bad_ports(self):
        cfg = read(ROOT / 'config.json')
        for endpoint in ['https://127.0.0.1:11434', 'http://example.invalid', 'http://127.0.0.1:0',
                         'http://localhost:999999', 'http://u:p@localhost', 'http://localhost/api',
                         'http://localhost?secret=x', 'http://localhost#x']:
            with self.assertRaises(ValueError, msg=endpoint):
                Client({**cfg, 'base_url': endpoint})
        for endpoint in ['http://127.0.0.1:11434', 'http://localhost:11435/', 'http://[::1]:11434']:
            Client({**cfg, 'base_url': endpoint})

    def test_connection_error_has_endpoint_and_recovery_steps(self):
        c = Client({**read(ROOT / 'config.json'), 'base_url': 'http://127.0.0.1:11434'})
        with patch.object(c.api, 'probe', side_effect=ModelError('[WinError 10061] connection refused')):
            with self.assertRaisesRegex(ModelError, '11434.*Open Ollama'):
                c.probe()

    def test_inventory_preserves_authoritative_manifest_and_reports_missing_files(self):
        spec = importlib.util.spec_from_file_location('refresh_manifest_for_test', ROOT / 'scripts/refresh_manifest.py')
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'changed.py').write_text('changed')
            write(root / 'FINISHED_MANIFEST.json', {'files': {'changed.py': 'different', 'missing.py': 'missing'}})
            before = (root / 'FINISHED_MANIFEST.json').read_bytes()
            result = module.inventory(root)
            self.assertEqual(result['changed'], ['changed.py'])
            self.assertEqual(result['missing'], ['missing.py'])
            self.assertEqual((root / 'FINISHED_MANIFEST.json').read_bytes(), before)
            self.assertTrue((root / 'runs/maintenance/working_copy_inventory.json').exists())


if __name__ == '__main__':
    unittest.main()

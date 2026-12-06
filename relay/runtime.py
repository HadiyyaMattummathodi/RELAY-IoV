"""Start/reuse Ollama at the configured loopback endpoint.

The ordinary demo needs the base model only. Fine-tuned weights are imported only
when the selected backend requires them, or explicitly for the A100/FT workflow.
"""
import os
import shutil
import subprocess
import time
from urllib.parse import urlparse
from .common import ROOT, read, write, verify_artifact, environment, file_hash
from .client import Client


def _host(base_url):
    parsed = urlparse(base_url)
    host = parsed.hostname
    # Client validates the endpoint before this helper is used.
    return ('[' + host + ']' if ':' in host else host) + ':' + str(parsed.port or 80)


def _require_cli():
    if shutil.which('ollama') is None:
        raise RuntimeError('The Ollama command is not on PATH for this startup/download step. Open the Ollama desktop app, '
                           'or install Ollama and reopen this terminal, then rerun the launcher.')


def start(workers=1, a100=False, include_finetuned=False):
    if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
        raise ValueError('workers must be a positive integer')
    cfg = read(ROOT / 'config.json')
    client = Client(cfg)
    endpoint = cfg['base_url'].rstrip('/')
    env = os.environ.copy()
    env.update(OLLAMA_HOST=_host(endpoint), OLLAMA_FLASH_ATTENTION='1',
               OLLAMA_KV_CACHE_TYPE='q8_0', OLLAMA_NUM_PARALLEL=str(workers),
               OLLAMA_MAX_LOADED_MODELS='2' if a100 else '1', OLLAMA_NO_CLOUD='1')
    # Reuse the configured service. Do not unload models belonging to another app.
    try:
        client.api.request('/api/version', timeout=2)
        alive = True
    except Exception:
        alive = False
    if not alive:
        _require_cli()
        folder = ROOT / 'runs/runtime'
        folder.mkdir(parents=True, exist_ok=True)
        opts = {'env': env, 'stderr': subprocess.STDOUT}
        if os.name == 'nt':
            opts['creationflags'] = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS
        else:
            opts['start_new_session'] = True
        with (folder / 'ollama.log').open('a', encoding='utf-8') as log:
            process = subprocess.Popen(['ollama', 'serve'], stdout=log, **opts)
        for _ in range(90):
            try:
                client.api.request('/api/version', timeout=2)
                break
            except Exception:
                if process.poll() is not None:
                    raise RuntimeError(f'Ollama server exited while starting {endpoint}. See runs/runtime/ollama.log; '
                                       'check config.json base_url matches the running Ollama service.')
                time.sleep(1)
        else:
            raise RuntimeError(f'Ollama did not become ready at {endpoint}. See runs/runtime/ollama.log.')
        write(folder / 'server.json', {'pid': process.pid, 'endpoint': endpoint, 'workers': workers, 'a100': a100,
                                      'environment': {k: v for k, v in env.items() if k.startswith('OLLAMA_')}})
    try:
        client.identity()
    except Exception as exc:
        # Do not treat connection, transport or model-capability errors as missing weights.
        if 'Model not downloaded.' not in str(exc):
            raise
        _require_cli()
        subprocess.run(['ollama', 'pull', cfg['model']], env=env, check=True)
        client.identity()
    policy = ROOT / 'artifacts/policy.json'
    need_ft = bool(include_finetuned or a100 or (policy.exists() and read(policy).get('backend') == 'adapted'))
    if need_ft:
        export = ROOT / 'artifacts/export'
        weights = export / 'relay-iov-q4_k_m.gguf'
        current = None
        try:
            current = client.identity(cfg['ft_model'])
        except Exception as exc:
            if 'Model not downloaded.' not in str(exc):
                raise
        if weights.is_file():
            verify_artifact(export)
            marker = ROOT / 'runs/runtime/imported.json'
            expected_hash = file_hash(weights)
            previous = read(marker) if marker.exists() else {}
            if current is None or previous.get('gguf_sha256') != expected_hash or previous.get('ollama_digest') != current['digest']:
                _require_cli()
                subprocess.run(['ollama', 'create', cfg['ft_model'], '-f', 'Modelfile'], cwd=export, env=env, check=True)
                write(marker, {'gguf_sha256': expected_hash, 'ollama_digest': client.identity(cfg['ft_model'])['digest']})
        elif current is None:
            raise RuntimeError('The selected workflow needs the fine-tuned model, but it is neither installed in Ollama '
                               'nor present at artifacts/export/relay-iov-q4_k_m.gguf. Restore the original trained weights '
                               'or use the telemetry backend; ordinary telemetry-agent demos do not need this file.')
    result = client.probe()
    write(ROOT / 'runs/runtime/health.json', {'result': result, 'endpoint': endpoint, 'environment': environment()})
    print(f'Ollama ready at {endpoint}.', flush=True)
    return result

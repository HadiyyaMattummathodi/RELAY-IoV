"""Small utilities shared by Windows, Colab and the evaluation runner."""
import hashlib
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'),
                      parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))

def write(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding='utf-8')
    os.replace(temporary, path)

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()

def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''): h.update(chunk)
    return h.hexdigest()

def now(): return datetime.now(timezone.utc).isoformat()

def code_hash():
    paths = [p for name in ['relay','iov'] for p in (ROOT/name).rglob('*')
             if p.is_file() and p.suffix in {'.py','.txt','.html','.css','.js'}]
    return digest({p.relative_to(ROOT).as_posix(): file_hash(p) for p in sorted(paths)})

def environment():
    from importlib.metadata import version, PackageNotFoundError
    result = {'python':sys.version, 'platform':platform.platform(), 'code_hash':code_hash()}
    for name in ['numpy','pandas','scikit-learn','pydantic','torch','transformers','peft','accelerate']:
        try: result[name] = version(name)
        except PackageNotFoundError: pass
    return result

def contained(root, relative):
    root = Path(root).resolve(); path = (root/relative).resolve()
    if not path.is_relative_to(root): raise ValueError('Path escapes project directory')
    return path

def verify_artifact(folder):
    folder = Path(folder); manifest = read(folder/'manifest.json')
    for name, expected in manifest['files'].items():
        if file_hash(contained(folder,name)) != expected: raise ValueError('Artifact changed: '+name)
    return manifest

def seal(folder, metadata):
    folder = Path(folder)
    files = {p.relative_to(folder).as_posix():file_hash(p) for p in sorted(folder.rglob('*'))
             if p.is_file() and p.name != 'manifest.json' and not p.name.endswith('.tmp')}
    manifest = {'created_at':now(), 'files':files, **metadata}
    write(folder/'manifest.json',manifest)
    return manifest

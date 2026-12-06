"""Small, shared I/O helpers. All JSON is UTF-8 and rejects NaN/Infinity."""
import hashlib
import json
import os
import platform
from pathlib import Path
from datetime import datetime, timezone


def dumps(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def digest(value):
    return hashlib.sha256(dumps(value).encode()).hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path):
    def invalid_constant(value):
        raise ValueError('Non-finite JSON constant in ' + str(path) + ': ' + value)
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), parse_constant=invalid_constant)


def write_json(path, value):
    """Atomic replacement: an interrupted write does not destroy an earlier trace."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    os.replace(tmp, path)


def now():
    return datetime.now(timezone.utc).isoformat()


def source_hash():
    root = Path(__file__).parent
    return digest({p.relative_to(root).as_posix(): file_hash(p) for p in sorted(root.rglob("*"))
                   if p.is_file() and p.suffix in {".py", ".txt", ".html", ".js", ".css"}})


def environment():
    import pydantic
    from . import __version__
    from importlib.metadata import version
    return {"project_version":__version__, "python": platform.python_version(), "platform": platform.platform(),
            "pydantic": pydantic.__version__, 'matplotlib':version('matplotlib'),
            'numpy':version('numpy'), "source_hash": source_hash()}

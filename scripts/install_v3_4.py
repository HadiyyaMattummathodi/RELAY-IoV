"""Install a verified RELAY 3.4 patch without overwriting experiments or local edits.

Standard library only; run this from the separately extracted patch directory.
PATCH_MANIFEST.json schema 1 contains release='3.4' and files mapping paths to
{sha256, accepted_previous_sha256: [...]}. RELEASE_MANIFEST_v3_4.json is a listed
payload file and is installed last. Old checksums identify compatible source
versions; they are never refreshed from whatever happens to be on the laptop.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tempfile
import uuid

RELEASE_FILE = 'RELEASE_MANIFEST_v3_4.json'
PROTECTED = {'config.json', 'artifacts', 'runs', 'provenance', '.venv', 'venv', '.git', '.relay_backups', 'monitoring-dataset'}
HASH_PATTERN = re.compile(r'[0-9a-f]{64}')
RESERVED = {'CON', 'PRN', 'AUX', 'NUL', *(f'COM{i}' for i in range(1, 10)), *(f'LPT{i}' for i in range(1, 10))}


class InstallError(ValueError):
    pass


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    try:
        return json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError) as exc:
        raise InstallError(f'Cannot read valid JSON: {path.name}: {exc}') from exc


def _reject_links(path):
    """Check lexical ancestors before resolving, including Windows directory junctions."""
    path = Path(os.path.abspath(path))
    for part in [*reversed(path.parents), path]:
        junction = getattr(part, 'is_junction', lambda: False)()
        if part.is_symlink() or junction:
            raise InstallError(f'Symlinks and directory junctions are not allowed in install paths: {part}')
    return path


def _relative(name):
    if not isinstance(name, str) or not name or '\\' in name:
        raise InstallError('Patch paths must be nonempty forward-slash relative paths')
    p = PurePosixPath(name)
    if p.is_absolute() or p.as_posix() != name or any(x in {'', '.', '..'} for x in p.parts):
        raise InstallError(f'Unsafe patch path: {name}')
    if p.parts[0].casefold() in PROTECTED or p.parts[0].startswith('.'):
        raise InstallError(f'Patch may not modify protected project data: {name}')
    for part in p.parts:
        if re.search(r'[\x00-\x1f<>:"|?*]', part) or part.endswith((' ', '.')) or part.split('.')[0].upper() in RESERVED:
            raise InstallError(f'Patch path is not a safe Windows filename: {name}')
    return Path(*p.parts)


def _target(root, relative):
    path = _reject_links(root / relative)
    if not path.is_relative_to(root):
        raise InstallError(f'Path escapes installation directory: {relative}')
    return path


def inspect_patch(patch_dir, project_dir):
    """Read and verify all payload and destination bytes; make no filesystem changes."""
    patch_dir = _reject_links(patch_dir)
    project_dir = _reject_links(project_dir)
    if not (project_dir / 'config.json').is_file() or not (project_dir / 'relay/__main__.py').is_file():
        raise InstallError('Choose the existing relay-iov folder containing config.json and relay/__main__.py')
    _reject_links(project_dir / 'config.json'); _reject_links(project_dir / 'relay/__main__.py')
    manifest_path = _reject_links(patch_dir / 'PATCH_MANIFEST.json')
    manifest = read_json(manifest_path)
    if (not isinstance(manifest, dict) or manifest.get('schema_version') != 1
            or manifest.get('release') != '3.4' or not isinstance(manifest.get('files'), dict)):
        raise InstallError('Unsupported or incomplete PATCH_MANIFEST.json')
    if RELEASE_FILE not in manifest['files']:
        raise InstallError(f'Patch is missing its verified release manifest: {RELEASE_FILE}')
    entries = []; seen = set()
    for name, spec in sorted(manifest['files'].items()):
        relative = _relative(name)
        if name.casefold() in seen:
            raise InstallError(f'Case-insensitive duplicate payload path: {name}')
        seen.add(name.casefold())
        if not isinstance(spec, dict) or not HASH_PATTERN.fullmatch(str(spec.get('sha256', ''))):
            raise InstallError(f'Invalid payload checksum for {name}')
        previous = spec.get('accepted_previous_sha256', [])
        if not isinstance(previous, list) or any(not isinstance(h, str) or not HASH_PATTERN.fullmatch(h) for h in previous):
            raise InstallError(f'Invalid accepted previous checksums for {name}')
        source = _target(patch_dir, relative)
        destination = _target(project_dir, relative)
        if not source.is_file():
            raise InstallError(f'Missing payload file: {name}')
        payload = source.read_bytes()
        if sha256(payload) != spec['sha256']:
            raise InstallError(f'Patch payload checksum mismatch: {name}; extract the complete original patch again')
        if destination.exists() and not destination.is_file():
            raise InstallError(f'Expected a regular destination file: {name}')
        existing = destination.read_bytes() if destination.exists() else None
        old_hash = sha256(existing) if existing is not None else None
        if old_hash is not None and old_hash != spec['sha256'] and old_hash not in previous:
            raise InstallError(f'Unrecognised local change in {name}. No files have been installed; preserve this file and resolve the difference before applying the patch.')
        entries.append({'name': name, 'relative': relative, 'data': payload, 'sha256': spec['sha256'],
                        'old_sha256': old_hash, 'old_data': existing,
                        'action': 'unchanged' if old_hash == spec['sha256'] else 'replace' if old_hash is not None else 'create'})
    # Check the complete image that would exist after installation, including
    # fitted models/data that the patch is explicitly forbidden to overwrite.
    # Merely hashing the manifest file does not prove its contents are usable.
    payloads = {entry['name']: entry for entry in entries}
    try:
        release = json.loads(payloads[RELEASE_FILE]['data'].decode('utf-8-sig'))
    except (UnicodeError, ValueError) as exc:
        raise InstallError('The release manifest payload is not valid JSON') from exc
    if (not isinstance(release, dict) or release.get('schema_version') != 1
            or release.get('release') != '3.4' or not isinstance(release.get('files'), dict)
            or not release['files']):
        raise InstallError('The release manifest payload has an unsupported or empty file list')
    release_seen = set()
    for name, expected in release['files'].items():
        if not isinstance(name, str) or not name or '\\' in name:
            raise InstallError('Unsafe file path in release manifest')
        relative = PurePosixPath(name)
        if (relative.is_absolute() or relative.as_posix() != name or '..' in relative.parts
                or name.casefold() in release_seen or not HASH_PATTERN.fullmatch(str(expected))):
            raise InstallError('Invalid path or checksum in release manifest: ' + name)
        if any(re.search(r'[\x00-\x1f<>:"|?*]', part) or part.endswith((' ', '.'))
               or part.split('.')[0].upper() in RESERVED for part in relative.parts):
            raise InstallError('Unsafe Windows path in release manifest: ' + name)
        release_seen.add(name.casefold())
        destination = _target(project_dir, Path(*relative.parts))
        if name in payloads:
            actual = payloads[name]['sha256']
        else:
            if not destination.is_file():
                raise InstallError('Required release file is missing from the project and patch: ' + name)
            actual = sha256(destination.read_bytes())
        if actual != expected:
            raise InstallError('Release manifest does not match the proposed installed file: ' + name)
    # Ordinary source must be in place before the new integrity manifest becomes active.
    entries.sort(key=lambda e: (e['name'] == RELEASE_FILE, e['name']))
    return {'patch_dir': patch_dir, 'project_dir': project_dir, 'entries': entries,
            'patch_manifest_sha256': sha256(manifest_path.read_bytes())}


@contextmanager
def _install_lock(path):
    with path.open('a+b') as stream:
        stream.seek(0, 2)
        if stream.tell() == 0: stream.write(b'0'); stream.flush()
        stream.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise InstallError('Another RELAY patch installation is already running') from exc
        try:
            yield
        finally:
            stream.seek(0)
            if os.name == 'nt': msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else: fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def _new_file(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(data); stream.flush(); os.fsync(stream.fileno())


def _json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode('utf-8')


def _atomic_write(path, data):
    """Replace a regular file only after the complete bytes reach a sibling temp file."""
    _reject_links(path)
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else None
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(prefix='.relay_v3_4_', dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(data); stream.flush(); os.fsync(stream.fileno())
        if mode is not None: os.chmod(temporary, mode)
        _reject_links(path)
        os.replace(temporary, path)
    finally:
        if temporary is not None: temporary.unlink(missing_ok=True)


def install(patch_dir, project_dir, dry_run=False):
    plan = inspect_patch(patch_dir, project_dir)
    changes = [e for e in plan['entries'] if e['action'] != 'unchanged']
    result = {'project_dir': str(plan['project_dir']), 'dry_run': bool(dry_run), 'changes':
              [{'path': e['name'], 'action': e['action']} for e in changes], 'already_current': not changes}
    if dry_run or not changes: return result
    project = plan['project_dir']
    backup_root = _target(project, Path('.relay_backups'))
    backup_root.mkdir(exist_ok=True)
    with _install_lock(_target(backup_root, Path('.install_v3_4.lock'))):
        # Revalidate after acquiring the lock; a second installer may have just finished.
        plan = inspect_patch(patch_dir, project_dir)
        changes = [e for e in plan['entries'] if e['action'] != 'unchanged']
        if not changes:
            result.update(changes=[], already_current=True); return result
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        backup = backup_root / f'v3_4_{stamp}_{uuid.uuid4().hex[:8]}'
        backup.mkdir()
        record = {'release': '3.4', 'project_dir': str(project), 'created_at_utc': stamp,
                  'patch_manifest_sha256': plan['patch_manifest_sha256'],
                  'files': [{'path': e['name'], 'old_sha256': e['old_sha256'], 'new_sha256': e['sha256'], 'action': e['action']} for e in changes]}
        _new_file(backup / 'transaction.json', _json_bytes(record))
        for entry in changes:
            if entry['old_data'] is not None:
                _new_file(backup / 'files' / entry['relative'], entry['old_data'])
        # Preserve original integrity records even when the patch leaves them untouched.
        for path in sorted(project.glob('*MANIFEST*.json')):
            _reject_links(path)
            if path.is_file(): _new_file(backup / 'preserved_manifests' / path.name, path.read_bytes())
        applied = []; created_dirs = []
        try:
            for entry in changes:
                path = _target(project, entry['relative'])
                current = sha256(path.read_bytes()) if path.exists() else None
                if current != entry['old_sha256']:
                    raise InstallError(f'{entry["name"]} changed during installation; stopping and rolling back')
                missing = []; parent = path.parent
                while not parent.exists(): missing.append(parent); parent = parent.parent
                for directory in reversed(missing):
                    _reject_links(directory); directory.mkdir(); created_dirs.append(directory)
                # Include a possibly partially completed replace in rollback coverage.
                applied.append(entry)
                _atomic_write(path, entry['data'])
                if sha256(path.read_bytes()) != entry['sha256']:
                    raise InstallError(f'Installed checksum mismatch: {entry["name"]}')
            _new_file(backup / 'result.json', _json_bytes({'status': 'installed', 'files': len(changes)}))
        except BaseException as exc:
            errors = []
            for entry in reversed(applied):
                try:
                    path = _target(project, entry['relative'])
                    current = sha256(path.read_bytes()) if path.exists() else None
                    if current is not None and current not in {entry['sha256'], entry['old_sha256']}:
                        raise InstallError('File changed externally during rollback; preserve it and recover from the backup manually')
                    if entry['old_data'] is None: path.unlink(missing_ok=True)
                    else: _atomic_write(path, (backup / 'files' / entry['relative']).read_bytes())
                except BaseException as rollback_exc:
                    errors.append(f'{entry["name"]}: {rollback_exc}')
            for directory in reversed(created_dirs):
                try: directory.rmdir()
                except OSError: pass
            status = {'status': 'rollback_incomplete' if errors else 'rolled_back', 'error': str(exc), 'rollback_errors': errors}
            try: _new_file(backup / 'result.json', _json_bytes(status))
            except OSError: pass
            message = f'Patch installation stopped: {exc}. ' + ('Rollback needs manual recovery: ' + '; '.join(errors) if errors else 'Original files were restored.')
            raise InstallError(message + f' Backup: {backup}') from exc
    result.update(backup_dir=str(backup), installed_files=len(changes))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--patch-dir', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--project-dir', type=Path, help='Existing relay-iov directory, containing config.json')
    parser.add_argument('--dry-run', action='store_true', help='Verify and list changes without writing anything')
    parser.add_argument('--details', action='store_true', help='List every installed report/trace file as well as source files')
    args = parser.parse_args(argv)
    project = args.project_dir
    if project is None:
        candidates = [Path.cwd(), args.patch_dir]
        project = next((p for p in candidates if (p / 'config.json').is_file() and (p / 'relay/__main__.py').is_file()), None)
        if project is None:
            parser.error('Supply --project-dir with your existing relay-iov folder')
    try:
        result = install(args.patch_dir, project, args.dry_run)
    except (InstallError, OSError) as exc:
        print(f'INSTALL STOPPED: {exc}'); return 1
    print(('DRY RUN: verified changes for ' if args.dry_run else 'RELAY 3.4 installation verified for ') + result['project_dir'])
    shown = result['changes'] if args.details else result['changes'][:30]
    for item in shown: print(f'  {item["action"]}: {item["path"]}')
    if len(shown) < len(result['changes']):
        print(f'  ... and {len(result["changes"])-len(shown)} additional files (use --details for the full list).')
    print(f'Total changed files: {len(result["changes"])}')
    if result['already_current']: print('All listed files are already current; nothing changed.')
    if 'backup_dir' in result: print('Backup: ' + result['backup_dir'])
    if not args.dry_run: print('Next: run .venv\\Scripts\\python.exe -m relay check from the project folder.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

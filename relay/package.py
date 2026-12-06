"""Portable finished project, without venvs, caches or previous-version dependencies."""
import argparse
import zipfile
from pathlib import Path
from .common import ROOT,read,write,file_hash,code_hash,now,verify_artifact,digest

PROJECT_DIRECTORIES = {'relay','iov','monitoring-dataset','docs','notebooks','scripts','tests_v2',
                       'provenance','artifacts','runs','reports','.venv','venv','.git','.relay_backups'}
CACHE_NAMES = {'__pycache__','.pytest_cache','.mypy_cache','.ruff_cache','.cache','node_modules','runtime'}


def _output_path(output):
    """A release export may replace its own archive, never project evidence."""
    candidate = Path(output).absolute()
    if candidate.suffix.lower() != '.zip':
        raise ValueError('Package output must be a .zip archive')
    if candidate.is_symlink():
        raise ValueError('Package output may not be a symlink')
    output = candidate.resolve()
    root = ROOT.resolve()
    if output.is_relative_to(root):
        relative = output.relative_to(root)
        if len(relative.parts) > 1 and relative.parts[0].casefold() in PROJECT_DIRECTORIES:
            raise ValueError('Write the package beside the project or in its top-level folder; source, artifacts and results are preserved')
    if output.exists() and (not output.is_file() or not zipfile.is_zipfile(output)):
        raise ValueError('Package output already exists and is not a valid ZIP archive')
    temporary = output.with_suffix(output.suffix + '.incomplete')
    if temporary.is_symlink():
        raise ValueError('Package temporary output may not be a symlink')
    return output


def _exportable(path, output, temporary):
    relative = path.relative_to(ROOT)
    if not path.is_file() or path.resolve() in {output, temporary, output.with_suffix('.sha256.json')}: return False
    if any(part in CACHE_NAMES for part in relative.parts): return False
    if path.suffix.lower() in {'.pyc','.tmp','.lock','.incomplete'}: return False
    for part in [path, *path.parents]:
        if part == ROOT: break
        if part.is_symlink() or getattr(part, 'is_junction', lambda: False)(): return False
    return True

def package(output, include_finetuned=False):
    output = _output_path(output)
    if any((ROOT/name).exists() or (ROOT/name).is_symlink() for name in ['RELEASE_MANIFEST_v3_4.json','RELEASE_MANIFEST_v3_3.json']):
        return package_release(output, include_finetuned)
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    if not (ROOT/'runs/final/completed.json').exists():raise ValueError('Final experiment must finish before creating the finished-project package.')
    complete=read(ROOT/'runs/final/completed.json');frozen=read(ROOT/'runs/final/frozen_plan.json')
    if complete['actual']!=complete['expected']:raise ValueError('Final scheduled-run accounting is incomplete')
    if frozen['identity']['code']!=code_hash():raise ValueError('Inference code changed after final testing; preserve the evaluated source version.')
    verify_artifact(ROOT/'artifacts/export');verify_artifact(ROOT/'artifacts/learned')
    if not (ROOT/'artifacts/export/relay-iov-q4_k_m.gguf').is_file():raise ValueError('The portable fine-tuned GGUF is missing')
    traces=list((ROOT/'runs/final/traces').glob('*.json'))
    if len(traces)!=complete['expected']:raise ValueError('Final trace files do not match the completed run count')
    for path in traces:
        r=read(path)
        if r.get('trace_sha256')!=digest({k:v for k,v in r.items() if k!='trace_sha256'}):raise ValueError('A completed trace changed: '+path.name)
    allowed=['relay','iov','monitoring-dataset','docs','notebooks','scripts','tests_v2','provenance',
             'artifacts/learned','artifacts/export','runs/final','runs/validation']
    files=[]
    for name in allowed:
        files.extend(p for p in (ROOT/name).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in {'.pyc','.lock','.tmp'})
    files.extend(p for p in ROOT.iterdir() if p.is_file() and p.suffix in {'.json','.md','.txt','.toml','.cmd','.ps1','.html'})
    sft=ROOT/'artifacts/sft'
    if sft.exists():files.extend(p for p in sft.glob('*.json') if p.name not in {'tokens.json','manifest.json'})
    for p in [ROOT/'artifacts/data_plan.json',ROOT/'artifacts/policy.json',ROOT/'artifacts/gpu_smoke.json']:
        if p.exists():files.append(p)
    files=sorted(set(files));files=[p for p in files if p.name not in {'PACKAGE_MANIFEST.json','FINISHED_MANIFEST.json'}]
    receipt={'created_at':now(),'code_hash':code_hash(),'files':{p.relative_to(ROOT).as_posix():file_hash(p) for p in files}}
    write(ROOT/'FINISHED_MANIFEST.json',receipt);files.append(ROOT/'FINISHED_MANIFEST.json')
    temporary=output.with_suffix('.incomplete')
    with zipfile.ZipFile(temporary,'w',allowZip64=True) as z:
        for p in files:z.write(p,'relay-iov/'+p.relative_to(ROOT).as_posix(),compress_type=zipfile.ZIP_STORED if p.suffix=='.gguf' else zipfile.ZIP_DEFLATED)
    temporary.replace(output)
    write(output.with_suffix('.sha256.json'),{'file':output.name,'bytes':output.stat().st_size,'sha256':file_hash(output)})
    print('Finished project:',output,flush=True);return output

def package_release(output, include_finetuned=False):
    """Bundle the verified release and current evidence without claiming new tests.

    Unlike the historical A100 exporter this does not require optional GGUF
    weights or pretend that the new source produced the old frozen results.
    """
    verify()
    output=_output_path(output);output.parent.mkdir(parents=True,exist_ok=True)
    temporary=output.with_suffix(output.suffix+'.incomplete')
    directories=['relay','iov','monitoring-dataset','docs','notebooks','scripts','tests_v2','provenance','artifacts','runs','reports']
    files=[]
    for name in directories:
        for p in (ROOT/name).rglob('*'):
            if not _exportable(p, output, temporary):continue
            if p.suffix=='.gguf' and not include_finetuned:continue
            if p.resolve() in {output,temporary}:continue
            files.append(p)
    files += [p for p in ROOT.iterdir() if _exportable(p, output, temporary) and p.suffix in {'.json','.md','.txt','.toml','.cmd','.ps1','.html'}]
    with zipfile.ZipFile(temporary,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for p in sorted(set(files)):
            z.write(p,'relay-iov/'+p.relative_to(ROOT).as_posix(),
                    compress_type=zipfile.ZIP_STORED if p.suffix=='.gguf' else zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(temporary) as z:
        bad=z.testzip()
        if bad:raise ValueError('Archive verification failed: '+bad)
    temporary.replace(output)
    write(output.with_suffix('.sha256.json'),{'file':output.name,'bytes':output.stat().st_size,'sha256':file_hash(output),
          'release':verify()['release'],'scope':'Current verified source with separately identified historical experiments and development results.',
          'optional_finetuned_gguf_included':include_finetuned})
    print('Verified release package:',output,flush=True);return output

def verify():
    current = ROOT/'RELEASE_MANIFEST_v3_4.json'
    release=current if current.exists() or current.is_symlink() else ROOT/'RELEASE_MANIFEST_v3_3.json'
    if release.is_symlink(): raise ValueError('Release manifest may not be a symlink; restore its original file')
    if release.exists():
        receipt=read(release)
        expected_release = '3.4' if release.name == 'RELEASE_MANIFEST_v3_4.json' else '3.3'
        if (not isinstance(receipt,dict) or receipt.get('schema_version')!=1 or receipt.get('release')!=expected_release
                or not isinstance(receipt.get('files'),dict) or not receipt['files']):
            raise ValueError('Unknown release manifest format')
        from .common import contained
        failures=[]
        for name,expected in receipt['files'].items():
            p=contained(ROOT,name)
            if not p.is_file(): failures.append('missing: '+name)
            elif file_hash(p)!=expected: failures.append('changed: '+name)
        if failures:
            raise ValueError('Release integrity failed ('+str(len(failures))+' files): '+ '; '.join(failures[:8])+'. Restore the matching release or reinstall its verified patch; do not regenerate trusted hashes from the working copy.')
        print(f'RELAY {expected_release} release integrity passed: {len(receipt["files"])} files. Local configuration and new results are intentionally outside the release hash set.')
        return receipt
    manifest=ROOT/'FINISHED_MANIFEST.json'
    if not manifest.exists():manifest=ROOT/'PACKAGE_MANIFEST.json'
    receipt=read(manifest)
    from .common import contained
    for name,expected in receipt['files'].items():
        if file_hash(contained(ROOT,name))!=expected:raise ValueError('Package file changed or incomplete: '+name)
    print(f'Package integrity passed: {len(receipt["files"])} files.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);p.add_argument('--verify',action='store_true');args=p.parse_args()
    if args.verify:verify()
    elif args.output:package(args.output)
    else:p.error('Choose --output or --verify')

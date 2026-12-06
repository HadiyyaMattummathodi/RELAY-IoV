"""Record a working-copy inventory WITHOUT changing the release integrity manifest.

For an upgrade, use INSTALL_V3_3.cmd from the supplied patch. Rehashing arbitrary
current files would hide corruption and missing files, so this helper deliberately
cannot make a failing release verification pass.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from relay.common import read, write, file_hash, now


def inventory(root=ROOT):
    root = Path(root)
    authoritative = root / 'RELEASE_MANIFEST_v3_3.json'
    if not authoritative.exists():
        authoritative = root / 'FINISHED_MANIFEST.json'
    if not authoritative.exists():
        raise ValueError('No release manifest found. Install the complete release or its supplied patch.')
    expected = read(authoritative).get('files', {})
    result = {'created_at': now(), 'scope': 'Working-copy inventory only; not release verification',
              'release_manifest': authoritative.name, 'changed': [], 'missing': [], 'files': {}}
    for name, wanted in expected.items():
        from relay.common import contained
        path = contained(root, name)
        if not path.is_file():
            result['missing'].append(name)
        else:
            actual = file_hash(path)
            result['files'][name] = actual
            if actual != wanted:
                result['changed'].append(name)
    write(root / 'runs/maintenance/working_copy_inventory.json', result)
    print(f"Inventory saved: {len(result['changed'])} changed and {len(result['missing'])} missing files. "
          'Release manifests were not modified. Use INSTALL_V3_3.cmd to apply the supplied upgrade.')
    return result


if __name__ == '__main__':
    inventory()

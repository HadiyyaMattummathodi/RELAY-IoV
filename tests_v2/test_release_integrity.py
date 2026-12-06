import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from relay.common import write, file_hash
from relay import package


class ReleaseIntegrityTests(unittest.TestCase):
    def test_source_is_checked_but_local_configuration_is_mutable(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);source=root/'source.py';source.write_text('content')
            write(root/'RELEASE_MANIFEST_v3_3.json',{'schema_version':1,'release':'3.3','files':{'source.py':file_hash(source)}})
            write(root/'config.json',{'port':11434})
            with patch.object(package,'ROOT',root):
                package.verify();write(root/'config.json',{'port':11435});package.verify()
                source.write_text('changed')
                with self.assertRaisesRegex(ValueError,'changed: source.py'):package.verify()

    def test_missing_artifact_is_not_silently_dropped(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            write(root/'RELEASE_MANIFEST_v3_3.json',{'schema_version':1,'release':'3.3','files':{'model.bin':'0'*64}})
            with patch.object(package,'ROOT',root),self.assertRaisesRegex(ValueError,'missing: model.bin'):
                package.verify()

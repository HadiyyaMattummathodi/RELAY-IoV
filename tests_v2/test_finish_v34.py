"""An interrupted long experiment must remain resumable after local checks."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from relay import finish as F
from relay.common import read, write


class FinishResumptionTests(unittest.TestCase):
    def test_partial_assessment_does_not_block_renewing_local_checks(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            write(root/'config.json', {'seeds':[17,42,73]})
            folder=root/'runs/v3_4_assessment'
            write(folder/'plan.json', {'scheduled_jobs':[['test',0,'reviewed',17,'full'],['test',0,'reviewed',42,'full']]})
            write(folder/'traces/one.json', {'partial':'preserved'})
            before=(folder/'traces/one.json').read_bytes()
            with patch.object(F,'ROOT',root),patch('relay.package.verify'),patch('relay.common.verify_artifact'),\
                 patch('relay.v3report.v3report') as report:
                result=F.finish(skip_tests=True)
            self.assertTrue(result['success'])
            report.assert_not_called()
            self.assertEqual(result['steps']['reports']['pending_incomplete'],[{'folder':'v3_4_assessment','saved':1,'scheduled':2}])
            self.assertEqual((folder/'traces/one.json').read_bytes(),before)
            self.assertFalse(result['steps']['live_preflight']['passed'])

    def test_collection_failure_does_not_hide_original_check_error(self):
        with TemporaryDirectory() as d:
            root=Path(d);write(root/'config.json',{'seeds':[17,42,73]})
            with patch.object(F,'ROOT',root),patch('relay.package.verify',side_effect=ValueError('original release error')),\
                 patch('relay.materials.collect',side_effect=OSError('ZIP is locked')):
                with self.assertRaisesRegex(ValueError,'original release error'):F.finish(skip_tests=True)
            receipt=read(root/'reports/v3_4_local_checks/latest.json')
            self.assertFalse(receipt['success']);self.assertIn('original release error',receipt['error'])
            self.assertIn('ZIP is locked',receipt['bundle_error'])

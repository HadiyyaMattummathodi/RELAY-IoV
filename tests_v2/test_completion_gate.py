"""A launcher must not announce a successful experiment containing failed runs."""
import unittest
from unittest.mock import patch
from relay.__main__ import main


class CompletionGateTests(unittest.TestCase):
    def test_validation_failure_propagates_to_the_launcher(self):
        with patch('sys.argv',['relay','revalidate','--offline']),patch('relay.revised.revalidate',return_value={'failed_runs':{'reviewed':1},'complete':True}):
            with self.assertRaisesRegex(SystemExit,'failed or missing'):main()

    def test_fresh_test_failure_propagates_to_the_launcher(self):
        with patch('sys.argv',['relay','freshtest','--offline']),patch('relay.fresh.freshtest',return_value={'execution':{'failed_runs':1,'complete':True}}):
            with self.assertRaisesRegex(SystemExit,'failed or missing'):main()

    def test_successful_validation_returns_normally(self):
        with patch('sys.argv',['relay','revalidate','--offline']),patch('relay.revised.revalidate',return_value={'failed_runs':{},'complete':True}):
            main()

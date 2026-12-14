import tempfile
import unittest
from unittest.mock import patch
from run_enhanced import main

class RunnerTests(unittest.TestCase):
    @patch("run_enhanced.engine", return_value=0)
    def test_order(self, engine):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(main(["approved.txt",root,"--sports"]),0)
            self.assertEqual([c.args[0][0] for c in engine.call_args_list],["build","sports","sports"])

    @patch("run_enhanced.engine", return_value=1)
    def test_failure(self, engine):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(main(["approved.txt",root,"--sports"]),1)
            engine.assert_called_once()

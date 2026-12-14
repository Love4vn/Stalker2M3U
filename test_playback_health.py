import unittest
from unittest.mock import Mock
from types import SimpleNamespace
from playback_health import check_playlist

class PlaybackTests(unittest.TestCase):
    def test_decode_evidence(self):
        runner = Mock(side_effect=[SimpleNamespace(returncode=0,stdout="frame=1\n"),SimpleNamespace(returncode=0,stdout="frame=0\n")])
        rows = check_playlist("https://example.invalid/a\nhttps://example.invalid/a\nhttps://example.invalid/b\nhttps://example.invalid/c",2,runner)
        self.assertEqual([r["status"] for r in rows],["decoded","unverified"])
        self.assertEqual(runner.call_count,2)
        self.assertNotIn("example.invalid",str(rows))

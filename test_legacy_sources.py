import unittest
from legacy_sources import parse_legacy

class LegacyTests(unittest.TestCase):
    def test_mixed(self):
        result = parse_legacy("# comment\nMac_playlist.m3u\nhttps://example.invalid/public.m3u\nMac_playlist.m3u\nhttps://example.invalid/portal 00:00:00:00:00:00\n")
        self.assertEqual(result, {"local": ["Mac_playlist.m3u"], "remote": ["https://example.invalid/public.m3u"], "skipped": 1})

    def test_unsafe_references(self):
        result = parse_legacy("../outside.m3u\nhttps://u:p@example.invalid/list.m3u\nhttps://example.invalid/list.m3u?token=x")
        self.assertEqual(result, {"local": [], "remote": [], "skipped": 3})

import unittest
from unittest.mock import patch
from source_parser import parse_sources
from unified_engine import build_playlist

PLAYLIST = "#EXTM3U\n#EXTINF:-1,News\nhttps://example.invalid/news\n"

class EngineTests(unittest.TestCase):
    @patch("unified_engine.export_playlist", return_value=PLAYLIST)
    @patch("unified_engine.fetch_m3u", return_value=PLAYLIST)
    def test_mixed(self, m3u, xtream):
        sources = parse_sources("m3u,https://example.invalid/list\nxtream,https://example.invalid,DEMO")
        result, report = build_playlist(sources, {"DEMO_USERNAME": "demo", "DEMO_PASSWORD": "test"})
        self.assertEqual(result, PLAYLIST)
        self.assertEqual(len(report), 2)
        self.assertTrue(all(row[2] == "success" for row in report))

    @patch("unified_engine.fetch_m3u", side_effect=RuntimeError)
    def test_failure(self, fetch):
        result, report = build_playlist(parse_sources("m3u,https://example.invalid/list"))
        self.assertIsNone(result)
        self.assertEqual(report[0][2], "failed")

    def test_stalker_adapter(self):
        sources = parse_sources("stalker,https://example.invalid,STB")
        self.assertIsNone(build_playlist(sources)[0])
        self.assertEqual(build_playlist(sources, stalker_adapter=lambda source: PLAYLIST)[0], PLAYLIST)

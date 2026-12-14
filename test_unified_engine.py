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

    def test_cached_provider_failure_and_recovery(self):
        import tempfile
        sources = parse_sources("m3u,https://example.invalid/a\nm3u,https://example.invalid/b")
        second = PLAYLIST.replace("/news", "/second")
        updated = PLAYLIST.replace("/news", "/updated")
        with tempfile.TemporaryDirectory() as folder:
            with patch("unified_engine.fetch_m3u", side_effect=[PLAYLIST, second]):
                self.assertIsNotNone(build_playlist(sources, cache_dir=folder)[0])
            with patch("unified_engine.fetch_m3u", side_effect=[updated, RuntimeError()]):
                result, report = build_playlist(sources, cache_dir=folder)
                self.assertIn("/updated", result)
                self.assertIn("/second", result)
                self.assertEqual(report[1][2], "cached")
            with patch("unified_engine.fetch_m3u", return_value=updated):
                self.assertTrue(all(row[2]=="success" for row in build_playlist(sources, cache_dir=folder)[1]))
        with tempfile.TemporaryDirectory() as folder:
            with patch("unified_engine.fetch_m3u", side_effect=[PLAYLIST, RuntimeError()]):
                self.assertIsNone(build_playlist(sources, cache_dir=folder)[0])

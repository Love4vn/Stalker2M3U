import unittest
from unittest.mock import patch
from source_parser import parse_sources
from stalker_adapter import export_stalker
from unified_engine import build_playlist

class FakeGenerator:
    def __init__(self, **kwargs):
        pass
    async def process_portal(self, url, mac):
        return {"channels": [{"name": "Example", "group": "News", "stream_url": "https://example.invalid/stalker", "extvlc_opts": ["#EXTVLCOPT:http-user-agent=Example"]}]}

class AdapterTests(unittest.TestCase):
    def test_adapter(self):
        source = parse_sources("stalker,https://example.invalid,DEMO")[0]
        result = export_stalker(source, {"DEMO_MAC": "02:00:00:00:00:01"}, FakeGenerator)
        self.assertIn("#EXTVLCOPT:http-user-agent=Example", result)
        self.assertIn("https://example.invalid/stalker", result)

    def test_missing_account(self):
        source = parse_sources("stalker,https://example.invalid,DEMO")[0]
        with self.assertRaises(ValueError):
            export_stalker(source, {}, FakeGenerator)

    @patch("unified_engine.export_playlist", return_value="#EXTM3U\n#EXTINF:-1,X\nhttps://example.invalid/x\n")
    @patch("unified_engine.fetch_m3u", return_value="#EXTM3U\n#EXTINF:-1,M\nhttps://example.invalid/m\n")
    def test_three_providers(self, m3u, xtream):
        sources = parse_sources("stalker,https://example.invalid,DEMO\nxtream,https://example.invalid,X\nm3u,https://example.invalid/list")
        env = {"DEMO_MAC": "02:00:00:00:00:01"}
        result, report = build_playlist(sources, env, lambda source: export_stalker(source, env, FakeGenerator))
        self.assertEqual(result.count("#EXTINF:"), 3)
        self.assertTrue(all(row[2] == "success" for row in report))

import unittest
from types import SimpleNamespace
from unittest.mock import patch
from source_parser import parse_sources
from stalker_adapter import export_stalker
from m3u_provider import parse_m3u

class FixtureClient:
    def __init__(self, *args, **kwargs):
        self._token = "fixture-token"
        self._session = None
    async def __aenter__(self): return self
    async def __aexit__(self, *args): pass
    async def handshake(self): return True
    async def get_expiration_info(self): return SimpleNamespace(expiration=None)
    async def get_itv_info(self):
        return {"channels":[{"name":"Fixture News","cmd":"https://example.invalid/news","tv_genre_id":"1"}]}
    async def get_genres(self): return [{"id":"1","title":"News"}]

class OriginalGeneratorTests(unittest.TestCase):
    def test_original_generator(self):
        source = parse_sources("stalker,https://example.invalid,DEMO")[0]
        with patch("generate_playlist.StalkerClient", FixtureClient):
            playlist = parse_m3u(export_stalker(source, {"DEMO_MAC":"02:00:00:00:00:01"}))
        self.assertIn('group-title="News",Fixture News',playlist)
        self.assertIn("https://example.invalid/news",playlist)
        self.assertIn("#EXTVLCOPT:http-header=Authorization: Bearer fixture-token",playlist)

    def test_failed_handshake(self):
        source = parse_sources("stalker,https://example.invalid,DEMO")[0]
        class Rejected(FixtureClient):
            async def handshake(self): return False
        with patch("generate_playlist.StalkerClient", Rejected):
            with self.assertRaises(RuntimeError):
                export_stalker(source, {"DEMO_MAC":"02:00:00:00:00:01"})

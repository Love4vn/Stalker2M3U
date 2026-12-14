import unittest
from unittest.mock import MagicMock
from m3u_provider import parse_m3u, fetch_m3u

SAMPLE = "#EXTM3U\n#EXTINF:-1,News\nhttps://example.invalid/news\n"

class M3UTests(unittest.TestCase):
    def test_deduplication(self):
        self.assertEqual(parse_m3u(SAMPLE + SAMPLE.split("\n", 1)[1]), SAMPLE)

    def test_invalid(self):
        for data in ("<html>", "#EXTM3U\n#EXTINF:-1,Bad\nfile:///tmp/file"):
            with self.assertRaises(ValueError):
                parse_m3u(data)

    def test_fetch(self):
        client = MagicMock()
        response = client.get.return_value.__enter__.return_value
        response.status_code = 200
        response.iter_content.return_value = [SAMPLE.encode()]
        self.assertEqual(fetch_m3u("https://example.invalid/list", client), SAMPLE)
        self.assertFalse(client.get.call_args.kwargs["allow_redirects"])

    def test_reject_insecure_source(self):
        client = MagicMock()
        with self.assertRaises(ValueError):
            fetch_m3u("http://example.invalid/list", client)
        client.get.assert_not_called()

    def test_preserve_playback_directives(self):
        sample = SAMPLE.replace("https://", "#EXTVLCOPT:http-user-agent=Example\nhttps://")
        self.assertEqual(parse_m3u(sample), sample)

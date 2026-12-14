import unittest
from unittest.mock import MagicMock
from source_discovery import extract_candidates, discover

class DiscoveryTests(unittest.TestCase):
    def test_candidates(self):
        html = '<a href="list.m3u">A</a><a href="list.m3u">B</a><a href="https://other.invalid/list.m3u">C</a><a href="secret.m3u?token=x">D</a>'
        result = extract_candidates(html, "https://example.invalid/public/")
        self.assertEqual(result, [{"url": "https://example.invalid/public/list.m3u", "directory": "https://example.invalid/public/", "status": "review_required"}])

    def test_fetch(self):
        client = MagicMock()
        response = client.get.return_value.__enter__.return_value
        response.status_code = 200
        response.iter_content.return_value = [b'<a href="/list.m3u">List</a>']
        self.assertEqual(len(discover("https://example.invalid", client)), 1)
        self.assertFalse(client.get.call_args.kwargs["allow_redirects"])

import unittest
from unittest.mock import Mock
from xtream_provider import export_playlist

class XtreamTests(unittest.TestCase):
    def test_export(self):
        session = Mock()
        categories = Mock(status_code=200)
        categories.json.return_value = [{"category_id": "1", "category_name": "News"}]
        streams = Mock(status_code=200)
        streams.json.return_value = [
            {"stream_id": 42, "name": "Example News", "category_id": "1"},
            {"stream_id": 42, "name": "Duplicate"},
            {"stream_id": "invalid"}
        ]
        session.get.side_effect = [categories, streams]
        result = export_playlist("https://example.invalid", "demo", "test", session)
        self.assertTrue(result.startswith("#EXTM3U\n"))
        self.assertIn('group-title="News",Example News', result)
        self.assertEqual(result.count("#EXTINF"), 1)
        self.assertEqual(session.get.call_count, 2)

    def test_reject_insecure_provider(self):
        session = Mock()
        with self.assertRaises(ValueError):
            export_playlist("http://example.invalid", "demo", "test", session)
        session.get.assert_not_called()

    def test_provider_failure(self):
        session = Mock()
        session.get.return_value.status_code = 401
        with self.assertRaises(RuntimeError):
            export_playlist("https://example.invalid", "demo", "test", session)

if __name__ == "__main__":
    unittest.main()

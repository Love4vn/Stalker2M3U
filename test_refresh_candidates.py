import json
import tempfile
import unittest
from pathlib import Path
from refresh_candidates import refresh

class RefreshTests(unittest.TestCase):
    def test_refresh(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"inventory.json"
            url = "https://example.invalid/list.m3u"
            def scan(directory):
                return [{"url":url}]
            self.assertEqual(refresh(["a","b","a"],path,scan),(1,0))
            before = json.loads(path.read_text())["candidates"][url]
            self.assertEqual(before["directories"],["a","b"])
            self.assertEqual(before["status"],"review_required")
            def fail(directory):
                raise RuntimeError()
            self.assertEqual(refresh(["a"],path,fail),(1,1))
            self.assertEqual(json.loads(path.read_text())["candidates"][url],before)

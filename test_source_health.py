import json
import tempfile
import unittest
from pathlib import Path
from source_parser import parse_sources
from source_health import record_health

class HealthTests(unittest.TestCase):
    def test_recovery(self):
        sources = parse_sources("m3u,https://example.invalid/list.m3u")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"health.json"
            for status in ("success","failed","failed"):
                record_health(path,sources,[(1,"m3u",status)])
            row = next(iter(json.loads(path.read_text()).values()))
            self.assertEqual(row["consecutive_failures"],2)
            self.assertIn("last_success",row)
            self.assertNotIn("example.invalid",path.read_text())
            record_health(path,sources,[(1,"m3u","success")])
            self.assertEqual(next(iter(json.loads(path.read_text()).values()))["consecutive_failures"],0)

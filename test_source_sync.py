import tempfile
import unittest
from pathlib import Path
from source_sync import sync_manifest

class SyncTests(unittest.TestCase):
    def test_valid_and_invalid_updates(self):
        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "candidate.txt"
            destination = Path(directory) / "active.txt"
            valid = "m3u,https://example.invalid/list.m3u\n"
            candidate.write_text(valid + valid)
            self.assertEqual(sync_manifest(candidate, destination), 1)
            self.assertEqual(destination.read_text(), valid)
            for invalid in ("", "unknown,https://example.invalid", "m3u,http://example.invalid"):
                candidate.write_text(invalid)
                with self.assertRaises(ValueError):
                    sync_manifest(candidate, destination)
                self.assertEqual(destination.read_text(), valid)

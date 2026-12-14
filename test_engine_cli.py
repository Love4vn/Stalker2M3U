import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from engine_cli import main

class CLITests(unittest.TestCase):
    @patch("engine_cli.discover", return_value=[{"url":"https://example.invalid/list.m3u","status":"review_required"}])
    @patch("engine_cli.build_playlist", return_value=("#EXTM3U\n#EXTINF:-1,News\nhttps://example.invalid/news\n", [(1,"m3u","success")]))
    def test_workflow(self, build, discover):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            report, candidate, active, output = [root / name for name in ("report.json","candidate.txt","active.txt","output.m3u")]
            self.assertEqual(main(["discover","https://example.invalid",str(report)]), 0)
            self.assertFalse(active.exists())
            candidate.write_text("m3u,https://example.invalid/list.m3u\n")
            self.assertEqual(main(["sync",str(candidate),str(active)]), 0)
            self.assertEqual(main(["build",str(active),str(output)]), 0)
            self.assertIn("#EXTINF",output.read_text())
            build.return_value = (None, [(1,"m3u","failed")])
            before = output.read_text()
            self.assertEqual(main(["build",str(active),str(output)]), 1)
            self.assertEqual(output.read_text(),before)

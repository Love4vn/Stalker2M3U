import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from sports_adapter import run_sports, SCRIPTS

SAMPLE = "#EXTM3U\n#EXTINF:-1,Example\nhttps://example.invalid/news\n"

class SportsTests(unittest.TestCase):
    def test_both_scripts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "input.m3u", root / "output.m3u"
            source.write_text(SAMPLE)
            for kind, (script, filename) in SCRIPTS.items():
                def runner(command, cwd, **kwargs):
                    self.assertEqual(Path(command[1]).name, script)
                    self.assertEqual((cwd / "M3U_list.txt").read_text(), "input.m3u\n")
                    self.assertEqual((cwd / "input.m3u").read_text(), SAMPLE)
                    (cwd / filename).write_text(SAMPLE)
                    return SimpleNamespace(returncode=0)
                run_sports(kind, source, output, runner)
                self.assertEqual(output.read_text(), SAMPLE)
            with self.assertRaises(RuntimeError):
                run_sports("football", source, output, lambda *a, **k: SimpleNamespace(returncode=1))
            self.assertEqual(output.read_text(), SAMPLE)

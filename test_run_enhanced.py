import tempfile
import unittest
from unittest.mock import patch
from run_enhanced import main

class RunnerTests(unittest.TestCase):
    @patch("run_enhanced.engine", return_value=0)
    def test_order(self, engine):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(main(["approved.txt",root,"--sports"]),0)
            self.assertEqual([c.args[0][0] for c in engine.call_args_list],["build","sports","sports"])

    @patch("run_enhanced.engine", return_value=1)
    def test_failure(self, engine):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(main(["approved.txt",root,"--sports"]),1)
            engine.assert_called_once()

    def test_real_cli_with_mocked_transport(self):
        from pathlib import Path
        sample = "#EXTM3U\n#EXTINF:-1,Example\nhttps://example.invalid/channel\n"
        with tempfile.TemporaryDirectory() as root:
            manifest = Path(root) / "sources.txt"
            manifest.write_text("m3u,https://example.invalid/list.m3u\n")
            output = Path(root) / "output"
            with patch("unified_engine.fetch_m3u", return_value=sample):
                self.assertEqual(main([str(manifest), str(output)]), 0)
            self.assertEqual((output / "combined.m3u").read_text(), sample)
            with patch("unified_engine.fetch_m3u", side_effect=RuntimeError):
                self.assertEqual(main([str(manifest), str(output)]), 1)
            self.assertEqual((output / "combined.m3u").read_text(), sample)

    @patch("run_enhanced.refresh", return_value=(2,1))
    @patch("run_enhanced.engine", return_value=0)
    def test_maintenance_continues_on_refresh_failure(self, engine, refresh):
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            directories = root / "directories.txt"
            directories.write_text("https://example.invalid/\n")
            self.assertEqual(main(["approved.txt",folder,"--directories",str(directories),"--health","--sports"]),1)
            refresh.assert_called_once_with(["https://example.invalid/"],root/"inventory.json")
            self.assertEqual(engine.call_args_list[0].args[0],["build","approved.txt",str(root/"combined.m3u"),"--health",str(root/"health.json")])
            self.assertEqual(len(engine.call_args_list),3)

    @patch("run_enhanced.engine", side_effect=[0, RuntimeError(), 0])
    def test_sports_failure_isolated(self, engine):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(main(["approved.txt",root,"--sports","--cache"]),1)
            self.assertEqual(len(engine.call_args_list),3)
            self.assertIn("--cache-dir",engine.call_args_list[0].args[0])

    def test_health_failure_preserves_new_playlist(self):
        from pathlib import Path
        sample = "#EXTM3U\n#EXTINF:-1,Example\nhttps://example.invalid/channel\n"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            manifest = root / "sources.txt"
            manifest.write_text("m3u,https://example.invalid/list.m3u\n")
            with patch("unified_engine.fetch_m3u", return_value=sample), patch("engine_cli.record_health", side_effect=RuntimeError):
                self.assertEqual(main([str(manifest),folder,"--health"]),1)
            self.assertEqual((root/"combined.m3u").read_text(),sample)

    def test_playback_report(self):
        from pathlib import Path
        import json
        sample = "#EXTM3U\n#EXTINF:-1,Example\nhttps://example.invalid/channel\n"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            manifest = root / "sources.txt"
            manifest.write_text("m3u,https://example.invalid/list.m3u\n")
            with patch("unified_engine.fetch_m3u", return_value=sample), patch("run_enhanced.check_playlist", return_value=[{"stream_id":"test","status":"unverified"}]):
                self.assertEqual(main([str(manifest),folder,"--playback-limit","1"]),1)
            self.assertEqual(json.loads((root/"playback_health.json").read_text())[0]["status"],"unverified")
            self.assertEqual((root/"combined.m3u").read_text(),sample)

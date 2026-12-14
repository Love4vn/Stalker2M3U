"""Decode a public HLS test stream through the enhanced playlist runner."""
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch
from run_enhanced import main
from m3u_provider import fetch_m3u
from playback_health import check_playlist

# Apple's public BipBop HLS test example.
STREAM = "https://devstreaming-cdn.apple.com/videos/streaming/examples/bipbop_16x9/bipbop_16x9_variant.m3u8"

def run():
    sample = "#EXTM3U\n#EXTINF:-1,Public HLS test\n" + STREAM + "\n"
    # Controlled playlist response; the media request itself is real.
    class Response:
        status_code = 200
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def iter_content(self, size): yield sample.encode()
    class Session:
        def get(self, *args, **kwargs): return Response()
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        manifest = root / "sources.txt"
        manifest.write_text("m3u,https://example.invalid/test.m3u\n")
        with patch("unified_engine.fetch_m3u", side_effect=lambda url: fetch_m3u(url, Session())):
            if main([str(manifest), str(root / "output")]):
                raise RuntimeError("Playlist generation failed")
        playlist = (root / "output" / "combined.m3u").read_text()
        url = next(line for line in playlist.splitlines() if line.startswith("https://"))
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", url, "-map", "0:v:0", "-frames:v", "30", "-f", "null", "-"], check=True, timeout=90)
        if [row["status"] for row in check_playlist(playlist, 1)] != ["decoded"]:
            raise RuntimeError("Playback health checker did not verify public test video")
        print("Public HLS video and playback health checker verified.")

if __name__ == "__main__":
    run()

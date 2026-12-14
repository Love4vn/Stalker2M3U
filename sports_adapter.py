"""Run existing sports matching scripts against an approved local playlist."""
import subprocess
import sys
import tempfile
from pathlib import Path
from m3u_provider import parse_m3u
from unified_engine import write_private

SCRIPTS = {
    "football": ("Football_match_live.py", "Football_match_live.m3u"),
    "schedule": ("footonsat_schedule_live_optimized.py", "live_schedule_Optimize.m3u"),
}

def run_sports(kind, playlist, output, runner=None):
    script, filename = SCRIPTS[kind]
    script_path = Path(__file__).resolve().parent / script
    runner = runner or subprocess.run
    data = parse_m3u(Path(playlist).read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        write_private(root / "input.m3u", data)
        write_private(root / "M3U_list.txt", "input.m3u\n")
        result = runner([sys.executable, str(script_path)], cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600, check=False)
        if result.returncode != 0 or not (root / filename).is_file():
            raise RuntimeError("Sports matching did not produce a playlist")
        normalized = parse_m3u((root / filename).read_text(encoding="utf-8"))
        write_private(output, normalized)

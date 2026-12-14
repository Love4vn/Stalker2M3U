"""Sample approved streams for actual video decoding; never log stream URLs."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from urllib.parse import urlsplit
from unified_engine import write_private

def check_playlist(text, limit=5, runner=None):
    runner = runner or subprocess.run
    results = []
    seen = set()
    for line in text.splitlines():
        url = line.strip()
        if not url.startswith(("https://", "http://")) or url in seen:
            continue
        seen.add(url)
        if len(results) >= limit:
            break
        key = hashlib.sha256(url.encode()).hexdigest()
        try:
            result = runner(["ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist", "http,https,tcp,tls,crypto", "-rw_timeout", "8000000", "-i", url, "-map", "0:v:0", "-frames:v", "1", "-progress", "pipe:1", "-f", "null", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=20, text=True)
            frames = [int(row.split("=",1)[1]) for row in result.stdout.splitlines() if row.startswith("frame=")]
            status = "decoded" if result.returncode == 0 and max(frames, default=0) >= 1 else "unverified"
        except (OSError, subprocess.TimeoutExpired, ValueError):
            status = "unverified"
        results.append({"stream_id":key,"status":status})
    return results

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("playlist")
    parser.add_argument("report")
    parser.add_argument("--limit", type=int, choices=range(1,21), default=5)
    args = parser.parse_args()
    results = check_playlist(Path(args.playlist).read_text(), args.limit)
    write_private(args.report, json.dumps(results, indent=2)+"\n")
    print(f"Sampled {len(results)}; decoded {sum(r['status']=='decoded' for r in results)}")
    return int(not results or any(r["status"]!="decoded" for r in results))

if __name__ == "__main__":
    raise SystemExit(main())

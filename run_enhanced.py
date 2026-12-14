"""Run the enhanced engine once against an approved manifest."""
import argparse
from pathlib import Path
from engine_cli import main as engine
from refresh_candidates import refresh
from playback_health import check_playlist
from unified_engine import write_private
import json

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest")
    parser.add_argument("output_directory")
    parser.add_argument("--sports", action="store_true")
    parser.add_argument("--directories", help="Approved public directory list for review-only refresh")
    parser.add_argument("--health", action="store_true")
    parser.add_argument("--cache", action="store_true")
    parser.add_argument("--playback-limit", type=int, choices=range(1,21))
    args = parser.parse_args(argv)
    root = Path(args.output_directory)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    playlist = root / "combined.m3u"
    refresh_failed = False
    if args.directories:
        try:
            directories = [line.strip() for line in Path(args.directories).read_text().splitlines() if line.strip() and not line.lstrip().startswith("#")]
            count, failures = refresh(directories, root / "inventory.json")
            refresh_failed = bool(failures)
            print(f"Review candidates: {count}; directory failures: {failures}")
        except Exception:
            refresh_failed = True
            print("Candidate refresh failed; continuing approved build")
    command = ["build", args.manifest, str(playlist)]
    if args.health:
        command.extend(["--health", str(root / "health.json")])
    if args.cache:
        command.extend(["--cache-dir", str(root / "private_cache")])
    status = engine(command)
    if status:
        return status
    if args.playback_limit:
        try:
            results = check_playlist(playlist.read_text(), args.playback_limit)
            write_private(root / "playback_health.json", json.dumps(results, indent=2)+"\n")
            if not results or any(row["status"] != "decoded" for row in results):
                refresh_failed = True
        except Exception:
            refresh_failed = True
            print("Playback verification failed")
    if args.sports:
        for kind in ("football", "schedule"):
            try:
                if engine(["sports", kind, str(playlist), str(root / (kind + ".m3u"))]):
                    refresh_failed = True
                    print(f"Sports stage failed: {kind}")
            except Exception:
                refresh_failed = True
                print(f"Sports stage failed: {kind}")
    return int(refresh_failed)

if __name__ == "__main__":
    raise SystemExit(main())

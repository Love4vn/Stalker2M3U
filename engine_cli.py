"""Command-line entry point for the enhanced engine."""
import argparse
import json
from pathlib import Path
from source_discovery import discover
from source_sync import sync_manifest
from source_parser import parse_sources
from unified_engine import build_playlist, write_private
from sports_adapter import run_sports
from source_health import record_health

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("discover", help="Collect review-only candidates")
    scan.add_argument("directory")
    scan.add_argument("report")
    sync = commands.add_parser("sync", help="Activate an explicitly approved manifest")
    sync.add_argument("candidate")
    sync.add_argument("manifest")
    build = commands.add_parser("build", help="Build private playlist from approved sources")
    build.add_argument("manifest")
    build.add_argument("output")
    build.add_argument("--health")
    build.add_argument("--cache-dir")
    sports = commands.add_parser("sports", help="Run existing sports matching")
    sports.add_argument("kind", choices=["football", "schedule"])
    sports.add_argument("playlist")
    sports.add_argument("output")
    args = parser.parse_args(argv)
    if args.command == "discover":
        candidates = discover(args.directory)
        write_private(args.report, json.dumps(candidates, indent=2) + "\n")
        print(f"Candidates requiring review: {len(candidates)}")
    elif args.command == "sync":
        print(f"Approved sources: {sync_manifest(args.candidate, args.manifest)}")
    elif args.command == "sports":
        run_sports(args.kind, args.playlist, args.output)
    else:
        sources = parse_sources(Path(args.manifest).read_text(encoding="utf-8"))
        playlist, report = build_playlist(sources, cache_dir=args.cache_dir) if args.cache_dir else build_playlist(sources)
        health_failed = False
        if args.health:
            try:
                record_health(args.health, sources, report)
            except Exception:
                health_failed = True
                print("Health report update failed")
        for index, kind, status in report:
            print(f"Source {index} ({kind}): {status}")
        if playlist is None:
            return 1
        write_private(args.output, playlist)
        return int(health_failed)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

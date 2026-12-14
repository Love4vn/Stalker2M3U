"""Run the enhanced engine once against an approved manifest."""
import argparse
from pathlib import Path
from engine_cli import main as engine

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest")
    parser.add_argument("output_directory")
    parser.add_argument("--sports", action="store_true")
    args = parser.parse_args(argv)
    root = Path(args.output_directory)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    playlist = root / "combined.m3u"
    status = engine(["build", args.manifest, str(playlist)])
    if status:
        return status
    if args.sports:
        for kind in ("football", "schedule"):
            engine(["sports", kind, str(playlist), str(root / (kind + ".m3u"))])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

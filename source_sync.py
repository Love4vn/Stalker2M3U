"""Validate and atomically replace an explicitly approved local manifest."""
import argparse
import os
from pathlib import Path
import tempfile
from source_parser import parse_sources

MAX_BYTES = 1024 * 1024

def sync_manifest(candidate, destination):
    candidate, destination = Path(candidate), Path(destination)
    with candidate.open("rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Manifest exceeds size limit")
    sources = parse_sources(data.decode("utf-8-sig"))
    if not sources:
        raise ValueError("Empty manifest; previous configuration retained")
    normalized = "".join(",".join([s.kind, s.url] + ([s.credential_ref] if s.credential_ref else [])) + "\n" for s in sources)
    fd, temporary = tempfile.mkstemp(prefix=".source-sync-", dir=destination.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(normalized)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, destination)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return len(sources)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate")
    parser.add_argument("destination")
    args = parser.parse_args()
    print(f"Approved sources synchronized: {sync_manifest(args.candidate, args.destination)}")

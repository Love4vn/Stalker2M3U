"""Process an approved source manifest into a private local playlist."""
import argparse
import os
import hashlib
import json
from pathlib import Path
import tempfile
from source_parser import parse_sources
from stalker_adapter import export_stalker
from xtream_provider import export_playlist
from m3u_provider import fetch_m3u, parse_m3u

def build_playlist(sources, env=None, stalker_adapter=None, cache_dir=None):
    env = os.environ if env is None else env
    parts = ["#EXTM3U"]
    report = []
    if cache_dir is not None:
        cache_dir = Path(cache_dir)
        cache_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    for index, source in enumerate(sources, 1):
        cache = None
        if cache_dir is not None:
            key = hashlib.sha256(json.dumps([source.kind, source.url, source.credential_ref]).encode()).hexdigest()
            cache = cache_dir / (key + ".m3u")
        try:
            if source.kind == "m3u":
                result = fetch_m3u(source.url)
            elif source.kind == "xtream":
                prefix = source.credential_ref
                result = export_playlist(source.url, env.get(prefix + "_USERNAME", ""), env.get(prefix + "_PASSWORD", ""))
            elif source.kind == "stalker":
                result = stalker_adapter(source) if stalker_adapter is not None else export_stalker(source, env)
            else:
                raise ValueError("Adapter unavailable")
            normalized = parse_m3u(result)
            if cache is not None:
                write_private(cache, normalized)
            parts.extend(normalized.splitlines()[1:])
            report.append((index, source.kind, "success"))
        except Exception:
            if cache is not None and cache.exists():
                try:
                    normalized = parse_m3u(cache.read_text(encoding="utf-8"))
                    parts.extend(normalized.splitlines()[1:])
                    report.append((index, source.kind, "cached"))
                    continue
                except Exception:
                    pass
            report.append((index, source.kind, "failed"))
    # Fail closed: never replace a complete output with a partial playlist.
    if not report or any(row[2] not in ("success", "cached") for row in report):
        return None, report
    return parse_m3u("\n".join(parts)), report

def write_private(path, playlist):
    path = Path(path)
    fd, temporary = tempfile.mkstemp(prefix=".playlist-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(playlist)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest")
    parser.add_argument("output")
    args = parser.parse_args()
    playlist, report = build_playlist(parse_sources(Path(args.manifest).read_text(encoding="utf-8")))
    for index, kind, status in report:
        print(f"Source {index} ({kind}): {status}")
    if playlist is None:
        raise SystemExit("Source failure; previous output retained")
    write_private(args.output, playlist)

if __name__ == "__main__":
    main()

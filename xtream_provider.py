"""Export live channels from an explicitly configured, authorized Xtream account."""
import argparse
import os
from pathlib import Path
from urllib.parse import urlsplit, quote
import requests

def export_playlist(base, username, password, session=None):
    base = base.rstrip("/")
    parsed = urlsplit(base)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("An HTTPS provider base URL is required")
    if not username or not password:
        raise ValueError("Provider credentials are required")
    client = session or requests.Session()
    def fetch(action):
        try:
            response = client.get(base + "/player_api.php", params={"username": username, "password": password, "action": action}, timeout=20, allow_redirects=False)
            if response.status_code != 200:
                raise RuntimeError("Provider request failed")
            data = response.json()
        except (requests.RequestException, ValueError):
            raise RuntimeError("Provider request failed") from None
        if not isinstance(data, list):
            raise RuntimeError("Unexpected provider response")
        return data
    def clean(value):
        return str(value or "").replace("\r", " ").replace("\n", " ").replace('"', "'")
    categories = {str(c.get("category_id")): clean(c.get("category_name")) for c in fetch("get_live_categories") if isinstance(c, dict)}
    lines = ["#EXTM3U"]
    seen = set()
    for item in fetch("get_live_streams"):
        if not isinstance(item, dict):
            continue
        sid = str(item.get("stream_id", ""))
        if not sid.isascii() or not sid.isdigit() or sid in seen:
            continue
        seen.add(sid)
        group = categories.get(str(item.get("category_id")), "Live")
        name = clean(item.get("name")) or sid
        lines.append(f'#EXTINF:-1 group-title="{group}",{name}')
        lines.append(f'{base}/live/{quote(username, safe="")}/{quote(password, safe="")}/{sid}.ts')
    if not seen:
        raise RuntimeError("No live channels returned")
    return "\n".join(lines) + "\n"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="New private local output file")
    args = parser.parse_args()
    playlist = export_playlist(os.environ.get("XTREAM_URL", ""), os.environ.get("XTREAM_USERNAME", ""), os.environ.get("XTREAM_PASSWORD", ""))
    # Never overwrite or publish an existing playlist.
    fd = os.open(Path(args.output), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(playlist)

if __name__ == "__main__":
    main()

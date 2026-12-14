"""Read an explicitly authorized HTTPS M3U source without probing streams."""
from urllib.parse import urlsplit
import requests

MAX_BYTES = 8 * 1024 * 1024

def parse_m3u(text):
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or not lines[0].strip().startswith("#EXTM3U"):
        raise ValueError("Missing M3U header")
    output = ["#EXTM3U"]
    pending = None
    options = []
    seen = set()
    for raw in lines[1:]:
        line = raw.strip()
        if line.startswith("#EXTINF:"):
            pending = line
            options = []
        elif pending and line.startswith(("#EXTVLCOPT:", "#KODIPROP:", "#EXTHTTP:")):
            options.append(line)
        elif line and not line.startswith("#"):
            if pending:
                try:
                    url = urlsplit(line)
                    valid = url.scheme in ("http", "https") and bool(url.hostname)
                except ValueError:
                    valid = False
                if valid and line not in seen:
                    output.extend([pending, *options, line])
                    seen.add(line)
            pending = None
            options = []
    if not seen:
        raise ValueError("No supported channel entries")
    return "\n".join(output) + "\n"

def fetch_m3u(url, session=None):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Explicit HTTPS playlist URL required")
    client = session or requests
    try:
        with client.get(url, timeout=(5, 20), stream=True, allow_redirects=False) as response:
            if response.status_code != 200:
                raise RuntimeError("Playlist request failed")
            data = bytearray()
            for chunk in response.iter_content(65536):
                data.extend(chunk)
                if len(data) > MAX_BYTES:
                    raise ValueError("Playlist exceeds size limit")
    except requests.RequestException:
        raise RuntimeError("Playlist request failed") from None
    return parse_m3u(data.decode("utf-8-sig"))

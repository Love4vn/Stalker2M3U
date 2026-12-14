"""Recognize legacy playlist references without importing embedded credentials."""
from pathlib import Path
from urllib.parse import urlsplit

def parse_legacy(text):
    local, remote, skipped = [], [], 0
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.lower().endswith(".m3u") and Path(line).name == line and ":" not in line and "\\" not in line:
            if line not in local:
                local.append(line)
            continue
        try:
            url = urlsplit(line)
            valid = (url.scheme == "https" and bool(url.hostname)
                     and not any(c.isspace() for c in line)
                     and not url.username and not url.password
                     and not url.query and not url.fragment
                     and url.path.lower().endswith((".m3u", ".m3u8")))
        except ValueError:
            valid = False
        if valid:
            if line not in remote:
                remote.append(line)
        else:
            skipped += 1
    return {"local": local, "remote": remote, "skipped": skipped}

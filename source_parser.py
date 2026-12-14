"""Parse a local manifest of explicitly authorized sources without network access."""
from dataclasses import dataclass
import re
from urllib.parse import urlsplit

@dataclass(frozen=True)
class Source:
    kind: str
    url: str
    credential_ref: str = ""

def parse_sources(text):
    """Format: kind,HTTPS URL[,environment credential prefix]."""
    sources = []
    seen = set()
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = [part.strip() for part in line.split(",")]
        if len(fields) not in (2, 3):
            raise ValueError(f"Invalid source at line {number}")
        kind, url = fields[:2]
        ref = fields[2] if len(fields) == 3 else ""
        parsed = urlsplit(url)
        if kind not in ("stalker", "xtream", "m3u"):
            raise ValueError(f"Unknown source type at line {number}")
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError(f"Invalid HTTPS source at line {number}")
        if kind != "m3u" and not ref:
            raise ValueError(f"Missing credential reference at line {number}")
        if ref and not re.fullmatch(r"[A-Z][A-Z0-9_]*", ref):
            raise ValueError(f"Invalid credential reference at line {number}")
        source = Source(kind, url, ref)
        if source not in seen:
            seen.add(source)
            sources.append(source)
    return sources

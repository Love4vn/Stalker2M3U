"""Extract review-only playlist candidates from explicitly approved public HTML directories."""
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
import requests

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)

def safe_url(url):
    try:
        p = urlsplit(url)
        return p.scheme == "https" and bool(p.hostname) and not p.username and not p.password and not p.query and not p.fragment and not any(c.isspace() for c in url)
    except ValueError:
        return False

def extract_candidates(html, directory):
    if not safe_url(directory):
        raise ValueError("Approved HTTPS directory required")
    parser = Links()
    parser.feed(html)
    candidates = {}
    for href in parser.links:
        url = urljoin(directory, href)
        if safe_url(url) and urlsplit(url).netloc == urlsplit(directory).netloc and urlsplit(url).path.lower().endswith((".m3u", ".m3u8")):
            candidates[url] = {"url": url, "directory": directory, "status": "review_required"}
    return list(candidates.values())

def discover(directory, session=None):
    if not safe_url(directory):
        raise ValueError("Approved HTTPS directory required")
    client = session or requests
    try:
        with client.get(directory, timeout=(5, 15), stream=True, allow_redirects=False) as response:
            if response.status_code != 200:
                raise RuntimeError("Directory request failed")
            data = bytearray()
            for chunk in response.iter_content(65536):
                data.extend(chunk)
                if len(data) > 1024 * 1024:
                    raise ValueError("Directory exceeds size limit")
    except requests.RequestException:
        raise RuntimeError("Directory request failed") from None
    return extract_candidates(data.decode("utf-8", errors="replace"), directory)

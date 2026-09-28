import sys
sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace")

import re
from html.parser import HTMLParser
from urllib.parse import urljoin
from urllib.request import Request, urlopen

page_url = "https://sgsep.com.au/maps/2025/bccm-directory/geolocator/"

class Scripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = []

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            source = dict(attrs).get("src")
            if source:
                self.sources.append(source)

def fetch(url, limit):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=35) as response:
        body = response.read(limit)
        return response.status, body

status, page_bytes = fetch(page_url, 2_000_000)
parser = Scripts()
parser.feed(page_bytes.decode("utf-8", errors="replace"))

scripts = [
    urljoin(page_url, source)
    for source in parser.sources
    if source.startswith(("http://", "https://", "/"))
]

print(f"PAGE HTTP: {status}")
print(f"EXTERNAL SCRIPT FILES: {len(scripts)}")

if not scripts:
    raise ValueError("No external application script found")

script_url = scripts[0]
script_status, script_bytes = fetch(script_url, 15_000_000)
script = script_bytes.decode("utf-8", errors="replace")

print(f"SCRIPT HTTP: {script_status}")
print(f"SCRIPT URL: {script_url}")
print(f"SCRIPT BYTES READ: {len(script_bytes)}")

patterns = {
    "spreadsheet_or_data_file": r'[^"\'\s]{4,180}\.(?:csv|xlsx|geojson|parquet)(?:\?[^"\'\s]*)?',
    "data_url": r'https?://[^"\'\s]{5,180}(?:\.json|/api/|FeatureServer)[^"\'\s]{0,100}',
}

for label, pattern in patterns.items():
    matches = list(dict.fromkeys(re.findall(pattern, script, flags=re.I)))
    print(f"\n{label.upper()} MATCHES: {len(matches)}")
    for match in matches[:12]:
        print(f"  {match[:230]}")

for term in ("bccm", "download", "export", "sector", "state", "methodology"):
    positions = [match.start() for match in re.finditer(term, script, flags=re.I)]
    print(f"\nTERM {term.upper()}: {len(positions)} occurrence(s)")
    for position in positions[:3]:
        snippet = script[max(0, position - 55):position + 100]
        print(f"  {snippet[:155]!r}")

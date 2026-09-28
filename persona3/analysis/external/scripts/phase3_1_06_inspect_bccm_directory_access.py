import sys
sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace")

from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

pages = {
    "BCCM directory description":
        "https://bccm.coop/about-co-ops-mutuals/coop-directory/",
    "SGS interactive directory":
        "https://sgsep.com.au/maps/2025/bccm-directory/geolocator/",
}

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.in_title = False
        self.links = []
        self.scripts = []
        self.iframes = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.in_title = True
        elif tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        elif tag == "script" and attrs.get("src"):
            self.scripts.append(attrs["src"])
        elif tag == "iframe" and attrs.get("src"):
            self.iframes.append(attrs["src"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data

for label, url in pages.items():
    print(f"\nPAGE: {label}")
    print(f"URL: {url}")
    try:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=25) as response:
            content_type = response.headers.get("Content-Type", "")
            raw = response.read(2_000_000)
            print(f"HTTP: {response.status}")
            print(f"CONTENT TYPE: {content_type}")
            print(f"BYTES READ: {len(raw)}")

        html = raw.decode("utf-8", errors="replace")
        parser = PageParser()
        parser.feed(html)
        print(f"TITLE: {parser.title.strip()!r}")

        terms = ("download", "export", ".csv", ".xlsx", ".geojson", ".json")
        matching_links = [
            urljoin(url, link)
            for link in parser.links
            if any(term in link.lower() for term in terms)
        ]
        print(f"DATA/DOWNLOAD LINKS IN PAGE: {len(matching_links)}")
        for link in matching_links[:8]:
            print(f"  {link}")

        print(f"IFRAMES: {len(parser.iframes)}")
        for link in parser.iframes[:5]:
            print(f"  {urljoin(url, link)}")

        print(f"SCRIPT FILES: {len(parser.scripts)}")
        for link in parser.scripts[:6]:
            print(f"  {urljoin(url, link)}")

        for term in ("sector", "location", "download", "export", "methodology"):
            print(f"HTML TERM {term.upper()}: {html.lower().count(term)}")
    except Exception as exc:
        print(f"ACCESS ERROR: {type(exc).__name__}: {exc}")

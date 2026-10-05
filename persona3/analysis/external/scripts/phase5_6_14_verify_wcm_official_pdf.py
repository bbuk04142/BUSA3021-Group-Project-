import hashlib
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
import pymupdf

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]

publication_url = (
    "https://monitor.coop/en/media/library/"
    "research-and-reviews-world-cooperative-monitor/"
    "world-cooperative-monitor-2025-edition"
)
pdf_url = "https://monitor.coop/sites/default/files/2025-11/wcm_2025_final.pdf"
original = repo / "persona3/WCM/raw/wcm_2025_final.pdf"
verification_folder = external / "raw_official_reference_check"
download = verification_folder / "wcm_2025_official_reference.pdf"

request = Request(pdf_url, headers={"User-Agent": "Mozilla/5.0"})
with urlopen(request, timeout=60) as response:
    status = response.status
    final_url = response.geturl()
    content_type = response.headers.get("Content-Type", "")
    data = response.read(20 * 1024 * 1024 + 1)

if status != 200:
    raise ValueError(f"Unexpected HTTP status: {status}")
if len(data) > 20 * 1024 * 1024:
    raise ValueError("Download exceeds the 20 MiB verification limit")
if not data.startswith(b"%PDF-"):
    raise ValueError("Response is not a PDF")

original_bytes = original.read_bytes()
original_hash = hashlib.sha256(original_bytes).hexdigest()
official_hash = hashlib.sha256(data).hexdigest()

with pymupdf.open(stream=data, filetype="pdf") as document:
    official_pages = len(document)
with pymupdf.open(original) as document:
    original_pages = len(document)

verification_folder.mkdir(parents=True, exist_ok=True)
download.write_bytes(data)

print(f"CHECKED_AT_UTC: {datetime.now(timezone.utc).isoformat()}")
print(f"OFFICIAL PUBLICATION PAGE: {publication_url}")
print(f"REQUESTED PDF URL: {pdf_url}")
print(f"RESOLVED PDF URL: {final_url}")
print(f"HTTP STATUS: {status}")
print(f"CONTENT TYPE: {content_type}")
print(f"ORIGINAL FILE: {original.relative_to(repo).as_posix()}")
print(f"VERIFICATION COPY: {download.relative_to(repo).as_posix()}")
print(f"ORIGINAL BYTES: {len(original_bytes):,}")
print(f"OFFICIAL BYTES: {len(data):,}")
print(f"ORIGINAL PAGES: {original_pages}")
print(f"OFFICIAL PAGES: {official_pages}")
print(f"ORIGINAL SHA256: {original_hash}")
print(f"OFFICIAL SHA256: {official_hash}")
print(f"BYTE_IDENTICAL: {original_hash == official_hash}")

if original_hash != official_hash:
    raise ValueError(
        "Official and existing PDFs differ. Review the difference before "
        "claiming exact-file provenance. The existing PDF was not changed."
    )

print("PROVENANCE STATUS: OFFICIAL_PDF_BYTE_MATCH")
print(
    "BOUNDARY: The match establishes exact-file provenance. "
    "It does not independently validate every extracted observation "
    "or extend WCM coverage to CME workforce shortages."
)
print("PACKAGE STATUS: IN_PREPARATION")

import re
from pathlib import Path
from openpyxl import load_workbook

repo = Path(__file__).resolve().parents[4]
persona = repo / "persona3"
url_pattern = re.compile(r'https?://[^\s<>"`]+')

print("PERSONA 3 EXCEL FILE INVENTORY")
workbooks = sorted(
    path for path in persona.rglob("*")
    if path.is_file()
    and path.suffix.lower() in {".xlsx", ".xlsm", ".xls"}
    and not path.name.startswith("~$")
)

for path in workbooks:
    print(f"  {path.relative_to(repo).as_posix()}")

print("\nPOSSIBLE TEAM INTEGRATED WORKBOOKS")
candidates = [
    path for path in workbooks
    if "integrat" in path.name.lower()
    or ("nme" in path.name.lower() and "wcm" in path.name.lower())
]
print(f"CANDIDATES: {len(candidates)}")

for path in candidates:
    print(f"\nFILE: {path.relative_to(repo).as_posix()}")
    if path.suffix.lower() == ".xls":
        print("  Legacy XLS: sheet inspection not performed")
        continue
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        print(f"  SHEETS: {' | '.join(workbook.sheetnames)}")
    finally:
        workbook.close()

print("\nWCM PDF FILES")
pdfs = sorted(
    path for path in persona.rglob("*.pdf")
    if any(term in path.name.lower() for term in (
        "wcm", "cooperative", "co-operative", "monitor"
    ))
)
for path in pdfs:
    print(
        f"  {path.relative_to(repo).as_posix()} "
        f"| bytes={path.stat().st_size:,}"
    )
print(f"WCM PDF CANDIDATES: {len(pdfs)}")

print("\nWCM URL RECORDS")
roots = [
    persona / "WCM",
    persona / "analysis/WCM_internal",
]
hits = 0
urls_found = set()

for root in roots:
    if not root.is_dir():
        print(f"  FOLDER NOT FOUND: {root.relative_to(repo).as_posix()}")
        continue

    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {
            ".py", ".md", ".txt", ".csv", ".json"
        }:
            continue

        text = path.read_text(encoding="utf-8-sig", errors="replace")
        urls = {
            url.rstrip(".,;)]}")
            for url in url_pattern.findall(text)
        }
        if not urls:
            continue

        hits += 1
        print(f"\nFILE: {path.relative_to(repo).as_posix()}")
        for url in sorted(urls):
            print(f"  URL: {url}")
            urls_found.add(url)

print("\nSUMMARY")
print(f"PERSONA EXCEL FILES: {len(workbooks)}")
print(f"INTEGRATED WORKBOOK CANDIDATES: {len(candidates)}")
print(f"WCM PDF CANDIDATES: {len(pdfs)}")
print(f"WCM TEXT FILES CONTAINING URLS: {hits}")
print(f"UNIQUE WCM-AREA URLS: {len(urls_found)}")
print(
    "BOUNDARY: This is a local file and recorded-reference inventory. "
    "No candidate filename or URL is treated as confirmed provenance "
    "without reviewing its contents. No web requests or data edits were made."
)
print("PACKAGE STATUS: IN_PREPARATION")

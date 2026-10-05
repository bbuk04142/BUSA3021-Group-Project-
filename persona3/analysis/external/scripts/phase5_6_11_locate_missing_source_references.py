import re
from pathlib import Path
from openpyxl import load_workbook

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]

url_pattern = re.compile(r'https?://[^\s<>"`]+')
terms = (
    "occupation shortage driver",
    "occupation-shortage-driver",
    "2025_osd",
    "correspondence",
    "concordance",
    "wcm_2025",
    "world cooperative monitor",
    "euricse",
    "monitor.coop",
)

found_urls = set()
text_hits = 0

print("EXISTING TEXT RECORDS: TARGETED SOURCE REFERENCES")

roots = [
    external / "scripts",
    external / "logs",
    repo / "persona3/analysis/WCM_internal",
    repo / "persona3/WCM",
]

seen = set()
for root in roots:
    if not root.is_dir():
        print(f"  FOLDER NOT FOUND: {root.relative_to(repo).as_posix()}")
        continue

    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".py", ".md", ".txt"}:
            continue
        if path == Path(__file__).resolve() or path in seen:
            continue
        seen.add(path)

        text = path.read_text(encoding="utf-8-sig", errors="replace")
        lines = text.splitlines()
        matching = [
            i for i, line in enumerate(lines)
            if any(term in line.lower() for term in terms)
        ]
        if not matching:
            continue

        # Report source URLs in files that mention the target sources.
        urls = {
            value.rstrip(".,;)]}")
            for value in url_pattern.findall(text)
        }
        if urls:
            text_hits += 1
            print(f"\nFILE: {path.relative_to(repo).as_posix()}")
            for url in sorted(urls):
                print(f"  URL: {url}")
                found_urls.add(url)

            for i in matching[:4]:
                print(f"  L{i + 1}: {lines[i][:350]}")

print("\nTEAM WORKBOOK SOURCE-SHEET REFERENCES")

workbook_names = {
    "NME_Persona3_Internal_Analysis.xlsx",
    "Persona3_External_Workforce_Evidence.xlsx",
    "Persona3_NME_WCM_Integrated_Evidence_Master.xlsx",
}
workbooks = sorted(
    path for path in (repo / "persona3").rglob("*.xlsx")
    if path.name in workbook_names and not path.name.startswith("~$")
)

print(f"TEAM WORKBOOKS FOUND: {len(workbooks)}")

for path in workbooks:
    print(f"\nWORKBOOK: {path.relative_to(repo).as_posix()}")
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        selected = [
            name for name in workbook.sheetnames
            if any(word in name.lower() for word in (
                "source", "reference", "mapping", "crosswalk", "readme"
            ))
        ]
        print(f"  REFERENCE SHEETS: {selected}")

        for name in selected:
            sheet = workbook[name]
            matches = 0
            for row_number, row in enumerate(sheet.iter_rows(values_only=True), 1):
                values = [str(value) for value in row if value is not None]
                text = " | ".join(values)
                urls = {
                    value.rstrip(".,;)]}")
                    for value in url_pattern.findall(text)
                }
                relevant = any(term in text.lower() for term in terms)
                if not urls and not relevant:
                    continue
                matches += 1
                print(f"  {name} R{row_number}: {text[:1400]}")
                found_urls.update(urls)
            print(f"  {name}: matching reference rows={matches}")
    finally:
        workbook.close()

print("\nCOLLECTED URLS FROM TARGETED RECORDS")
for url in sorted(found_urls):
    print(f"  {url}")

print(f"\nTEXT FILES WITH TARGET TERMS AND URLS: {text_hits}")
print(f"UNIQUE COLLECTED URLS: {len(found_urls)}")
print(
    "BOUNDARY: These are existing recorded references, not newly verified "
    "web sources. A URL in a script or workbook is a provenance candidate; "
    "its association with the retained measure must be checked before "
    "inclusion in the final source index."
)
print("PACKAGE STATUS: IN_PREPARATION")

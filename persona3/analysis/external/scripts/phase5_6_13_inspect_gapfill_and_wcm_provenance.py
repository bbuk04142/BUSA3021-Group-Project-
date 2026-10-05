import re
from pathlib import Path
import fitz
from openpyxl import load_workbook

repo = Path(__file__).resolve().parents[4]
workbook_path = repo / (
    "persona3/analysis/external/raw_classmate_provided/"
    "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
)
pdf_path = repo / "persona3/WCM/raw/wcm_2025_final.pdf"

url_pattern = re.compile(r'https?://[^\s<>"`]+')

def urls_from(text):
    return {
        value.rstrip(".,;)]}")
        for value in url_pattern.findall(str(text))
    }

print("TEAM GAP-CLOSING WORKBOOK")
print(f"FILE: {workbook_path.relative_to(repo).as_posix()}")

workbook = load_workbook(workbook_path, read_only=True, data_only=True)
try:
    print(f"SHEETS: {' | '.join(workbook.sheetnames)}")
    selected = [
        name for name in workbook.sheetnames
        if any(term in name.lower() for term in (
            "source", "reference", "readme", "mapping", "gap", "note"
        ))
    ]
    print(f"REFERENCE/CONTEXT SHEETS SELECTED: {selected}")

    for name in selected:
        print(f"\nSHEET: {name}")
        displayed = 0
        for row_number, row in enumerate(
            workbook[name].iter_rows(values_only=True), 1
        ):
            cells = [
                f"C{column}={value}"
                for column, value in enumerate(row, 1)
                if value is not None
            ]
            if not cells:
                continue
            print(f"  R{row_number}: {' | '.join(cells)}")
            displayed += 1
            if displayed >= 40:
                print("  DISPLAY LIMIT: 40 nonempty rows")
                break
finally:
    workbook.close()

print("\nWCM PDF PUBLICATION INFORMATION")
print(f"FILE: {pdf_path.relative_to(repo).as_posix()}")

with fitz.open(pdf_path) as document:
    print(f"PAGES: {len(document)}")
    print(f"METADATA: {document.metadata}")

    for page_index in range(min(6, len(document))):
        page = document[page_index]
        print(f"\nPDF PAGE: {page_index + 1}")
        print(page.get_text().strip()[:7000])

    print("\nWCM PDF URL AND LINK INVENTORY")
    found = {}
    for page_index, page in enumerate(document):
        urls = urls_from(page.get_text())
        for link in page.get_links():
            uri = link.get("uri")
            if uri and uri.startswith(("http://", "https://")):
                urls.add(uri)
        for url in urls:
            found.setdefault(url, set()).add(page_index + 1)

    for url, pages in sorted(found.items()):
        print(f"  URL: {url} | PDF_pages={sorted(pages)}")
    print(f"UNIQUE PDF URLS: {len(found)}")

print(
    "\nBOUNDARY: Workbook references and PDF links are recorded provenance "
    "candidates. A publisher homepage is not automatically the exact report "
    "download URL. This step makes no web requests or source-data edits."
)
print("PACKAGE STATUS: IN_PREPARATION")

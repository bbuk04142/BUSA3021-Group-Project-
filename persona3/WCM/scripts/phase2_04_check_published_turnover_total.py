from pathlib import Path
import pdfplumber

pdf_path = Path("persona3/WCM/raw/wcm_2025_final.pdf")

search_terms = [
    "2,788.66",
    "2788.66",
    "2 788.66",
]

print("=" * 88)
print("WCM PHASE 2 - STEP 04 - CHECK PUBLISHED TURNOVER TOTAL")
print("=" * 88)

print("\n[1] SOURCE CHECK")

if not pdf_path.exists():
    print("RESULT: FAIL")
    print(f"File not found: {pdf_path}")
    raise SystemExit(1)

print("RESULT: PASS")
print(f"Source: {pdf_path}")

print("\n[2] SEARCH PDF TEXT")

matches = []

with pdfplumber.open(pdf_path) as pdf:
    print(f"Pages: {len(pdf.pages)}")

    for page_number, page in enumerate(pdf.pages, start=1):
        text = page.extract_text() or ""

        for term in search_terms:
            if term in text:
                matches.append((page_number, term, text))

print(f"Matches found: {len(matches)}")

if not matches:
    print("RESULT: NO EXACT MATCH")
else:
    print("RESULT: EXACT MATCH FOUND")

    for page_number, term, text in matches:
        print("\n" + "=" * 88)
        print(f"PDF PAGE {page_number}")
        print(f"MATCHED TERM: {term!r}")
        print("=" * 88)

        lines = text.splitlines()

        matching_indexes = [
            index
            for index, line in enumerate(lines)
            if term in line
        ]

        for index in matching_indexes:
            start = max(0, index - 3)
            end = min(len(lines), index + 4)

            print("\nContext:")
            for line in lines[start:end]:
                print(line)

print("\n" + "=" * 88)
print("PHASE 2 - STEP 04 DIAGNOSTIC COMPLETE")
print("=" * 88)
print("No extraction data or CSV was modified.")

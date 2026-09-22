from pathlib import Path
import pdfplumber

pdf_path = Path("persona3/WCM/raw/wcm_2025_final.pdf")

search_terms = [
    "2,788.66",
    "2788.66",
    "total turnover",
    "overall total",
    "top 300 total",
    "sum of",
]

print("=" * 88)
print("WCM PHASE 2 - STEP 09 - CHECK TURNOVER TOTAL CONTEXT")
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
        lines = text.splitlines()

        for line_index, line in enumerate(lines):
            line_lower = line.lower()

            matched_terms = [
                term
                for term in search_terms
                if term in line_lower
            ]

            if matched_terms:
                start = max(0, line_index - 2)
                end = min(len(lines), line_index + 3)

                context = lines[start:end]

                matches.append(
                    {
                        "page": page_number,
                        "terms": matched_terms,
                        "context": context,
                    }
                )

print(f"Matches found: {len(matches)}")

if not matches:
    print("RESULT: NO DIRECT TURNOVER TOTAL CONTEXT FOUND")
else:
    print("RESULT: CANDIDATE TURNOVER TOTAL CONTEXT FOUND")

    for match_number, match in enumerate(matches, start=1):
        print("\n" + "=" * 88)
        print(f"MATCH {match_number}")
        print(f"PDF PAGE: {match['page']}")
        print(f"SEARCH TERMS: {', '.join(match['terms'])}")
        print("=" * 88)

        for line in match["context"]:
            print(line)

print("\n" + "=" * 88)
print("PHASE 2 - STEP 09 DIAGNOSTIC COMPLETE")
print("=" * 88)
print("No extraction data or CSV was modified.")




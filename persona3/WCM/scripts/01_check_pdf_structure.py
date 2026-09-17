from pathlib import Path
import sys

# ============================================================
# WCM STEP 01
# Purpose:
#   Validate that the source PDF exists, opens correctly,
#   and contains extractable text before any data extraction.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

print("=" * 72)
print("WCM STEP 01 - PDF STRUCTURE VALIDATION")
print("=" * 72)

# ------------------------------------------------------------
# 1. Confirm source file exists
# ------------------------------------------------------------

print("\n[1] SOURCE FILE CHECK")

print(f"Expected PDF path:")
print(PDF_PATH)

if not PDF_PATH.exists():
    print("\nRESULT: FAIL")
    print("Reason: The PDF file does not exist at the expected path.")
    sys.exit(1)

if not PDF_PATH.is_file():
    print("\nRESULT: FAIL")
    print("Reason: The path exists, but it is not a file.")
    sys.exit(1)

file_size_bytes = PDF_PATH.stat().st_size
file_size_mb = file_size_bytes / (1024 * 1024)

print("\nRESULT: PASS")
print(f"File size: {file_size_mb:.2f} MB")


# ------------------------------------------------------------
# 2. Import PyMuPDF
# ------------------------------------------------------------

print("\n[2] PYMUPDF CHECK")

try:
    import fitz
except ImportError:
    print("RESULT: FAIL")
    print("Reason: PyMuPDF is not installed in the active environment.")
    print()
    print("Install command:")
    print(r".\.venv\Scripts\python.exe -m pip install pymupdf")
    sys.exit(1)

print("RESULT: PASS")
print(f"PyMuPDF version: {fitz.VersionBind}")


# ------------------------------------------------------------
# 3. Open PDF
# ------------------------------------------------------------

print("\n[3] PDF OPEN CHECK")

try:
    doc = fitz.open(PDF_PATH)
except Exception as e:
    print("RESULT: FAIL")
    print(f"Reason: {type(e).__name__}: {e}")
    sys.exit(1)

print("RESULT: PASS")
print(f"Total pages: {len(doc)}")


# ------------------------------------------------------------
# 4. Check extractable text page by page
# ------------------------------------------------------------

print("\n[4] TEXT EXTRACTION CHECK")

pages_with_text = []
pages_without_text = []
page_character_counts = []

for index in range(len(doc)):
    page_number = index + 1

    try:
        text = doc[index].get_text("text")
    except Exception as e:
        print(f"\nRESULT: FAIL")
        print(f"Text extraction error on PDF page {page_number}")
        print(f"{type(e).__name__}: {e}")
        doc.close()
        sys.exit(1)

    cleaned_text = text.strip()
    char_count = len(cleaned_text)

    page_character_counts.append(
        {
            "page": page_number,
            "characters": char_count,
        }
    )

    if char_count > 0:
        pages_with_text.append(page_number)
    else:
        pages_without_text.append(page_number)

print("RESULT: COMPLETE")
print(f"Pages with extractable text    : {len(pages_with_text)}")
print(f"Pages without extractable text : {len(pages_without_text)}")

if pages_without_text:
    print(f"Pages without text:")
    print(pages_without_text)
else:
    print("Pages without text: None")


# ------------------------------------------------------------
# 5. Show controlled sample text
# ------------------------------------------------------------

print("\n[5] CONTROLLED SAMPLE TEXT CHECK")

sample_pages = []

if len(doc) >= 1:
    sample_pages.append(1)

if len(doc) >= 2:
    sample_pages.append(2)

if len(doc) >= 3:
    sample_pages.append(3)

middle_page = max(1, len(doc) // 2)

if middle_page not in sample_pages:
    sample_pages.append(middle_page)

if len(doc) not in sample_pages:
    sample_pages.append(len(doc))

sample_pages = sorted(set(sample_pages))

for page_number in sample_pages:
    text = doc[page_number - 1].get_text("text").strip()

    print("\n" + "-" * 72)
    print(f"PDF PAGE {page_number}")
    print(f"Extracted characters: {len(text)}")
    print("-" * 72)

    if text:
        preview = text[:700]
        print(preview)
    else:
        print("[NO TEXT EXTRACTED]")


# ------------------------------------------------------------
# 6. Search only for known terms
#    This is diagnostic only.
#    No interpretation or extraction is performed here.
# ------------------------------------------------------------

print("\n[6] DIAGNOSTIC KEYWORD SEARCH")

keywords = [
    "Top 300",
    "Australia",
    "Number of Employees",
    "Turnover 2023",
    "GDP per capita",
]

for keyword in keywords:
    matching_pages = []

    for index in range(len(doc)):
        text = doc[index].get_text("text")

        if keyword.lower() in text.lower():
            matching_pages.append(index + 1)

    print(f"\nKeyword: {keyword}")
    print(f"Matching pages: {matching_pages if matching_pages else 'Not found'}")


# ------------------------------------------------------------
# 7. Final summary
# ------------------------------------------------------------

doc.close()

print("\n" + "=" * 72)
print("STEP 01 COMPLETE")
print("=" * 72)

print(
    "No WCM data has been extracted, cleaned, transformed, "
    "classified, or interpreted in this step."
)

print(
    "This step only validated the source PDF structure "
    "and basic machine-readable text availability."
)

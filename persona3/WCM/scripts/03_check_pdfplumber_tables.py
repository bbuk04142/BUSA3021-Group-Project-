from pathlib import Path
import sys

# ============================================================
# WCM STEP 03
# Purpose:
#   Test pdfplumber table detection on the SAME sample pages
#   previously tested with PyMuPDF.
#
# This allows an evidence-based comparison between extraction
# approaches before selecting the actual WCM extraction method.
#
# Important:
#   - No dataset is created.
#   - No CSV is created.
#   - No cleaning or transformation is performed.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

TEST_PAGES = [74, 86, 94, 104, 106, 118, 142]

print("=" * 78)
print("WCM STEP 03 - PDFPLUMBER TABLE STRUCTURE TEST")
print("=" * 78)


# ------------------------------------------------------------
# 1. Source check
# ------------------------------------------------------------

print("\n[1] SOURCE CHECK")

if not PDF_PATH.exists():
    print("RESULT: FAIL")
    print(f"PDF not found: {PDF_PATH}")
    sys.exit(1)

print("RESULT: PASS")
print(f"PDF: {PDF_PATH}")


# ------------------------------------------------------------
# 2. pdfplumber check
# ------------------------------------------------------------

print("\n[2] PDFPLUMBER CHECK")

try:
    import pdfplumber
except ImportError:
    print("RESULT: FAIL")
    print("Reason: pdfplumber is not installed.")
    print()
    print("Install command:")
    print(r".\.venv\Scripts\python.exe -m pip install pdfplumber")
    sys.exit(1)

print("RESULT: PASS")
print(f"pdfplumber version: {pdfplumber.__version__}")


# ------------------------------------------------------------
# 3. Open PDF
# ------------------------------------------------------------

print("\n[3] PDF OPEN CHECK")

try:
    pdf = pdfplumber.open(PDF_PATH)
except Exception as e:
    print("RESULT: FAIL")
    print(f"{type(e).__name__}: {e}")
    sys.exit(1)

print("RESULT: PASS")
print(f"Total pages: {len(pdf.pages)}")


# ------------------------------------------------------------
# 4. Test the exact same pages used in Step 02
# ------------------------------------------------------------

print("\n[4] TABLE DETECTION TEST")

total_tables = 0

for pdf_page_number in TEST_PAGES:

    print("\n" + "=" * 78)
    print(f"PDF PAGE {pdf_page_number}")
    print("=" * 78)

    if pdf_page_number < 1 or pdf_page_number > len(pdf.pages):
        print("PAGE CHECK: FAIL")
        continue

    page = pdf.pages[pdf_page_number - 1]

    try:
        text = page.extract_text() or ""
    except Exception as e:
        print("TEXT EXTRACTION ERROR")
        print(f"{type(e).__name__}: {e}")
        continue

    print(f"Extracted text characters: {len(text.strip())}")
    print(
        f"Contains 'Australia'     : "
        f"{'YES' if 'australia' in text.lower() else 'NO'}"
    )

    # --------------------------------------------------------
    # Default pdfplumber table detection
    # --------------------------------------------------------

    try:
        tables = page.extract_tables()
    except Exception as e:
        print("TABLE DETECTION ERROR")
        print(f"{type(e).__name__}: {e}")
        continue

    print(f"Tables detected          : {len(tables)}")

    total_tables += len(tables)

    if not tables:
        print("No structured table detected with default settings.")

    for table_index, table in enumerate(tables, start=1):

        print("\n" + "-" * 78)
        print(f"TABLE {table_index}")
        print("-" * 78)

        if not table:
            print("Detected table contains no rows.")
            continue

        row_count = len(table)

        max_columns = max(
            (len(row) for row in table if row is not None),
            default=0
        )

        print(f"Rows extracted : {row_count}")
        print(f"Max columns    : {max_columns}")

        preview_limit = min(8, row_count)

        print(f"\nFirst {preview_limit} rows:")

        for row_number, row in enumerate(
            table[:preview_limit],
            start=1
        ):
            print(f"ROW {row_number}: {row}")

        australia_rows = []

        for row_number, row in enumerate(table, start=1):

            if row is None:
                continue

            row_text = " | ".join(
                "" if cell is None else str(cell)
                for cell in row
            )

            if "australia" in row_text.lower():
                australia_rows.append((row_number, row))

        if australia_rows:

            print("\nAustralia rows detected inside table:")

            for row_number, row in australia_rows:
                print(f"ROW {row_number}: {row}")

        else:
            print("\nAustralia rows detected inside table: None")


# ------------------------------------------------------------
# 5. Close PDF
# ------------------------------------------------------------

pdf.close()


# ------------------------------------------------------------
# 6. Summary
# ------------------------------------------------------------

print("\n" + "=" * 78)
print("STEP 03 SUMMARY")
print("=" * 78)

print(f"Candidate pages tested       : {len(TEST_PAGES)}")
print(f"Total pdfplumber tables found: {total_tables}")

print("\nSTEP 03 COMPLETE")

print(
    "This step tested pdfplumber table detection only. "
    "No WCM dataset has been created, cleaned, or transformed."
)

from pathlib import Path
import sys

# ============================================================
# WCM STEP 04
# Purpose:
#   Test pdfplumber TEXT-BASED table detection because the
#   default line-based approach detected only the Rank column.
#
# No dataset is created or modified in this step.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

TEST_PAGES = [74, 94, 104, 118, 142]

print("=" * 80)
print("WCM STEP 04 - PDFPLUMBER TEXT-BASED TABLE TEST")
print("=" * 80)


# ------------------------------------------------------------
# 1. Source and library checks
# ------------------------------------------------------------

print("\n[1] SOURCE CHECK")

if not PDF_PATH.exists():
    print("RESULT: FAIL")
    print(f"PDF not found: {PDF_PATH}")
    sys.exit(1)

print("RESULT: PASS")


print("\n[2] PDFPLUMBER CHECK")

try:
    import pdfplumber
except ImportError:
    print("RESULT: FAIL")
    print("pdfplumber is not installed.")
    sys.exit(1)

print("RESULT: PASS")
print(f"pdfplumber version: {pdfplumber.__version__}")


# ------------------------------------------------------------
# 2. Text-based table settings
# ------------------------------------------------------------

TABLE_SETTINGS = {
    "vertical_strategy": "text",
    "horizontal_strategy": "text",
    "min_words_vertical": 3,
    "min_words_horizontal": 1,
    "intersection_tolerance": 5,
}


# ------------------------------------------------------------
# 3. Open PDF and test selected pages
# ------------------------------------------------------------

try:
    pdf = pdfplumber.open(PDF_PATH)
except Exception as e:
    print("PDF OPEN: FAIL")
    print(f"{type(e).__name__}: {e}")
    sys.exit(1)

print("\n[3] PDF OPEN CHECK")
print("RESULT: PASS")
print(f"Total pages: {len(pdf.pages)}")


print("\n[4] TEXT-BASED TABLE DETECTION")

total_tables = 0

for pdf_page_number in TEST_PAGES:

    print("\n" + "=" * 80)
    print(f"PDF PAGE {pdf_page_number}")
    print("=" * 80)

    page = pdf.pages[pdf_page_number - 1]

    text = page.extract_text() or ""

    print(f"Extracted text characters: {len(text.strip())}")
    print(
        "Contains 'Australia'     : "
        + ("YES" if "australia" in text.lower() else "NO")
    )

    try:
        tables = page.extract_tables(TABLE_SETTINGS)
    except Exception as e:
        print("TEXT-BASED TABLE DETECTION: ERROR")
        print(f"{type(e).__name__}: {e}")
        continue

    print(f"Tables detected          : {len(tables)}")

    total_tables += len(tables)

    if not tables:
        print("No table detected using text-based strategy.")
        continue

    for table_index, table in enumerate(tables, start=1):

        print("\n" + "-" * 80)
        print(f"TABLE {table_index}")
        print("-" * 80)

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

        preview_limit = min(12, row_count)

        print(f"\nFirst {preview_limit} rows:")

        for row_number, row in enumerate(
            table[:preview_limit],
            start=1
        ):
            print(f"ROW {row_number}: {row}")

        # ----------------------------------------------------
        # Search Australia inside reconstructed tables
        # ----------------------------------------------------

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

            print("\nAustralia rows detected:")

            for row_number, row in australia_rows:
                print(f"ROW {row_number}: {row}")

        else:
            print("\nAustralia rows detected: None")


# ------------------------------------------------------------
# 4. Close and summary
# ------------------------------------------------------------

pdf.close()

print("\n" + "=" * 80)
print("STEP 04 SUMMARY")
print("=" * 80)

print(f"Pages tested         : {len(TEST_PAGES)}")
print(f"Total tables detected: {total_tables}")

print("\nSTEP 04 COMPLETE")
print(
    "Text-position-based table detection was tested only. "
    "No WCM dataset has been created, cleaned, or transformed."
)

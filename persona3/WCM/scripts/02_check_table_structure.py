from pathlib import Path
import sys

# ============================================================
# WCM STEP 02
# Purpose:
#   Test whether PyMuPDF can detect structured tables on
#   selected WCM ranking pages identified during Step 01.
#
# Important:
#   - No CSV is created.
#   - No data is cleaned.
#   - No values are modified.
#   - No Persona feasibility judgement is made.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

# Candidate pages identified from Step 01.
# These are diagnostic samples, NOT assumed final extraction ranges.
TEST_PAGES = [74, 86, 94, 104, 106, 118, 142]

print("=" * 78)
print("WCM STEP 02 - TABLE STRUCTURE VALIDATION")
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
# 2. PyMuPDF check
# ------------------------------------------------------------

print("\n[2] PYMUPDF CHECK")

try:
    import pymupdf
except ImportError:
    print("RESULT: FAIL")
    print("PyMuPDF is not installed.")
    sys.exit(1)

print("RESULT: PASS")
print(f"PyMuPDF version: {pymupdf.VersionBind}")


# ------------------------------------------------------------
# 3. Open PDF
# ------------------------------------------------------------

print("\n[3] PDF OPEN CHECK")

try:
    doc = pymupdf.open(PDF_PATH)
except Exception as e:
    print("RESULT: FAIL")
    print(f"{type(e).__name__}: {e}")
    sys.exit(1)

print("RESULT: PASS")
print(f"Total pages: {len(doc)}")


# ------------------------------------------------------------
# 4. Test table detection
# ------------------------------------------------------------

print("\n[4] TABLE DETECTION TEST")

total_tables_detected = 0

for pdf_page_number in TEST_PAGES:

    print("\n" + "=" * 78)
    print(f"PDF PAGE {pdf_page_number}")
    print("=" * 78)

    if pdf_page_number < 1 or pdf_page_number > len(doc):
        print("PAGE CHECK: FAIL - Page number outside PDF range.")
        continue

    page = doc[pdf_page_number - 1]

    text = page.get_text("text").strip()

    print(f"Extracted text characters: {len(text)}")
    print(f"Contains 'Australia'     : {'YES' if 'australia' in text.lower() else 'NO'}")

    try:
        table_finder = page.find_tables()
        tables = table_finder.tables
    except Exception as e:
        print("TABLE DETECTION: ERROR")
        print(f"{type(e).__name__}: {e}")
        continue

    table_count = len(tables)
    total_tables_detected += table_count

    print(f"Tables detected          : {table_count}")

    if table_count == 0:
        print("No structured table detected on this page.")
        continue

    for table_index, table in enumerate(tables, start=1):

        print("\n" + "-" * 78)
        print(f"TABLE {table_index}")
        print("-" * 78)

        try:
            extracted = table.extract()
        except Exception as e:
            print("TABLE EXTRACTION ERROR")
            print(f"{type(e).__name__}: {e}")
            continue

        if not extracted:
            print("Table detected but no rows were extracted.")
            continue

        row_count = len(extracted)
        max_columns = max(
            (len(row) for row in extracted if row is not None),
            default=0
        )

        print(f"Rows extracted : {row_count}")
        print(f"Max columns    : {max_columns}")

        # Only display a small sample.
        # We are inspecting structure, not extracting the dataset yet.
        preview_limit = min(8, row_count)

        print(f"\nFirst {preview_limit} rows:")

        for row_number, row in enumerate(
            extracted[:preview_limit],
            start=1
        ):
            print(f"ROW {row_number}: {row}")

        # Locate Australia only within the detected table.
        australia_rows = []

        for row_number, row in enumerate(extracted, start=1):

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
# 5. Summary
# ------------------------------------------------------------

doc.close()

print("\n" + "=" * 78)
print("STEP 02 SUMMARY")
print("=" * 78)

print(f"Candidate pages tested : {len(TEST_PAGES)}")
print(f"Total tables detected  : {total_tables_detected}")

print("\nSTEP 02 COMPLETE")
print(
    "This step tested table detection only. "
    "No WCM dataset has been created or transformed."
)

import pdfplumber
from pathlib import Path

PDF_PATH = Path("persona3/NME/RAW/NME-Report-2026.pdf")

# Physical PDF page 29 = Python index 28
PAGE_NUMBER = 29
PAGE_INDEX = PAGE_NUMBER - 1

print("=" * 80)
print(f"INSPECTING NME REPORT - PHYSICAL PDF PAGE {PAGE_NUMBER}")
print("=" * 80)

with pdfplumber.open(PDF_PATH) as pdf:
    page = pdf.pages[PAGE_INDEX]

    # ---------------------------------------------------------
    # 1. Extract raw text
    # ---------------------------------------------------------
    print("\n[1] RAW TEXT EXTRACTION")
    print("-" * 80)

    text = page.extract_text()

    if text:
        print(text)
    else:
        print("No text extracted.")

    # ---------------------------------------------------------
    # 2. Inspect detected tables
    # ---------------------------------------------------------
    print("\n[2] TABLE EXTRACTION")
    print("-" * 80)

    tables = page.extract_tables()

    print(f"Number of detected tables: {len(tables)}")

    if len(tables) == 0:
        print("No tables detected.")

    for table_number, table in enumerate(tables, start=1):
        print(f"\n--- TABLE {table_number} ---")

        for row_number, row in enumerate(table, start=1):
            print(f"Row {row_number}: {row}")

print("\n" + "=" * 80)
print(f"PAGE {PAGE_NUMBER} INSPECTION COMPLETE")
print("=" * 80)
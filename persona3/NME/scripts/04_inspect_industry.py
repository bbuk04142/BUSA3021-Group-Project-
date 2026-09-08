import pdfplumber
from pathlib import Path

PDF_PATH = Path("persona3/NME/RAW/NME-Report-2026.pdf")
OUTPUT_DIR = Path("persona3/NME/debug")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PAGE_NUMBER = 16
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

    for table_number, table in enumerate(tables, start=1):
        print(f"\n--- TABLE {table_number} ---")

        for row_number, row in enumerate(table, start=1):
            print(f"Row {row_number}: {row}")

    # ---------------------------------------------------------
    # 3. Save the original page as an image for visual checking
    # ---------------------------------------------------------
    image_path = OUTPUT_DIR / "page16_industry.png"

    page_image = page.to_image(resolution=180)
    page_image.save(image_path)

    print("\n[3] PAGE IMAGE")
    print("-" * 80)
    print(f"Saved: {image_path}")

print("\n" + "=" * 80)
print("PAGE 16 INSPECTION COMPLETE")
print("=" * 80)
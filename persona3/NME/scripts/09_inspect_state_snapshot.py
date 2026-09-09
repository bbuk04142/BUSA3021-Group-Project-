import pdfplumber
from pathlib import Path

# Source PDF
PDF_PATH = Path("persona3/NME/RAW/NME-Report-2026.pdf")

# Physical PDF page to inspect
PAGE_NUMBER = 24

# Local debug directory
DEBUG_DIR = Path("persona3/NME/debug")
DEBUG_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print("NME STATE / TERRITORY SNAPSHOT INSPECTION")
print("=" * 80)

with pdfplumber.open(PDF_PATH) as pdf:
    print(f"Total PDF pages: {len(pdf.pages)}")
    print(f"Inspecting physical PDF page: {PAGE_NUMBER}")
    print()

    page = pdf.pages[PAGE_NUMBER - 1]

    # Extract page text
    text = page.extract_text()

    print("-" * 80)
    print("EXTRACTED TEXT")
    print("-" * 80)

    if text:
        print(text)
    else:
        print("No text was extracted from this page.")

    # Inspect detected tables
    print()
    print("-" * 80)
    print("DETECTED TABLES")
    print("-" * 80)

    tables = page.extract_tables()

    print(f"Number of detected tables: {len(tables)}")

    for table_number, table in enumerate(tables, start=1):
        print()
        print(f"TABLE {table_number}")
        print("-" * 40)

        for row in table:
            print(row)

    # Save page image for visual inspection
    image_path = DEBUG_DIR / f"page{PAGE_NUMBER}_state_snapshot.png"

    page_image = page.to_image(resolution=150)
    page_image.save(image_path)

    print()
    print("-" * 80)
    print("DEBUG IMAGE")
    print("-" * 80)
    print(f"Saved: {image_path}")

print()
print("=" * 80)
print(f"PAGE {PAGE_NUMBER} INSPECTION COMPLETE")
print("=" * 80)







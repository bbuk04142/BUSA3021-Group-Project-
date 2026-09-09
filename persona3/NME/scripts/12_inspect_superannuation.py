from pathlib import Path
import pdfplumber

PDF_PATH = Path("persona3/NME/RAW/NME-Report-2026.pdf")
PAGE_NUMBER = 44

def main():
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"PDF not found: {PDF_PATH}")

    with pdfplumber.open(PDF_PATH) as pdf:
        print(f"Total PDF pages: {len(pdf.pages)}")

        page = pdf.pages[PAGE_NUMBER - 1]

        print("\n" + "=" * 80)
        print(f"PHYSICAL PDF PAGE {PAGE_NUMBER}")
        print("=" * 80)

        text = page.extract_text()

        print("\n--- EXTRACTED TEXT ---\n")
        print(text if text else "[No text extracted]")

        print("\n--- DETECTED TABLES ---\n")

        tables = page.extract_tables()

        print(f"Number of detected tables: {len(tables)}")

        for table_number, table in enumerate(tables, start=1):
            print("\n" + "-" * 80)
            print(f"TABLE {table_number}")
            print("-" * 80)

            for row_number, row in enumerate(table, start=1):
                print(f"{row_number:02d}: {row}")

if __name__ == "__main__":
    main()

from pathlib import Path
import pdfplumber

PDF_PATH = Path("persona3/NME/RAW/NME-Report-2026.pdf")

TARGET_PAGES = [46, 47]


def inspect_page(pdf, page_number):
    page = pdf.pages[page_number - 1]

    print()
    print("=" * 90)
    print(f"NME TOP 100 BY ASSETS - PHYSICAL PDF PAGE {page_number}")
    print("=" * 90)
    print()

    # ------------------------------------------------------------
    # 1. Extract normal page text
    # ------------------------------------------------------------
    print("-" * 90)
    print("EXTRACTED PAGE TEXT")
    print("-" * 90)

    text = page.extract_text(
        x_tolerance=2,
        y_tolerance=2,
    )

    if text:
        print(text)
    else:
        print("[No text extracted]")

    print()

    # ------------------------------------------------------------
    # 2. Inspect tables detected by pdfplumber
    # ------------------------------------------------------------
    print("-" * 90)
    print("DETECTED TABLES")
    print("-" * 90)

    tables = page.extract_tables()

    print(f"Number of detected tables: {len(tables)}")
    print()

    if not tables:
        print("[No tables detected]")
    else:
        for table_number, table in enumerate(tables, start=1):
            print(f"TABLE {table_number}")
            print("-" * 90)

            for row_number, row in enumerate(table, start=1):
                formatted_row = " | ".join(
                    "" if cell is None else str(cell)
                    for cell in row
                )

                print(
                    f"Row {row_number:02d}: {formatted_row}"
                )

            print()

    # ------------------------------------------------------------
    # 3. Extract word coordinates
    # ------------------------------------------------------------
    print("-" * 90)
    print("WORD COORDINATE SUMMARY")
    print("-" * 90)

    words = page.extract_words(
        x_tolerance=2,
        y_tolerance=2,
        keep_blank_chars=False,
    )

    print(f"Total extracted words: {len(words)}")
    print()

    # Show first 50 words only.
    for word in words[:50]:
        print(
            f"text={word['text']!r:<35} "
            f"x0={word['x0']:.1f} "
            f"x1={word['x1']:.1f} "
            f"top={word['top']:.1f} "
            f"bottom={word['bottom']:.1f}"
        )

    print()
    print(
        f"PAGE {page_number} INSPECTION COMPLETE"
    )


def main():
    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    with pdfplumber.open(PDF_PATH) as pdf:
        total_pages = len(pdf.pages)

        print("=" * 90)
        print("NME TOP 100 BY ASSETS - REMAINING PAGE INSPECTION")
        print("=" * 90)
        print()
        print(f"PDF: {PDF_PATH}")
        print(f"Total PDF pages: {total_pages}")
        print(f"Pages to inspect: {TARGET_PAGES}")

        for page_number in TARGET_PAGES:
            if page_number < 1 or page_number > total_pages:
                raise ValueError(
                    f"Page {page_number} is outside the PDF page range."
                )

            inspect_page(
                pdf,
                page_number,
            )

        print()
        print("=" * 90)
        print("PAGES 46-47 INSPECTION COMPLETE")
        print("=" * 90)


if __name__ == "__main__":
    main()

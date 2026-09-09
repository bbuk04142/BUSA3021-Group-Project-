from pathlib import Path
import pdfplumber

PDF_PATH = Path("persona3/NME/RAW/NME-Report-2026.pdf")

TARGET_PAGE = 45


def main():
    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    with pdfplumber.open(PDF_PATH) as pdf:
        total_pages = len(pdf.pages)

        print("=" * 80)
        print("NME TOP 100 BY ASSETS - PAGE INSPECTION")
        print("=" * 80)
        print()
        print(f"PDF: {PDF_PATH}")
        print(f"Total PDF pages: {total_pages}")
        print(f"Physical PDF page inspected: {TARGET_PAGE}")
        print()

        if TARGET_PAGE < 1 or TARGET_PAGE > total_pages:
            raise ValueError(
                f"Page {TARGET_PAGE} is outside the PDF page range."
            )

        # pdfplumber uses zero-based page indexing.
        page = pdf.pages[TARGET_PAGE - 1]

        # ------------------------------------------------------------
        # 1. Extract normal page text
        # ------------------------------------------------------------
        print("=" * 80)
        print("EXTRACTED PAGE TEXT")
        print("=" * 80)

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
        print("=" * 80)
        print("DETECTED TABLES")
        print("=" * 80)

        tables = page.extract_tables()

        print(f"Number of detected tables: {len(tables)}")
        print()

        if not tables:
            print("[No tables detected]")
        else:
            for table_number, table in enumerate(tables, start=1):
                print("-" * 80)
                print(f"TABLE {table_number}")
                print("-" * 80)

                for row_number, row in enumerate(table, start=1):
                    print(
                        f"Row {row_number:02d}: "
                        + " | ".join(
                            "" if cell is None else str(cell)
                            for cell in row
                        )
                    )

                print()

        # ------------------------------------------------------------
        # 3. Inspect extracted words with coordinates
        # ------------------------------------------------------------
        print("=" * 80)
        print("PAGE WORD SAMPLE WITH COORDINATES")
        print("=" * 80)

        words = page.extract_words(
            x_tolerance=2,
            y_tolerance=2,
            keep_blank_chars=False,
        )

        print(f"Total extracted words: {len(words)}")
        print()

        # Show the first 120 words only.
        for word in words[:120]:
            print(
                f"text={word['text']!r:<35} "
                f"x0={word['x0']:.1f} "
                f"x1={word['x1']:.1f} "
                f"top={word['top']:.1f} "
                f"bottom={word['bottom']:.1f}"
            )

        print()
        print("=" * 80)
        print("PAGE 45 INSPECTION COMPLETE")
        print("=" * 80)


if __name__ == "__main__":
    main()

from pathlib import Path
import pdfplumber

PDF_PATH = Path("persona3/NME/RAW/NME-Report-2026.pdf")

TARGETS = {
    46: [57],
    47: [78, 86],
}


def main():
    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    with pdfplumber.open(PDF_PATH) as pdf:
        print("=" * 100)
        print("NME TOP 100 BY ASSETS - TARGETED DATA QUALITY INSPECTION")
        print("=" * 100)

        for page_number, ranks in TARGETS.items():
            page = pdf.pages[page_number - 1]

            print()
            print("=" * 100)
            print(f"PHYSICAL PDF PAGE {page_number}")
            print(f"TARGET RANKS: {ranks}")
            print("=" * 100)

            words = page.extract_words(
                x_tolerance=1,
                y_tolerance=1,
                keep_blank_chars=False,
            )

            # Group words approximately by text line.
            lines = {}

            for word in words:
                top_key = round(word["top"], 1)
                lines.setdefault(top_key, []).append(word)

            sorted_lines = []

            for top, line_words in lines.items():
                line_words = sorted(
                    line_words,
                    key=lambda x: x["x0"],
                )

                text = " ".join(
                    word["text"]
                    for word in line_words
                )

                sorted_lines.append(
                    (top, text, line_words)
                )

            sorted_lines.sort(
                key=lambda x: x[0]
            )

            # Print lines containing the target ranks,
            # plus nearby continuation lines.
            for index, (top, text, line_words) in enumerate(sorted_lines):
                first_token = (
                    line_words[0]["text"]
                    if line_words
                    else ""
                )

                if first_token in {
                    str(rank)
                    for rank in ranks
                }:
                    print()
                    print("-" * 100)
                    print(
                        f"TARGET LINE: {text}"
                    )
                    print(
                        f"TOP POSITION: {top}"
                    )
                    print("-" * 100)

                    # Show previous line, target line,
                    # and next two lines.
                    start = max(
                        0,
                        index - 1,
                    )

                    end = min(
                        len(sorted_lines),
                        index + 3,
                    )

                    for nearby_index in range(start, end):
                        nearby_top, nearby_text, nearby_words = (
                            sorted_lines[nearby_index]
                        )

                        print()
                        print(
                            f"LINE top={nearby_top}: "
                            f"{nearby_text}"
                        )

                        for word in nearby_words:
                            print(
                                f"    "
                                f"text={word['text']!r:<35} "
                                f"x0={word['x0']:.2f} "
                                f"x1={word['x1']:.2f} "
                                f"top={word['top']:.2f} "
                                f"bottom={word['bottom']:.2f}"
                            )

            print()

        print("=" * 100)
        print("TARGETED INSPECTION COMPLETE")
        print("=" * 100)


if __name__ == "__main__":
    main()

from pathlib import Path
from collections import Counter
import csv
import pdfplumber

# ============================================================
# WCM PHASE 3 - STEP 16
# Validate Published GDP Top 300 Organisation Type Counts
#
# Purpose:
#   Recover the published organisation-type counts for the
#   Top 300 turnover/GDP-per-capita ranking directly from
#   the original WCM PDF and compare them with the 300
#   extracted GDP rows.
#
# Important:
#   - Published values are NOT hard-coded.
#   - PDF page text and word coordinates are printed.
#   - Raw CSV values are not changed.
# ============================================================

PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)

GDP_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_gdp_per_capita_raw.csv"
)

TARGET_PAGES = [16, 17]


def load_csv(path):
    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as csv_file:
        return list(csv.DictReader(csv_file))


print("=" * 118)
print(
    "WCM PHASE 3 - STEP 16 - "
    "VALIDATE PUBLISHED GDP TYPE COUNTS"
)
print("=" * 118)

print(f"\nPDF exists: {PDF_PATH.exists()}")
print(f"GDP CSV exists: {GDP_CSV.exists()}")

if not PDF_PATH.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - PDF NOT FOUND"
    )

if not GDP_CSV.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - GDP CSV NOT FOUND"
    )


# ------------------------------------------------------------
# PART A
# Independent row-level type counts from GDP CSV.
# ------------------------------------------------------------

records = load_csv(GDP_CSV)

print(f"\nGDP rows loaded: {len(records)}")

if len(records) != 300:
    raise SystemExit(
        "ROW COUNT CHECK: FAIL - GDP != 300"
    )


type_counts = Counter(
    record["type"].strip()
    for record in records
)


print("\n" + "=" * 118)
print("PART A - GDP ROW-LEVEL TYPE COUNTS")
print("=" * 118)

for value, count in sorted(
    type_counts.items(),
    key=lambda item: (
        -item[1],
        item[0]
    )
):
    print(
        f"{count:>3} | {value}"
    )

print(
    f"\nTotal: {sum(type_counts.values())}"
)


# ------------------------------------------------------------
# PART B
# Full extracted text from pages 16 and 17.
#
# This provides the ordinary PDF text interpretation before
# coordinate-level inspection.
# ------------------------------------------------------------

print("\n" + "=" * 118)
print("PART B - FULL PDF TEXT: PAGES 16-17")
print("=" * 118)


with pdfplumber.open(PDF_PATH) as pdf:

    for page_number in TARGET_PAGES:

        page = pdf.pages[
            page_number - 1
        ]

        text = page.extract_text() or ""

        print("\n" + "-" * 118)
        print(
            f"PDF PAGE {page_number} - FULL TEXT"
        )
        print("-" * 118)

        for line_number, line in enumerate(
            text.splitlines(),
            start=1
        ):
            print(
                f"{line_number:>4}: {line}"
            )


# ------------------------------------------------------------
# PART C
# Every word + coordinates from page 17.
#
# The chart may store numbers and labels separately in the
# PDF content stream. Coordinates allow us to determine
# which values belong together visually.
# ------------------------------------------------------------

print("\n" + "=" * 118)
print("PART C - PAGE 17 ALL WORDS WITH COORDINATES")
print("=" * 118)


with pdfplumber.open(PDF_PATH) as pdf:

    page = pdf.pages[17 - 1]

    words = page.extract_words(
        x_tolerance=2,
        y_tolerance=2,
        keep_blank_chars=False,
    )

    words.sort(
        key=lambda word: (
            round(word["top"], 2),
            word["x0"],
        )
    )

    print(
        f"\nPage width:  {float(page.width):.2f}"
    )

    print(
        f"Page height: {float(page.height):.2f}"
    )

    print(
        f"Words found: {len(words)}"
    )

    print()

    print(
        f"{'TEXT':<45}"
        f"{'X0':>10}"
        f"{'X1':>10}"
        f"{'TOP':>10}"
        f"{'BOTTOM':>10}"
    )

    print("-" * 85)

    for word in words:

        print(
            f"{word['text']:<45}"
            f"{word['x0']:>10.2f}"
            f"{word['x1']:>10.2f}"
            f"{word['top']:>10.2f}"
            f"{word['bottom']:>10.2f}"
        )


# ------------------------------------------------------------
# PART D
# Focus only on type labels and nearby numeric values.
#
# No number is assigned automatically to a category.
# We simply print nearby words around each label.
# ------------------------------------------------------------

TYPE_LABELS = [
    "Producer",
    "Consumer/User",
    "Mutual",
    "Non",
    "Worker",
    "Multistakeholder",
    "Producer+Consumer/User",
]


print("\n" + "=" * 118)
print("PART D - TYPE LABELS AND NEARBY PAGE-17 WORDS")
print("=" * 118)


with pdfplumber.open(PDF_PATH) as pdf:

    page = pdf.pages[17 - 1]

    words = page.extract_words(
        x_tolerance=2,
        y_tolerance=2,
        keep_blank_chars=False,
    )

    for label in TYPE_LABELS:

        matches = [
            word
            for word in words
            if word["text"] == label
        ]

        print("\n" + "-" * 118)
        print(
            f"LABEL TOKEN: {label}"
        )
        print("-" * 118)

        print(
            f"Occurrences found: {len(matches)}"
        )

        for occurrence_number, match in enumerate(
            matches,
            start=1
        ):

            print(
                f"\nOccurrence "
                f"{occurrence_number}: "
                f"x0={match['x0']:.2f}, "
                f"top={match['top']:.2f}"
            )

            nearby = [
                word
                for word in words
                if (
                    abs(
                        word["top"]
                        - match["top"]
                    )
                    <= 35
                )
            ]

            nearby.sort(
                key=lambda word: (
                    round(word["top"], 2),
                    word["x0"],
                )
            )

            print(
                f"{'TEXT':<40}"
                f"{'X0':>10}"
                f"{'TOP':>10}"
            )

            print("-" * 60)

            for word in nearby:

                print(
                    f"{word['text']:<40}"
                    f"{word['x0']:>10.2f}"
                    f"{word['top']:>10.2f}"
                )


# ------------------------------------------------------------
# PART E
# Numeric tokens on page 17.
#
# This makes it easier to identify all chart counts without
# assuming beforehand which number belongs to which label.
# ------------------------------------------------------------

print("\n" + "=" * 118)
print("PART E - PAGE 17 NUMERIC TOKENS")
print("=" * 118)


with pdfplumber.open(PDF_PATH) as pdf:

    page = pdf.pages[17 - 1]

    words = page.extract_words(
        x_tolerance=2,
        y_tolerance=2,
        keep_blank_chars=False,
    )

    numeric_words = []

    for word in words:

        cleaned = (
            word["text"]
            .replace(",", "")
            .replace(".", "")
        )

        if cleaned.isdigit():

            numeric_words.append(
                word
            )


    numeric_words.sort(
        key=lambda word: (
            round(word["top"], 2),
            word["x0"],
        )
    )

    print(
        f"Numeric tokens found: "
        f"{len(numeric_words)}"
    )

    print()

    print(
        f"{'TEXT':<20}"
        f"{'X0':>10}"
        f"{'X1':>10}"
        f"{'TOP':>10}"
    )

    print("-" * 55)

    for word in numeric_words:

        print(
            f"{word['text']:<20}"
            f"{word['x0']:>10.2f}"
            f"{word['x1']:>10.2f}"
            f"{word['top']:>10.2f}"
        )


# ------------------------------------------------------------
# Final summary
# ------------------------------------------------------------

print("\n" + "=" * 118)
print("PHASE 3 - STEP 16 DIAGNOSTIC SUMMARY")
print("=" * 118)

print(
    "GDP row-level type counts were independently "
    "calculated from all 300 rows."
)

print(
    "PDF pages 16-17 were inspected using both full "
    "text extraction and word-level coordinates."
)

print(
    "No published type count was hard-coded or "
    "assumed in advance."
)

print(
    "The output must be reviewed before deciding "
    "whether published and row-level type counts agree."
)

print(
    "No raw or extracted data was modified."
)

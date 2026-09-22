from pathlib import Path
import csv
import pdfplumber

# ============================================================
# WCM PHASE 3 - STEP 12
# Validate Step 11 Classification Mismatches Against PDF
#
# Purpose:
#   Inspect the original PDF words and coordinates for the
#   three organisation-level mismatches found in Step 11:
#
#   - Agrana
#   - Ethias
#   - Royal London
#
# Questions:
#   1. Is Agrana's type difference present in the PDF itself?
#   2. Is "ICMIF" really the GDP economic activity for
#      Ethias and Royal London?
#   3. Or did GDP column reconstruction place a source value
#      into the economic_activity field?
#
# Diagnostic only.
# No CSV modification.
# ============================================================

PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)

TURNOVER_CSV = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

GDP_CSV = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv"
)

TARGETS = [
    {
        "organisation": "Agrana",
        "turnover_page": 94,
        "gdp_page": 138,
    },
    {
        "organisation": "Ethias",
        "turnover_page": 96,
        "gdp_page": 140,
    },
    {
        "organisation": "Royal London",
        "turnover_page": 80,
        "gdp_page": 124,
    },
]


def load_csv(path):
    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as csv_file:
        return list(csv.DictReader(csv_file))


def find_record(records, organisation):
    target = organisation.lower()

    matches = [
        record
        for record in records
        if target in record["organisation"].lower()
    ]

    return matches


def print_words_near_target(page, target_name):
    """
    Print words from rows around the target organisation,
    preserving x-coordinate information.

    This lets us see which PDF column each word physically
    occupies rather than relying only on extracted text order.
    """

    words = page.extract_words(
        x_tolerance=2,
        y_tolerance=2,
        keep_blank_chars=False,
    )

    matching_words = [
        word
        for word in words
        if target_name.lower()
        in word["text"].lower()
    ]

    # Some names may be split across multiple PDF words.
    # If direct token matching fails, search using first word.
    if not matching_words:
        first_token = target_name.split()[0].lower()

        matching_words = [
            word
            for word in words
            if first_token in word["text"].lower()
        ]

    if not matching_words:
        print(
            f"No coordinate-level target token found for "
            f"{target_name}"
        )
        return

    target_top = matching_words[0]["top"]

    # Include nearby lines around target row.
    nearby_words = [
        word
        for word in words
        if abs(word["top"] - target_top) <= 18
    ]

    nearby_words.sort(
        key=lambda word: (
            round(word["top"], 1),
            word["x0"],
        )
    )

    print(
        f"\nTarget approximate top coordinate: "
        f"{target_top:.2f}"
    )

    print(
        "\nNearby PDF words with coordinates:"
    )

    print(
        f"{'TEXT':<45}"
        f"{'X0':>10}"
        f"{'X1':>10}"
        f"{'TOP':>10}"
    )

    print("-" * 75)

    for word in nearby_words:
        print(
            f"{word['text']:<45}"
            f"{word['x0']:>10.2f}"
            f"{word['x1']:>10.2f}"
            f"{word['top']:>10.2f}"
        )


print("=" * 108)
print("WCM PHASE 3 - STEP 12 - PDF VALIDATION OF CLASSIFICATION MISMATCHES")
print("=" * 108)

print(f"\nPDF exists:      {PDF_PATH.exists()}")
print(f"Turnover exists: {TURNOVER_CSV.exists()}")
print(f"GDP exists:      {GDP_CSV.exists()}")

if not PDF_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - PDF NOT FOUND")

if not TURNOVER_CSV.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - TURNOVER CSV NOT FOUND"
    )

if not GDP_CSV.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - GDP CSV NOT FOUND"
    )


turnover_records = load_csv(TURNOVER_CSV)
gdp_records = load_csv(GDP_CSV)


# ------------------------------------------------------------
# PART A
# Print extracted CSV records.
# ------------------------------------------------------------

print("\n" + "=" * 108)
print("PART A - EXTRACTED CSV RECORDS")
print("=" * 108)

for target in TARGETS:

    organisation = target["organisation"]

    print("\n" + "-" * 108)
    print(f"TARGET: {organisation}")
    print("-" * 108)

    turnover_matches = find_record(
        turnover_records,
        organisation
    )

    gdp_matches = find_record(
        gdp_records,
        organisation
    )

    print("\nTURNOVER CSV")

    if not turnover_matches:
        print("No match")
    else:
        for record in turnover_matches:
            print(
                f"Rank={record['rank_2023']} | "
                f"Organisation={record['organisation']} | "
                f"Activity={record['economic_activity']} | "
                f"Type={record['type']} | "
                f"Source={record['economic_data_source']} | "
                f"PDF page={record['source_pdf_page']}"
            )

    print("\nGDP CSV")

    if not gdp_matches:
        print("No match")
    else:
        for record in gdp_matches:
            print(
                f"Rank={record['rank_2023']} | "
                f"Organisation={record['organisation']} | "
                f"Activity={record['economic_activity']} | "
                f"Type={record['type']} | "
                f"Source={record['source']} | "
                f"PDF page={record['source_pdf_page']}"
            )


# ------------------------------------------------------------
# PART B
# Inspect original PDF pages.
# ------------------------------------------------------------

print("\n" + "=" * 108)
print("PART B - ORIGINAL PDF SOURCE INSPECTION")
print("=" * 108)

with pdfplumber.open(PDF_PATH) as pdf:

    for target in TARGETS:

        organisation = target["organisation"]

        print("\n" + "#" * 108)
        print(f"TARGET: {organisation}")
        print("#" * 108)

        for ranking_name, page_number in [
            (
                "TURNOVER TOP 300",
                target["turnover_page"],
            ),
            (
                "GDP TOP 300",
                target["gdp_page"],
            ),
        ]:

            print("\n" + "-" * 108)
            print(
                f"{ranking_name} | PDF PAGE {page_number}"
            )
            print("-" * 108)

            page = pdf.pages[page_number - 1]

            text = page.extract_text() or ""

            lines = text.splitlines()

            # Print text lines containing target and nearby rows.
            matching_indexes = [
                index
                for index, line in enumerate(lines)
                if organisation.lower() in line.lower()
            ]

            if matching_indexes:

                printed = set()

                for index in matching_indexes:

                    start = max(
                        0,
                        index - 3
                    )

                    end = min(
                        len(lines),
                        index + 4
                    )

                    for line_index in range(
                        start,
                        end
                    ):

                        if line_index in printed:
                            continue

                        printed.add(line_index)

                        print(
                            f"{line_index + 1:>4}: "
                            f"{lines[line_index]}"
                        )

            else:
                print(
                    "Target not found as one complete "
                    "extract_text() line."
                )

            print_words_near_target(
                page,
                organisation
            )


# ------------------------------------------------------------
# PART C
# Print GDP column reference.
#
# These are the validated Phase 1 GDP column ranges.
# They are printed here so coordinate evidence can be
# interpreted directly.
# ------------------------------------------------------------

print("\n" + "=" * 108)
print("PART C - VALIDATED GDP COLUMN REFERENCE")
print("=" * 108)

GDP_COLUMNS = [
    ("rank_2023", 50, 105),
    ("rank_2021", 105, 165),
    ("organisation", 165, 350),
    ("region", 350, 440),
    ("country", 440, 540),
    ("economic_activity", 640, 790),
    ("type", 790, 910),
    ("turnover_gdp_per_capita_2023", 910, 1035),
    ("source", 1035, 1130),
]

for name, x0, x1 in GDP_COLUMNS:
    print(
        f"{name:<35} "
        f"x={x0:>4} to {x1:<4}"
    )


# ------------------------------------------------------------
# Final summary
# ------------------------------------------------------------

print("\n" + "=" * 108)
print("PHASE 3 - STEP 12 DIAGNOSTIC SUMMARY")
print("=" * 108)

print(
    "The three Step 11 mismatches were inspected against "
    "their original turnover and GDP PDF pages."
)

print(
    "Use the printed x-coordinates to determine whether "
    "the GDP value 'ICMIF' physically belongs to the "
    "economic_activity column or another column."
)

print(
    "Do not correct or reclassify any value until the "
    "source coordinates establish the cause."
)

print(
    "No raw or extracted data was modified."
)

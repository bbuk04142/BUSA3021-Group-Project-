from pathlib import Path
from collections import Counter
import csv
import pdfplumber

# ============================================================
# WCM PHASE 3 - STEP 15
# Compare GDP Row-Level Category Counts with Published Evidence
#
# Purpose:
#   Determine whether the summary-vs-detailed-row discrepancy
#   already observed in the Turnover Top 300 also appears in
#   the Turnover/GDP-per-capita Top 300.
#
# Important:
#   - Published GDP counts are NOT assumed in advance.
#   - Relevant WCM source pages are printed as evidence.
#   - Raw GDP rows are counted independently.
#   - WCM source-defined sector grouping is also calculated.
#   - No raw data is modified.
# ============================================================

PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)

GDP_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_gdp_per_capita_raw.csv"
)

# Pages previously identified as relevant to WCM sector
# definitions and sector ranking counts.
#
# We inspect these rather than hard-code published GDP counts.
SOURCE_PAGES = [
    15, 16, 17, 23, 25, 29, 33, 37, 49
]


def load_csv(path):
    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as csv_file:
        return list(csv.DictReader(csv_file))


print("=" * 116)
print(
    "WCM PHASE 3 - STEP 15 - "
    "GDP ROW COUNTS vs PUBLISHED CATEGORY EVIDENCE"
)
print("=" * 116)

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


records = load_csv(GDP_CSV)

print(f"\nGDP rows loaded: {len(records)}")

if len(records) != 300:
    raise SystemExit(
        "ROW COUNT CHECK: FAIL - GDP != 300"
    )


# ------------------------------------------------------------
# PART A
# Exact raw economic_activity counts.
# ------------------------------------------------------------

activity_counts = Counter(
    record["economic_activity"].strip()
    for record in records
)

print("\n" + "=" * 116)
print("PART A - GDP RAW ECONOMIC ACTIVITY COUNTS")
print("=" * 116)

for value, count in sorted(
    activity_counts.items(),
    key=lambda item: (
        -item[1],
        item[0]
    )
):
    print(
        f"{count:>3} | {value}"
    )

print(
    f"\nTotal rows represented: "
    f"{sum(activity_counts.values())}"
)


# ------------------------------------------------------------
# PART B
# Exact raw organisation type counts.
# ------------------------------------------------------------

type_counts = Counter(
    record["type"].strip()
    for record in records
)

print("\n" + "=" * 116)
print("PART B - GDP RAW TYPE COUNTS")
print("=" * 116)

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
    f"\nTotal rows represented: "
    f"{sum(type_counts.values())}"
)


# ------------------------------------------------------------
# PART C
# Source-verified WCM sector grouping.
#
# Previous source inspection established:
#   Fishing -> Agriculture and food industries
#   Industry + Utilities -> Industry and utilities
#   Housing -> Other services
#
# IMPORTANT:
# Unknown/unexpected categories are NOT silently forced into
# a sector. They are preserved separately.
# ------------------------------------------------------------

def grouped_sector(activity):

    if activity == "Fishing":
        return "Agriculture and food industries"

    if activity in {
        "Industry",
        "Utilities",
    }:
        return "Industry and utilities"

    if activity == "Housing":
        return "Other services"

    return activity


grouped_counts = Counter(
    grouped_sector(
        record["economic_activity"].strip()
    )
    for record in records
)

print("\n" + "=" * 116)
print("PART C - GDP COUNTS USING SOURCE-VERIFIED WCM GROUPING")
print("=" * 116)

for value, count in sorted(
    grouped_counts.items(),
    key=lambda item: (
        -item[1],
        item[0]
    )
):
    print(
        f"{count:>3} | {value}"
    )

print(
    f"\nTotal rows represented: "
    f"{sum(grouped_counts.values())}"
)


# ------------------------------------------------------------
# PART D
# Explicitly report unexpected economic activity labels.
#
# ICMIF was found in Step 12 inside the economic_activity
# column for Ethias and Royal London in the source PDF.
# We do NOT convert it to Insurance here.
# ------------------------------------------------------------

EXPECTED_RAW_ACTIVITIES = {
    "Agriculture and food industries",
    "Insurance",
    "Wholesale and retail trade",
    "Financial service",
    "Utilities",
    "Education, health and social work",
    "Industry",
    "Fishing",
    "Housing",
    "Other services",
}

unexpected_activities = {
    value: count
    for value, count in activity_counts.items()
    if value not in EXPECTED_RAW_ACTIVITIES
}

print("\n" + "=" * 116)
print("PART D - UNEXPECTED GDP ECONOMIC ACTIVITY LABELS")
print("=" * 116)

if unexpected_activities:

    for value, count in sorted(
        unexpected_activities.items()
    ):
        print(
            f"{count:>3} | {value}"
        )

        affected = [
            record
            for record in records
            if record[
                "economic_activity"
            ].strip() == value
        ]

        for record in affected:
            print(
                f"      Rank {record['rank_2023']} | "
                f"{record['organisation']} | "
                f"{record['country']} | "
                f"{record['type']} | "
                f"PDF page "
                f"{record['source_pdf_page']}"
            )

else:
    print("None")


# ------------------------------------------------------------
# PART E
# Print relevant original WCM source pages.
#
# We are intentionally extracting evidence instead of
# hard-coding published GDP category counts.
# ------------------------------------------------------------

print("\n" + "=" * 116)
print("PART E - ORIGINAL PDF CATEGORY / SECTOR EVIDENCE")
print("=" * 116)


KEYWORDS = [
    "GDP",
    "per capita",
    "enterprises",
    "organisations",
    "organizations",
    "Agriculture",
    "Insurance",
    "Wholesale",
    "Financial",
    "Industry",
    "utilities",
    "Education",
    "health",
    "social",
    "Other services",
    "housing",
    "Producer",
    "Mutual",
    "Consumer",
    "Worker",
    "Multistakeholder",
    "Multi-stakeholder",
]


with pdfplumber.open(PDF_PATH) as pdf:

    for page_number in SOURCE_PAGES:

        page = pdf.pages[
            page_number - 1
        ]

        text = page.extract_text() or ""

        lines = text.splitlines()

        relevant_lines = []

        for line_number, line in enumerate(
            lines,
            start=1
        ):

            line_lower = line.lower()

            if any(
                keyword.lower()
                in line_lower
                for keyword in KEYWORDS
            ):
                relevant_lines.append(
                    (
                        line_number,
                        line
                    )
                )

        print("\n" + "-" * 116)
        print(
            f"PDF PAGE {page_number}"
        )
        print("-" * 116)

        if relevant_lines:

            for line_number, line in relevant_lines:
                print(
                    f"{line_number:>4}: "
                    f"{line}"
                )

        else:
            print(
                "No keyword-selected evidence "
                "on this page."
            )


# ------------------------------------------------------------
# PART F
# Useful diagnostic totals only.
#
# No published values are inserted here.
# ------------------------------------------------------------

print("\n" + "=" * 116)
print("PART F - DIAGNOSTIC TOTALS")
print("=" * 116)

print(
    "Raw economic activity categories: "
    f"{len(activity_counts)}"
)

print(
    "Grouped sector categories: "
    f"{len(grouped_counts)}"
)

print(
    "Raw organisation type categories: "
    f"{len(type_counts)}"
)

print(
    "Unexpected activity categories: "
    f"{len(unexpected_activities)}"
)

print(
    "Rows with unexpected activity labels: "
    f"{sum(unexpected_activities.values())}"
)


# ------------------------------------------------------------
# Final summary
# ------------------------------------------------------------

print("\n" + "=" * 116)
print("PHASE 3 - STEP 15 DIAGNOSTIC SUMMARY")
print("=" * 116)

print(
    "GDP row-level economic activity and type counts "
    "were calculated from all 300 extracted rows."
)

print(
    "Source-verified WCM sector grouping was applied "
    "without altering raw values."
)

print(
    "Unexpected activity labels were kept separate "
    "rather than automatically corrected."
)

print(
    "Relevant WCM source pages were inspected for "
    "published GDP sector/type evidence."
)

print(
    "No published count was assumed in advance."
)

print(
    "No organisation was reclassified."
)

print(
    "No raw or extracted data was modified."
)

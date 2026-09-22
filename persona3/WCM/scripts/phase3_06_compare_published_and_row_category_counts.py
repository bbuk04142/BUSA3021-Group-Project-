from pathlib import Path
from collections import Counter
import csv
import pdfplumber

# ============================================================
# WCM PHASE 3 - STEP 06
# Published vs Row-Level Category Count Comparison
#
# Purpose:
#   Compare category counts calculated from the 300 raw
#   turnover records with the summary counts published in WCM.
#
# Important:
#   - Raw values are NOT changed.
#   - No organisation is reclassified.
#   - Unresolved categories remain unresolved.
# ============================================================

PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)

CSV_PATH = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

PUBLISHED_ACTIVITY_COUNTS = {
    "Agriculture and food industries": 107,
    "Insurance": 95,
    "Wholesale and retail trade": 54,
    "Financial service": 29,
    "Industry and utilities": 10,
    "Education, health and social work": 3,
    "Other services": 2,
}

PUBLISHED_TYPE_COUNTS = {
    "Producer": 134,
    "Mutual": 79,
    "Consumer/User": 71,
    "Non Coop": 9,
    "Worker": 4,
    "Multistakeholder": 2,
    "Producer+Consumer/User": 1,
}

print("=" * 96)
print("WCM PHASE 3 - STEP 06 - PUBLISHED VS ROW-LEVEL CATEGORY COUNTS")
print("=" * 96)

print(f"\nPDF exists: {PDF_PATH.exists()}")
print(f"CSV exists: {CSV_PATH.exists()}")

if not PDF_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - PDF NOT FOUND")

if not CSV_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - CSV NOT FOUND")

# ------------------------------------------------------------
# Load raw turnover dataset
# ------------------------------------------------------------

with CSV_PATH.open(
    "r",
    encoding="utf-8-sig",
    newline=""
) as csv_file:

    reader = csv.DictReader(csv_file)
    records = list(reader)

print(f"Rows loaded: {len(records)}")

if len(records) != 300:
    raise SystemExit(
        f"ROW COUNT CHECK: FAIL - EXPECTED 300, FOUND {len(records)}"
    )

activity_counts = Counter(
    record["economic_activity"].strip()
    for record in records
)

type_counts = Counter(
    record["type"].strip()
    for record in records
)

# ------------------------------------------------------------
# Exact row-level counts
# ------------------------------------------------------------

print("\n===== EXACT ROW-LEVEL ECONOMIC ACTIVITY COUNTS =====")

for value, count in sorted(
    activity_counts.items(),
    key=lambda item: (-item[1], item[0])
):
    print(f"{count:>4} | {value}")

print(f"TOTAL: {sum(activity_counts.values())}")

print("\n===== EXACT ROW-LEVEL ORGANISATION TYPE COUNTS =====")

for value, count in sorted(
    type_counts.items(),
    key=lambda item: (-item[1], item[0])
):
    print(f"{count:>4} | {value}")

print(f"TOTAL: {sum(type_counts.values())}")

# ------------------------------------------------------------
# Comparison grouping only
#
# Industry and Utilities are separate in the ranking but are
# combined in the published summary.
#
# Housing is provisionally combined with Other services ONLY
# for arithmetic comparison with the published summary.
#
# Fishing remains unassigned because we do not yet have source
# evidence supporting a category assignment.
# ------------------------------------------------------------

grouped_activity_counts = {
    "Agriculture and food industries":
        activity_counts.get(
            "Agriculture and food industries", 0
        ),

    "Insurance":
        activity_counts.get("Insurance", 0),

    "Wholesale and retail trade":
        activity_counts.get(
            "Wholesale and retail trade", 0
        ),

    "Financial service":
        activity_counts.get("Financial service", 0),

    "Industry and utilities":
        activity_counts.get("Industry", 0)
        + activity_counts.get("Utilities", 0),

    "Education, health and social work":
        activity_counts.get(
            "Education, health and social work", 0
        ),

    "Other services":
        activity_counts.get("Other services", 0)
        + activity_counts.get("Housing", 0),
}

print("\n===== ECONOMIC ACTIVITY COMPARISON =====")

print(
    f"{'CATEGORY':<40}"
    f"{'ROW':>8}"
    f"{'PUBLISHED':>12}"
    f"{'DIFF':>8}"
)

print("-" * 68)

activity_differences = {}

for category, published_count in PUBLISHED_ACTIVITY_COUNTS.items():

    row_count = grouped_activity_counts.get(category, 0)
    difference = row_count - published_count

    print(
        f"{category:<40}"
        f"{row_count:>8}"
        f"{published_count:>12}"
        f"{difference:>8}"
    )

    if difference != 0:
        activity_differences[category] = (
            row_count,
            published_count,
            difference,
        )

print("\nUnassigned raw category:")
print(
    f"Fishing = {activity_counts.get('Fishing', 0)}"
)

print(
    f"Grouped comparison total = "
    f"{sum(grouped_activity_counts.values())}"
)

print(
    f"Published total = "
    f"{sum(PUBLISHED_ACTIVITY_COUNTS.values())}"
)

# ------------------------------------------------------------
# Organisation type comparison
# ------------------------------------------------------------

grouped_type_counts = {
    "Producer":
        type_counts.get("Producer", 0),

    "Mutual":
        type_counts.get("Mutual", 0),

    "Consumer/User":
        type_counts.get("Consumer/User", 0),

    "Non Coop":
        type_counts.get("Non Coop", 0),

    "Worker":
        type_counts.get("Worker", 0),

    "Multistakeholder":
        type_counts.get("Multistakeholder", 0),

    "Producer+Consumer/User":
        type_counts.get("Producer+Consumer/ User", 0)
        + type_counts.get("Producer+Consumer/User", 0),
}

print("\n===== ORGANISATION TYPE COMPARISON =====")

print(
    f"{'CATEGORY':<32}"
    f"{'ROW':>8}"
    f"{'PUBLISHED':>12}"
    f"{'DIFF':>8}"
)

print("-" * 60)

type_differences = {}

for category, published_count in PUBLISHED_TYPE_COUNTS.items():

    row_count = grouped_type_counts.get(category, 0)
    difference = row_count - published_count

    print(
        f"{category:<32}"
        f"{row_count:>8}"
        f"{published_count:>12}"
        f"{difference:>8}"
    )

    if difference != 0:
        type_differences[category] = (
            row_count,
            published_count,
            difference,
        )

print(
    f"\nRow type total = "
    f"{sum(grouped_type_counts.values())}"
)

print(
    f"Published type total = "
    f"{sum(PUBLISHED_TYPE_COUNTS.values())}"
)

# ------------------------------------------------------------
# Search PDF before ranking section for summary evidence
# ------------------------------------------------------------

SEARCH_TERMS = [
    "Agriculture and food industries",
    "Insurance",
    "Producer",
    "Mutual",
]

print("\n" + "=" * 96)
print("RAW PDF SUMMARY EVIDENCE SEARCH")
print("=" * 96)

with pdfplumber.open(PDF_PATH) as pdf:

    for page_number, page in enumerate(pdf.pages, start=1):

        if page_number >= 74:
            break

        text = page.extract_text() or ""

        matched_terms = [
            term
            for term in SEARCH_TERMS
            if term.lower() in text.lower()
        ]

        if not matched_terms:
            continue

        lines = text.splitlines()

        matching_indexes = [
            index
            for index, line in enumerate(lines)
            if any(
                term.lower() in line.lower()
                for term in matched_terms
            )
        ]

        print("\n" + "-" * 96)
        print(
            f"PDF PAGE {page_number} | "
            f"MATCHED: {', '.join(matched_terms)}"
        )

        printed = set()

        for index in matching_indexes:

            start = max(0, index - 2)
            end = min(len(lines), index + 3)

            for context_index in range(start, end):

                if context_index in printed:
                    continue

                printed.add(context_index)

                print(
                    f"{context_index + 1:>4}: "
                    f"{lines[context_index]}"
                )

# ------------------------------------------------------------
# Final diagnostic summary
# ------------------------------------------------------------

print("\n" + "=" * 96)
print("PHASE 3 - STEP 06 DIAGNOSTIC SUMMARY")
print("=" * 96)

print("\nEconomic-activity discrepancies:")

if activity_differences:

    for category, values in activity_differences.items():

        print(
            f"{category}: "
            f"row={values[0]}, "
            f"published={values[1]}, "
            f"diff={values[2]}"
        )

else:
    print("None")

print("\nOrganisation-type discrepancies:")

if type_differences:

    for category, values in type_differences.items():

        print(
            f"{category}: "
            f"row={values[0]}, "
            f"published={values[1]}, "
            f"diff={values[2]}"
        )

else:
    print("None")

print(
    "\nNo organisation was reclassified."
)

print(
    "No source data was modified."
)

print(
    "Remaining differences require source-level investigation "
    "before any cleaning decision."
)

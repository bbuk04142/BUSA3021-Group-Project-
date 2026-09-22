from pathlib import Path
from collections import Counter, defaultdict
import csv

# ============================================================
# WCM PHASE 3 - STEP 09
# Isolate Category Discrepancy Candidates
#
# Purpose:
#   Use the complete 300-row turnover dataset to narrow the
#   organisations potentially related to the remaining
#   published-summary classification discrepancy.
#
# Known discrepancy after source-verified WCM grouping:
#
#   Agriculture + Fishing = 106 vs published 107
#   Insurance             =  96 vs published 95
#
#   Producer              = 133 vs published 134
#   Mutual                =  80 vs published 79
#
# Diagnostic only.
# No organisation is reclassified.
# No raw data is modified.
# ============================================================

CSV_PATH = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

print("=" * 104)
print("WCM PHASE 3 - STEP 09 - CATEGORY DISCREPANCY CANDIDATE ISOLATION")
print("=" * 104)

print(f"\nCSV exists: {CSV_PATH.exists()}")

if not CSV_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - CSV NOT FOUND")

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

# ------------------------------------------------------------
# PART A
# Full economic_activity x type cross-tab
# ------------------------------------------------------------

cross_tab = defaultdict(Counter)

for record in records:

    activity = record["economic_activity"].strip()
    organisation_type = record["type"].strip()

    cross_tab[activity][organisation_type] += 1

all_types = sorted(
    {
        record["type"].strip()
        for record in records
    }
)

print("\n" + "=" * 104)
print("PART A - ECONOMIC ACTIVITY x TYPE CROSS-TAB")
print("=" * 104)

header = f"{'ECONOMIC ACTIVITY':<40}"

for organisation_type in all_types:
    header += f"{organisation_type[:12]:>14}"

header += f"{'TOTAL':>8}"

print(header)
print("-" * len(header))

for activity in sorted(cross_tab):

    line = f"{activity:<40}"

    row_total = 0

    for organisation_type in all_types:

        count = cross_tab[activity].get(
            organisation_type,
            0
        )

        row_total += count
        line += f"{count:>14}"

    line += f"{row_total:>8}"

    print(line)

# ------------------------------------------------------------
# PART B
# WCM-defined sector grouping counts
#
# Source evidence from Step 08:
#   Fishing is included in Agriculture.
#   Housing is included in Other services.
#   Industry and Utilities form one sector.
#
# This is comparison logic only.
# Raw values remain unchanged.
# ------------------------------------------------------------

def grouped_sector(activity):

    if activity == "Fishing":
        return "Agriculture and food industries"

    if activity == "Housing":
        return "Other services"

    if activity in {"Industry", "Utilities"}:
        return "Industry and utilities"

    return activity


grouped_sector_counts = Counter(
    grouped_sector(
        record["economic_activity"].strip()
    )
    for record in records
)

print("\n" + "=" * 104)
print("PART B - SOURCE-VERIFIED WCM SECTOR GROUPING")
print("=" * 104)

for sector, count in sorted(
    grouped_sector_counts.items(),
    key=lambda item: (-item[1], item[0])
):
    print(f"{count:>4} | {sector}")

print(
    f"\nGrouped total: "
    f"{sum(grouped_sector_counts.values())}"
)

# ------------------------------------------------------------
# PART C
# Relevant combinations for the discrepancy
# ------------------------------------------------------------

agriculture_related = [
    record
    for record in records
    if record["economic_activity"].strip()
    in {
        "Agriculture and food industries",
        "Fishing",
    }
]

insurance_records = [
    record
    for record in records
    if record["economic_activity"].strip()
    == "Insurance"
]

agriculture_producers = [
    record
    for record in agriculture_related
    if record["type"].strip() == "Producer"
]

insurance_mutuals = [
    record
    for record in insurance_records
    if record["type"].strip() == "Mutual"
]

print("\n" + "=" * 104)
print("PART C - DISCREPANCY-RELEVANT COMBINATION COUNTS")
print("=" * 104)

print(
    "Agriculture/Fishing total: "
    f"{len(agriculture_related)}"
)

print(
    "Agriculture/Fishing + Producer: "
    f"{len(agriculture_producers)}"
)

print(
    "Insurance total: "
    f"{len(insurance_records)}"
)

print(
    "Insurance + Mutual: "
    f"{len(insurance_mutuals)}"
)

print("\nAgriculture/Fishing type distribution:")

for value, count in sorted(
    Counter(
        record["type"].strip()
        for record in agriculture_related
    ).items(),
    key=lambda item: (-item[1], item[0])
):
    print(f"{count:>4} | {value}")

print("\nInsurance type distribution:")

for value, count in sorted(
    Counter(
        record["type"].strip()
        for record in insurance_records
    ).items(),
    key=lambda item: (-item[1], item[0])
):
    print(f"{count:>4} | {value}")

# ------------------------------------------------------------
# PART D
# Search Insurance rows for agriculture-related wording.
#
# IMPORTANT:
# A keyword match is NOT evidence that the row is incorrectly
# classified.
#
# It is only a way to create a small source-validation list
# for the next step.
# ------------------------------------------------------------

AGRICULTURE_KEYWORDS = [
    "agricultur",
    "farm",
    "farmer",
    "rural",
    "dairy",
    "food",
    "crop",
    "livestock",
]

keyword_candidates = []

for record in insurance_records:

    organisation = record["organisation"].strip()
    lower_name = organisation.lower()

    matched_keywords = [
        keyword
        for keyword in AGRICULTURE_KEYWORDS
        if keyword in lower_name
    ]

    if matched_keywords:

        keyword_candidates.append(
            (
                record,
                matched_keywords,
            )
        )

print("\n" + "=" * 104)
print("PART D - INSURANCE ROWS WITH AGRICULTURE-RELATED NAME KEYWORDS")
print("=" * 104)

print(
    f"Keyword candidate count: "
    f"{len(keyword_candidates)}"
)

if not keyword_candidates:

    print("None")

else:

    for record, matched_keywords in keyword_candidates:

        print(
            f"Rank {record['rank_2023']:>3} | "
            f"{record['organisation']} | "
            f"Type={record['type']} | "
            f"Country={record['country']} | "
            f"Keywords={','.join(matched_keywords)} | "
            f"PDF page={record['source_pdf_page']}"
        )

# ------------------------------------------------------------
# PART E
# Show all non-Mutual Insurance records.
#
# Since the Insurance sector contains multiple organisation
# types, these are retained separately for comparison.
# ------------------------------------------------------------

insurance_non_mutual = [
    record
    for record in insurance_records
    if record["type"].strip() != "Mutual"
]

print("\n" + "=" * 104)
print("PART E - ALL INSURANCE ROWS THAT ARE NOT MUTUAL")
print("=" * 104)

print(
    f"Non-Mutual Insurance count: "
    f"{len(insurance_non_mutual)}"
)

for record in insurance_non_mutual:

    print(
        f"Rank {record['rank_2023']:>3} | "
        f"{record['organisation']} | "
        f"Type={record['type']} | "
        f"Country={record['country']} | "
        f"PDF page={record['source_pdf_page']}"
    )

# ------------------------------------------------------------
# PART F
# Show Fishing row(s) explicitly.
# ------------------------------------------------------------

fishing_records = [
    record
    for record in records
    if record["economic_activity"].strip()
    == "Fishing"
]

print("\n" + "=" * 104)
print("PART F - RAW FISHING ROWS")
print("=" * 104)

print(f"Fishing row count: {len(fishing_records)}")

for record in fishing_records:

    print(
        f"Rank {record['rank_2023']:>3} | "
        f"{record['organisation']} | "
        f"Type={record['type']} | "
        f"Country={record['country']} | "
        f"Turnover={record['turnover_2023_usd_bn']} | "
        f"PDF page={record['source_pdf_page']}"
    )

# ------------------------------------------------------------
# Final diagnostic summary
# ------------------------------------------------------------

print("\n" + "=" * 104)
print("PHASE 3 - STEP 09 DIAGNOSTIC SUMMARY")
print("=" * 104)

print(
    f"Agriculture/Fishing rows after WCM grouping: "
    f"{len(agriculture_related)}"
)

print(
    f"Insurance rows: "
    f"{len(insurance_records)}"
)

print(
    f"Insurance + Mutual rows: "
    f"{len(insurance_mutuals)}"
)

print(
    f"Insurance rows with agriculture-related "
    f"name keywords: {len(keyword_candidates)}"
)

print(
    f"Insurance non-Mutual rows: "
    f"{len(insurance_non_mutual)}"
)

print(
    "\nKeyword matches are candidates only. "
    "They are not reclassification evidence."
)

print(
    "No organisation was reclassified."
)

print(
    "No raw or extracted data was modified."
)

print(
    "The next step must validate any narrowed candidates "
    "against WCM source evidence."
)

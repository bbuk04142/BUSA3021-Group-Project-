from pathlib import Path
import csv

# ============================================================
# WCM PHASE 3 - STEP 02
# Employee Missingness Pattern Validation
#
# Purpose:
#   Validate whether the four employee-related fields in the
#   turnover raw dataset are missing or populated consistently
#   at row level.
#
# This script is diagnostic only.
# It does NOT modify the raw CSV.
# ============================================================

CSV_PATH = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

EMPLOYEE_FIELDS = [
    "employees_2023",
    "employee_reference_date",
    "employee_measure_type",
    "employee_data_source",
]


def is_blank(value):
    return value is None or str(value).strip() == ""


print("=" * 88)
print("WCM PHASE 3 - STEP 02 - EMPLOYEE MISSINGNESS PATTERN VALIDATION")
print("=" * 88)

print(f"\nPath: {CSV_PATH}")
print(f"Exists: {CSV_PATH.exists()}")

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

# ------------------------------------------------------------
# Classify every row by employee-field completeness
# ------------------------------------------------------------

complete_rows = []
fully_missing_rows = []
partial_rows = []

for record in records:

    rank = record["rank_2023"]

    blank_fields = [
        field
        for field in EMPLOYEE_FIELDS
        if is_blank(record.get(field))
    ]

    populated_fields = [
        field
        for field in EMPLOYEE_FIELDS
        if not is_blank(record.get(field))
    ]

    if len(blank_fields) == 0:
        complete_rows.append(record)

    elif len(blank_fields) == len(EMPLOYEE_FIELDS):
        fully_missing_rows.append(record)

    else:
        partial_rows.append(
            {
                "rank_2023": rank,
                "organisation": record["organisation"],
                "blank_fields": blank_fields,
                "populated_fields": populated_fields,
            }
        )

print("\n===== ROW-LEVEL COMPLETENESS =====")
print(f"Complete employee sets: {len(complete_rows)}")
print(f"Fully missing employee sets: {len(fully_missing_rows)}")
print(f"Partially populated employee sets: {len(partial_rows)}")

# ------------------------------------------------------------
# Individual blank counts
# ------------------------------------------------------------

print("\n===== BLANK COUNT BY EMPLOYEE FIELD =====")

for field in EMPLOYEE_FIELDS:

    blank_count = sum(
        1
        for record in records
        if is_blank(record.get(field))
    )

    print(f"{field:<30} {blank_count}")

# ------------------------------------------------------------
# Partial-row diagnostics
# ------------------------------------------------------------

print("\n===== PARTIAL EMPLOYEE RECORDS =====")

if not partial_rows:
    print("None")
else:
    for row in partial_rows:
        print("\n" + "-" * 88)
        print(f"Rank: {row['rank_2023']}")
        print(f"Organisation: {row['organisation']}")
        print(f"Blank fields: {row['blank_fields']}")
        print(f"Populated fields: {row['populated_fields']}")

# ------------------------------------------------------------
# Representative complete and missing records
# ------------------------------------------------------------

print("\n===== REPRESENTATIVE COMPLETE RECORDS =====")

for record in complete_rows[:5]:
    print(
        f"Rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"Employees={record['employees_2023']} | "
        f"Date={record['employee_reference_date']} | "
        f"Measure={record['employee_measure_type']} | "
        f"Source={record['employee_data_source']}"
    )

print("\n===== REPRESENTATIVE FULLY MISSING RECORDS =====")

for record in fully_missing_rows[:5]:
    print(
        f"Rank {record['rank_2023']} | "
        f"{record['organisation']}"
    )

# ------------------------------------------------------------
# Final result
# ------------------------------------------------------------

pattern_pass = (
    len(records) == 300
    and len(complete_rows) + len(fully_missing_rows) == 300
    and len(partial_rows) == 0
)

print("\n" + "=" * 88)
print("PHASE 3 - STEP 02 FINAL RESULT")
print("=" * 88)

print(
    f"EMPLOYEE MISSINGNESS PATTERN: "
    f"{'PASS' if pattern_pass else 'REVIEW REQUIRED'}"
)

print("No source data was modified.")

from pathlib import Path
from collections import Counter
import csv
from datetime import datetime

# ============================================================
# WCM PHASE 3 - STEP 03
# Employee Value Validation
#
# Purpose:
#   Validate the format and internal consistency of populated
#   employee-related values in the turnover raw dataset.
#
# This script is diagnostic only.
# It does NOT modify the raw CSV.
# ============================================================

CSV_PATH = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)


def is_blank(value):
    return value is None or str(value).strip() == ""


print("=" * 88)
print("WCM PHASE 3 - STEP 03 - EMPLOYEE VALUE VALIDATION")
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
# Select rows with employee data
# ------------------------------------------------------------

employee_records = [
    record
    for record in records
    if not is_blank(record.get("employees_2023"))
]

print(f"Rows with employee data: {len(employee_records)}")

# ------------------------------------------------------------
# Employee number validation
# ------------------------------------------------------------

valid_employee_numbers = []
invalid_employee_numbers = []
non_positive_employee_numbers = []

for record in employee_records:

    raw_value = record["employees_2023"].strip()

    try:
        numeric_value = int(
            raw_value.replace(",", "")
        )

        valid_employee_numbers.append(
            (record, numeric_value)
        )

        if numeric_value <= 0:
            non_positive_employee_numbers.append(
                (
                    record["rank_2023"],
                    record["organisation"],
                    raw_value,
                )
            )

    except ValueError:
        invalid_employee_numbers.append(
            (
                record["rank_2023"],
                record["organisation"],
                raw_value,
            )
        )

print("\n===== EMPLOYEE NUMBER CHECK =====")
print(f"Numeric employee values: {len(valid_employee_numbers)}")
print(f"Invalid employee values: {len(invalid_employee_numbers)}")
print(f"Zero or negative values: {len(non_positive_employee_numbers)}")

if invalid_employee_numbers:
    print("\nInvalid employee values:")
    for item in invalid_employee_numbers:
        print(item)

if non_positive_employee_numbers:
    print("\nZero or negative employee values:")
    for item in non_positive_employee_numbers:
        print(item)

# ------------------------------------------------------------
# Reference date validation
# ------------------------------------------------------------

valid_dates = []
invalid_dates = []

for record in employee_records:

    raw_date = record["employee_reference_date"].strip()

    try:
        parsed_date = datetime.strptime(
            raw_date,
            "%d/%m/%y"
        )

        valid_dates.append(
            (record, parsed_date)
        )

    except ValueError:
        invalid_dates.append(
            (
                record["rank_2023"],
                record["organisation"],
                raw_date,
            )
        )

print("\n===== EMPLOYEE REFERENCE DATE CHECK =====")
print(f"DD/MM/YY dates: {len(valid_dates)}")
print(f"Values not matching DD/MM/YY: {len(invalid_dates)}")

if invalid_dates:
    print("\nValues requiring review:")
    for item in invalid_dates:
        print(item)

# ------------------------------------------------------------
# Employee measure categories
# ------------------------------------------------------------

measure_counts = Counter(
    record["employee_measure_type"].strip()
    for record in employee_records
)

print("\n===== EMPLOYEE MEASURE TYPES =====")

for value, count in sorted(measure_counts.items()):
    print(f"{value:<30} {count}")

# ------------------------------------------------------------
# Employee data-source categories
# ------------------------------------------------------------

source_counts = Counter(
    record["employee_data_source"].strip()
    for record in employee_records
)

print("\n===== EMPLOYEE DATA SOURCES =====")

for value, count in sorted(source_counts.items()):
    print(f"{value:<30} {count}")

# ------------------------------------------------------------
# Numeric range - diagnostic only
# ------------------------------------------------------------

if valid_employee_numbers:

    numeric_values = [
        numeric_value
        for _, numeric_value in valid_employee_numbers
    ]

    minimum = min(numeric_values)
    maximum = max(numeric_values)

    min_record = next(
        record
        for record, value in valid_employee_numbers
        if value == minimum
    )

    max_record = next(
        record
        for record, value in valid_employee_numbers
        if value == maximum
    )

    print("\n===== EMPLOYEE VALUE RANGE =====")

    print(
        f"Minimum: {minimum:,} | "
        f"Rank {min_record['rank_2023']} | "
        f"{min_record['organisation']}"
    )

    print(
        f"Maximum: {maximum:,} | "
        f"Rank {max_record['rank_2023']} | "
        f"{max_record['organisation']}"
    )

# ------------------------------------------------------------
# Final result
# ------------------------------------------------------------

format_pass = (
    len(employee_records) == 154
    and len(valid_employee_numbers) == 154
    and len(invalid_employee_numbers) == 0
    and len(non_positive_employee_numbers) == 0
)

print("\n" + "=" * 88)
print("PHASE 3 - STEP 03 FINAL RESULT")
print("=" * 88)

print(
    "EMPLOYEE NUMERIC FORMAT: "
    f"{'PASS' if format_pass else 'REVIEW REQUIRED'}"
)

print(
    "REFERENCE DATE FORMAT: "
    f"{'PASS' if len(invalid_dates) == 0 else 'REVIEW REQUIRED'}"
)

print("\nNo source data was modified.")

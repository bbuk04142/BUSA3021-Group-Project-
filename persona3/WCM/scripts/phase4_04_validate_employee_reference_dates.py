from pathlib import Path
from collections import Counter
from datetime import datetime
import csv
import re


# ============================================================
# WCM PHASE 4 - STEP 04
# Validate Employee Reference Date Rules
#
# Purpose:
#   Inspect every employee reference-date value in the
#   turnover dataset and test evidence-supported rules for:
#
#   - VALID_POINT_DATE
#   - REPORTING_PERIOD
#   - INVALID_SOURCE_DATE
#   - MISSING
#
# IMPORTANT:
#   - Raw CSV is read only.
#   - No cleaned CSV is created.
#   - Invalid source dates are NOT corrected.
#   - Reporting periods are NOT forced into point dates.
# ============================================================


TURNOVER_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_raw.csv"
)


def load_csv(path):

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        return list(
            csv.DictReader(file)
        )


def classify_reference_value(value):

    value = value.strip()

    if not value:
        return (
            "MISSING",
            ""
        )

    # --------------------------------------------
    # Point-date candidate:
    # DD/MM/YYYY
    # --------------------------------------------

    if re.fullmatch(
        r"\d{1,2}/\d{1,2}/\d{4}",
        value
    ):

        try:

            parsed = datetime.strptime(
                value,
                "%d/%m/%Y"
            )

            standardised = parsed.strftime(
                "%Y-%m-%d"
            )

            return (
                "VALID_POINT_DATE",
                standardised
            )

        except ValueError:

            return (
                "INVALID_SOURCE_DATE",
                ""
            )

    # --------------------------------------------
    # Reporting-period candidates
    #
    # Examples already observed:
    # 2022-2023
    # 2023/2024
    # 2022/2023
    # --------------------------------------------

    if re.fullmatch(
        r"\d{4}[-/]\d{4}",
        value
    ):

        return (
            "REPORTING_PERIOD",
            ""
        )

    # --------------------------------------------
    # Anything else is not automatically changed.
    # It must be inspected first.
    # --------------------------------------------

    return (
        "UNCLASSIFIED",
        ""
    )


rows = load_csv(
    TURNOVER_CSV
)


print("=" * 120)
print(
    "WCM PHASE 4 - STEP 04 - "
    "VALIDATE EMPLOYEE REFERENCE DATE RULES"
)
print("=" * 120)

print(
    f"\nTurnover rows: {len(rows)}"
)


# ============================================================
# PART A - RAW VALUE AVAILABILITY
# ============================================================

print("\n" + "=" * 120)
print("PART A - RAW REFERENCE-DATE AVAILABILITY")
print("=" * 120)


raw_values = [
    row["employee_reference_date"].strip()
    for row in rows
]


populated = [
    value
    for value in raw_values
    if value
]


missing = [
    value
    for value in raw_values
    if not value
]


print(
    f"\nPopulated reference-date rows: "
    f"{len(populated)}"
)

print(
    f"Missing reference-date rows:   "
    f"{len(missing)}"
)

print(
    f"Unique populated raw values:   "
    f"{len(set(populated))}"
)


# ============================================================
# PART B - CLASSIFY ALL 300 ROWS
# ============================================================

print("\n" + "=" * 120)
print("PART B - CLASSIFICATION RESULTS")
print("=" * 120)


classification_counts = Counter()

classified_rows = []


for row in rows:

    raw_value = (
        row["employee_reference_date"]
        .strip()
    )

    classification, standardised = (
        classify_reference_value(
            raw_value
        )
    )

    classification_counts[
        classification
    ] += 1

    classified_rows.append(
        {
            "rank": row["rank_2023"],
            "organisation": row["organisation"],
            "employees": row["employees_2023"],
            "raw_value": raw_value,
            "classification": classification,
            "standardised": standardised,
            "page": row["source_pdf_page"],
        }
    )


for category in [
    "VALID_POINT_DATE",
    "REPORTING_PERIOD",
    "INVALID_SOURCE_DATE",
    "MISSING",
    "UNCLASSIFIED",
]:

    print(
        f"{category:<22} "
        f"{classification_counts.get(category, 0)}"
    )


# ============================================================
# PART C - NON-STANDARD / EXCEPTION VALUES
# ============================================================

print("\n" + "=" * 120)
print("PART C - VALUES REQUIRING SPECIAL TREATMENT")
print("=" * 120)


special_categories = {
    "REPORTING_PERIOD",
    "INVALID_SOURCE_DATE",
    "UNCLASSIFIED",
}


special_rows = [
    row
    for row in classified_rows
    if row["classification"]
    in special_categories
]


print(
    f"\nSpecial-treatment rows: "
    f"{len(special_rows)}"
)


for row in special_rows:

    print(
        f"rank={row['rank']} | "
        f"organisation={row['organisation']} | "
        f"employees={row['employees']} | "
        f"raw={row['raw_value']} | "
        f"class={row['classification']} | "
        f"PDF page={row['page']}"
    )


# ============================================================
# PART D - INVALID SOURCE DATE CHECK
# ============================================================

print("\n" + "=" * 120)
print("PART D - INVALID SOURCE DATE CHECK")
print("=" * 120)


invalid_rows = [
    row
    for row in classified_rows
    if row["classification"]
    == "INVALID_SOURCE_DATE"
]


print(
    f"\nInvalid point-date rows: "
    f"{len(invalid_rows)}"
)


for row in invalid_rows:

    print(
        f"rank={row['rank']} | "
        f"organisation={row['organisation']} | "
        f"raw={row['raw_value']} | "
        f"PDF page={row['page']}"
    )


print(
    "\nRULE:"
)

print(
    "Invalid source dates are preserved exactly "
    "as published."
)

print(
    "No replacement date is inferred."
)


# ============================================================
# PART E - REPORTING PERIOD CHECK
# ============================================================

print("\n" + "=" * 120)
print("PART E - REPORTING PERIOD CHECK")
print("=" * 120)


period_rows = [
    row
    for row in classified_rows
    if row["classification"]
    == "REPORTING_PERIOD"
]


print(
    f"\nReporting-period rows: "
    f"{len(period_rows)}"
)


for row in period_rows:

    print(
        f"rank={row['rank']} | "
        f"organisation={row['organisation']} | "
        f"raw={row['raw_value']} | "
        f"PDF page={row['page']}"
    )


print(
    "\nRULE:"
)

print(
    "Reporting periods remain reporting periods."
)

print(
    "They are not converted into an invented "
    "single calendar date."
)


# ============================================================
# PART F - VALID POINT-DATE STANDARDISATION TEST
# ============================================================

print("\n" + "=" * 120)
print("PART F - VALID POINT-DATE STANDARDISATION TEST")
print("=" * 120)


valid_rows = [
    row
    for row in classified_rows
    if row["classification"]
    == "VALID_POINT_DATE"
]


print(
    f"\nValid point-date rows: "
    f"{len(valid_rows)}"
)


print(
    "\nFirst 10 conversion examples:"
)


for row in valid_rows[:10]:

    print(
        f"{row['raw_value']}"
        f" -> "
        f"{row['standardised']}"
        f" | {row['organisation']}"
    )


# ============================================================
# PART G - EMPLOYEE FIELD CONSISTENCY
# ============================================================

print("\n" + "=" * 120)
print("PART G - EMPLOYEE / DATE CONSISTENCY")
print("=" * 120)


employee_without_date = []

date_without_employee = []


for row in rows:

    employee = (
        row["employees_2023"]
        .strip()
    )

    reference_date = (
        row["employee_reference_date"]
        .strip()
    )

    if employee and not reference_date:

        employee_without_date.append(
            row
        )

    if reference_date and not employee:

        date_without_employee.append(
            row
        )


print(
    f"\nEmployee value present but "
    f"reference date missing: "
    f"{len(employee_without_date)}"
)

print(
    f"Reference date present but "
    f"employee value missing: "
    f"{len(date_without_employee)}"
)


if employee_without_date:

    print(
        "\nRows with employee but no date:"
    )

    for row in employee_without_date:

        print(
            f"rank={row['rank_2023']} | "
            f"{row['organisation']} | "
            f"employees={row['employees_2023']} | "
            f"PDF page={row['source_pdf_page']}"
        )


if date_without_employee:

    print(
        "\nRows with date but no employee value:"
    )

    for row in date_without_employee:

        print(
            f"rank={row['rank_2023']} | "
            f"{row['organisation']} | "
            f"date={row['employee_reference_date']} | "
            f"PDF page={row['source_pdf_page']}"
        )


# ============================================================
# PART H - PROPOSED CLEANED-FIELD BEHAVIOUR
# ============================================================

print("\n" + "=" * 120)
print("PART H - PROPOSED CLEANED-FIELD BEHAVIOUR")
print("=" * 120)


print(
    "\nVALID_POINT_DATE:"
)

print(
    "  raw value preserved"
)

print(
    "  employee_reference_date_standardised "
    "= YYYY-MM-DD"
)

print(
    "  employee_reference_period_raw_type "
    "= POINT_DATE"
)

print(
    "  employee_reference_date_quality_flag "
    "= VALID"
)


print(
    "\nREPORTING_PERIOD:"
)

print(
    "  raw value preserved"
)

print(
    "  employee_reference_date_standardised "
    "= blank"
)

print(
    "  employee_reference_period_raw_type "
    "= REPORTING_PERIOD"
)

print(
    "  employee_reference_date_quality_flag "
    "= VALID_PERIOD_NOT_POINT_DATE"
)


print(
    "\nINVALID_SOURCE_DATE:"
)

print(
    "  raw value preserved"
)

print(
    "  employee_reference_date_standardised "
    "= blank"
)

print(
    "  employee_reference_period_raw_type "
    "= POINT_DATE"
)

print(
    "  employee_reference_date_quality_flag "
    "= INVALID_SOURCE_DATE"
)


print(
    "\nMISSING:"
)

print(
    "  raw value remains blank"
)

print(
    "  employee_reference_date_standardised "
    "= blank"
)

print(
    "  employee_reference_period_raw_type "
    "= MISSING"
)

print(
    "  employee_reference_date_quality_flag "
    "= MISSING"
)


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 120)
print("PHASE 4 - STEP 04 SUMMARY")
print("=" * 120)


print(
    f"VALID_POINT_DATE:   "
    f"{classification_counts.get('VALID_POINT_DATE', 0)}"
)

print(
    f"REPORTING_PERIOD:   "
    f"{classification_counts.get('REPORTING_PERIOD', 0)}"
)

print(
    f"INVALID_SOURCE_DATE:"
    f" {classification_counts.get('INVALID_SOURCE_DATE', 0)}"
)

print(
    f"MISSING:            "
    f"{classification_counts.get('MISSING', 0)}"
)

print(
    f"UNCLASSIFIED:       "
    f"{classification_counts.get('UNCLASSIFIED', 0)}"
)


if (
    classification_counts.get(
        "UNCLASSIFIED",
        0
    ) == 0
):

    print(
        "\nAll reference-date values fit the "
        "proposed controlled classification rules."
    )

else:

    print(
        "\nWARNING: Unclassified values exist."
    )

    print(
        "Do not implement cleaning until they "
        "are investigated."
    )


print(
    "\nNo raw value was modified."
)

print(
    "No cleaned dataset was created."
)

print(
    "STEP 04 RESULT: "
    "EMPLOYEE DATE RULE REVIEW COMPLETE"
)

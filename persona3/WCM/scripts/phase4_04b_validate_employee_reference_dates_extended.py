from pathlib import Path
from collections import Counter
from datetime import datetime
import csv
import re


# ============================================================
# WCM PHASE 4 - STEP 04B
# Extended Employee Reference Date Validation
#
# Reason for this follow-up:
#   Step 04 showed that most valid WCM dates use DD/MM/YY,
#   while the first validation rule recognised DD/MM/YYYY only.
#
# Purpose:
#   Re-test all 300 rows using BOTH:
#       DD/MM/YY
#       DD/MM/YYYY
#
# IMPORTANT:
#   - Raw CSV remains read only.
#   - No cleaned dataset is created.
#   - Invalid dates are not corrected.
#   - Reporting periods are not converted to point dates.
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

        return list(csv.DictReader(file))


def classify_reference_value(value):

    value = value.strip()

    if not value:
        return "MISSING", "", ""


    # --------------------------------------------------------
    # DD/MM/YY
    # Example: 31/12/23
    # --------------------------------------------------------

    if re.fullmatch(
        r"\d{1,2}/\d{1,2}/\d{2}",
        value
    ):

        try:

            parsed = datetime.strptime(
                value,
                "%d/%m/%y"
            )

            return (
                "VALID_POINT_DATE",
                parsed.strftime("%Y-%m-%d"),
                "DD/MM/YY"
            )

        except ValueError:

            return (
                "INVALID_SOURCE_DATE",
                "",
                "DD/MM/YY"
            )


    # --------------------------------------------------------
    # DD/MM/YYYY
    # Example: 31/9/2023
    #
    # Format match does NOT mean calendar validity.
    # datetime performs the calendar validation.
    # --------------------------------------------------------

    if re.fullmatch(
        r"\d{1,2}/\d{1,2}/\d{4}",
        value
    ):

        try:

            parsed = datetime.strptime(
                value,
                "%d/%m/%Y"
            )

            return (
                "VALID_POINT_DATE",
                parsed.strftime("%Y-%m-%d"),
                "DD/MM/YYYY"
            )

        except ValueError:

            return (
                "INVALID_SOURCE_DATE",
                "",
                "DD/MM/YYYY"
            )


    # --------------------------------------------------------
    # Reporting periods
    # --------------------------------------------------------

    if re.fullmatch(
        r"\d{4}[-/]\d{4}",
        value
    ):

        return (
            "REPORTING_PERIOD",
            "",
            "YYYY-YYYY_OR_YYYY/YYYY"
        )


    return (
        "UNCLASSIFIED",
        "",
        "UNKNOWN"
    )


rows = load_csv(
    TURNOVER_CSV
)


print("=" * 120)
print(
    "WCM PHASE 4 - STEP 04B - "
    "EXTENDED EMPLOYEE REFERENCE DATE VALIDATION"
)
print("=" * 120)

print(
    f"\nRows checked: {len(rows)}"
)


classification_counts = Counter()
format_counts = Counter()

results = []


for row in rows:

    raw = (
        row["employee_reference_date"]
        .strip()
    )

    classification, standardised, format_type = (
        classify_reference_value(raw)
    )

    classification_counts[
        classification
    ] += 1

    format_counts[
        format_type
    ] += 1

    results.append(
        {
            "rank": row["rank_2023"],
            "organisation": row["organisation"],
            "raw": raw,
            "classification": classification,
            "standardised": standardised,
            "format": format_type,
            "page": row["source_pdf_page"],
        }
    )


# ============================================================
# PART A
# ============================================================

print("\n" + "=" * 120)
print("PART A - CLASSIFICATION COUNTS")
print("=" * 120)


for category in [
    "VALID_POINT_DATE",
    "REPORTING_PERIOD",
    "INVALID_SOURCE_DATE",
    "MISSING",
    "UNCLASSIFIED",
]:

    print(
        f"{category:<22}"
        f"{classification_counts.get(category, 0)}"
    )


# ============================================================
# PART B
# ============================================================

print("\n" + "=" * 120)
print("PART B - RAW FORMAT COUNTS")
print("=" * 120)


for format_type, count in sorted(
    format_counts.items()
):

    print(
        f"{format_type:<25}{count}"
    )


# ============================================================
# PART C
# ============================================================

print("\n" + "=" * 120)
print("PART C - VALID DATE CONVERSION EXAMPLES")
print("=" * 120)


valid_rows = [
    row
    for row in results
    if row["classification"]
    == "VALID_POINT_DATE"
]


print(
    f"\nValid point dates: "
    f"{len(valid_rows)}"
)

print(
    "\nFirst 15 examples:"
)


for row in valid_rows[:15]:

    print(
        f"{row['raw']:<12}"
        f" -> {row['standardised']} | "
        f"{row['organisation']}"
    )


# ============================================================
# PART D
# ============================================================

print("\n" + "=" * 120)
print("PART D - INVALID SOURCE DATES")
print("=" * 120)


invalid_rows = [
    row
    for row in results
    if row["classification"]
    == "INVALID_SOURCE_DATE"
]


print(
    f"\nInvalid source dates: "
    f"{len(invalid_rows)}"
)


for row in invalid_rows:

    print(
        f"rank={row['rank']} | "
        f"{row['organisation']} | "
        f"raw={row['raw']} | "
        f"format={row['format']} | "
        f"PDF page={row['page']}"
    )


# ============================================================
# PART E
# ============================================================

print("\n" + "=" * 120)
print("PART E - REPORTING PERIODS")
print("=" * 120)


period_rows = [
    row
    for row in results
    if row["classification"]
    == "REPORTING_PERIOD"
]


print(
    f"\nReporting periods: "
    f"{len(period_rows)}"
)


for row in period_rows:

    print(
        f"rank={row['rank']} | "
        f"{row['organisation']} | "
        f"raw={row['raw']} | "
        f"PDF page={row['page']}"
    )


# ============================================================
# PART F
# ============================================================

print("\n" + "=" * 120)
print("PART F - UNCLASSIFIED VALUES")
print("=" * 120)


unclassified_rows = [
    row
    for row in results
    if row["classification"]
    == "UNCLASSIFIED"
]


print(
    f"\nUnclassified rows: "
    f"{len(unclassified_rows)}"
)


for row in unclassified_rows:

    print(
        f"rank={row['rank']} | "
        f"{row['organisation']} | "
        f"raw={row['raw']} | "
        f"PDF page={row['page']}"
    )


# ============================================================
# PART G
# ============================================================

print("\n" + "=" * 120)
print("PART G - ROUND-TRIP VALIDATION")
print("=" * 120)


round_trip_failures = []


for row in valid_rows:

    parsed = datetime.strptime(
        row["standardised"],
        "%Y-%m-%d"
    )

    if row["format"] == "DD/MM/YY":

        reconstructed = (
            parsed.strftime("%d/%m/%y")
        )

    elif row["format"] == "DD/MM/YYYY":

        reconstructed = (
            parsed.strftime("%d/%m/%Y")
        )

    else:

        continue


    # Allow source dates with single-digit day/month
    # to differ only in zero padding.

    def normalise_date_text(text):

        parts = text.split("/")

        return (
            f"{int(parts[0])}/"
            f"{int(parts[1])}/"
            f"{parts[2]}"
        )


    if (
        normalise_date_text(reconstructed)
        != normalise_date_text(row["raw"])
    ):

        round_trip_failures.append(
            row
        )


print(
    f"\nValid dates tested: "
    f"{len(valid_rows)}"
)

print(
    f"Round-trip failures: "
    f"{len(round_trip_failures)}"
)


for row in round_trip_failures:

    print(
        f"FAIL | rank={row['rank']} | "
        f"{row['organisation']} | "
        f"raw={row['raw']} | "
        f"standardised={row['standardised']}"
    )


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 120)
print("PHASE 4 - STEP 04B SUMMARY")
print("=" * 120)


print(
    f"VALID_POINT_DATE:    "
    f"{classification_counts.get('VALID_POINT_DATE', 0)}"
)

print(
    f"REPORTING_PERIOD:    "
    f"{classification_counts.get('REPORTING_PERIOD', 0)}"
)

print(
    f"INVALID_SOURCE_DATE: "
    f"{classification_counts.get('INVALID_SOURCE_DATE', 0)}"
)

print(
    f"MISSING:             "
    f"{classification_counts.get('MISSING', 0)}"
)

print(
    f"UNCLASSIFIED:        "
    f"{classification_counts.get('UNCLASSIFIED', 0)}"
)

print(
    f"ROUND_TRIP_FAILURES: "
    f"{len(round_trip_failures)}"
)


if (
    classification_counts.get(
        "UNCLASSIFIED",
        0
    ) == 0
    and len(round_trip_failures) == 0
):

    print(
        "\nSTEP 04B VALIDATION: PASS"
    )

    print(
        "All raw reference-date values are now "
        "covered by controlled rules."
    )

else:

    print(
        "\nSTEP 04B VALIDATION: NOT YET PASS"
    )

    print(
        "Further investigation is required "
        "before date cleaning."
    )


print(
    "\nNo raw value was modified."
)

print(
    "No cleaned dataset was created."
)

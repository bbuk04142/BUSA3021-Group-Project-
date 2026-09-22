from pathlib import Path
from collections import Counter
import csv
import math
import re

# ============================================================
# WCM PHASE 3 - STEP 18
# Validate Numeric Domains and Cross-Field Consistency
#
# Purpose:
#   Perform a final broad data-quality check of important
#   numeric/domain fields in both Phase 2 raw datasets.
#
# Checks:
#   TURNOVER
#     - rank_2023
#     - rank_2021 when populated
#     - turnover_2023_usd_bn
#     - employees_2023 when populated
#     - source_pdf_page
#
#   GDP PER CAPITA
#     - rank_2023
#     - rank_2021 when populated
#     - turnover_gdp_per_capita_2023
#     - source_pdf_page
#
#   CROSS-FIELD / STRUCTURAL
#     - rank order vs turnover values
#     - rank order vs GDP-per-capita values
#     - expected source-page ranges
#     - rank-to-page distribution
#
# IMPORTANT:
#   Outliers are REVIEW signals, not automatic errors.
#   No raw value is corrected or modified.
# ============================================================

TURNOVER_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_raw.csv"
)

GDP_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_gdp_per_capita_raw.csv"
)


def load_csv(path):
    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as csv_file:
        return list(csv.DictReader(csv_file))


def parse_integer(value):
    value = value.strip()

    if not value:
        return None

    cleaned = value.replace(",", "")

    if not re.fullmatch(
        r"-?\d+",
        cleaned
    ):
        return None

    return int(cleaned)


def parse_float(value):
    value = value.strip()

    if not value:
        return None

    cleaned = value.replace(",", "")

    try:
        number = float(cleaned)
    except ValueError:
        return None

    if not math.isfinite(number):
        return None

    return number


def check_descending(records, field, parser):
    violations = []

    previous = None

    for record in records:
        current = parser(
            record[field]
        )

        if current is None:
            continue

        if (
            previous is not None
            and current > previous["value"]
        ):
            violations.append(
                {
                    "previous_rank":
                        previous["rank"],
                    "previous_value":
                        previous["value"],
                    "current_rank":
                        record["rank_2023"],
                    "current_value":
                        current,
                }
            )

        previous = {
            "rank": record["rank_2023"],
            "value": current,
        }

    return violations


def percentile(values, fraction):
    values = sorted(values)

    if not values:
        return None

    position = (
        (len(values) - 1)
        * fraction
    )

    lower = math.floor(position)
    upper = math.ceil(position)

    if lower == upper:
        return values[lower]

    weight = position - lower

    return (
        values[lower]
        * (1 - weight)
        +
        values[upper]
        * weight
    )


print("=" * 120)
print(
    "WCM PHASE 3 - STEP 18 - "
    "NUMERIC DOMAIN AND CROSS-FIELD VALIDATION"
)
print("=" * 120)

print(
    f"\nTurnover CSV exists: "
    f"{TURNOVER_CSV.exists()}"
)

print(
    f"GDP CSV exists:      "
    f"{GDP_CSV.exists()}"
)

if not TURNOVER_CSV.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - TURNOVER CSV NOT FOUND"
    )

if not GDP_CSV.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - GDP CSV NOT FOUND"
    )


turnover = load_csv(
    TURNOVER_CSV
)

gdp = load_csv(
    GDP_CSV
)

print(
    f"\nTurnover rows: {len(turnover)}"
)

print(
    f"GDP rows:      {len(gdp)}"
)

if len(turnover) != 300:
    raise SystemExit(
        "ROW COUNT CHECK: FAIL - TURNOVER != 300"
    )

if len(gdp) != 300:
    raise SystemExit(
        "ROW COUNT CHECK: FAIL - GDP != 300"
    )


# ============================================================
# PART A - TURNOVER NUMERIC DOMAIN CHECK
# ============================================================

print("\n" + "=" * 120)
print("PART A - TURNOVER NUMERIC DOMAINS")
print("=" * 120)


turnover_values = []
invalid_turnover = []
nonpositive_turnover = []

rank2021_turnover_values = []
invalid_rank2021_turnover = []

employee_values = []
invalid_employee = []
nonpositive_employee = []

turnover_pages = []
invalid_turnover_pages = []


for record in turnover:

    value = parse_float(
        record["turnover_2023_usd_bn"]
    )

    if value is None:
        invalid_turnover.append(
            record
        )
    else:
        turnover_values.append(
            (
                value,
                record
            )
        )

        if value <= 0:
            nonpositive_turnover.append(
                record
            )


    rank2021_raw = (
        record["rank_2021"].strip()
    )

    if rank2021_raw:

        rank2021 = parse_integer(
            rank2021_raw
        )

        if rank2021 is None:
            invalid_rank2021_turnover.append(
                record
            )
        else:
            rank2021_turnover_values.append(
                rank2021
            )


    employee_raw = (
        record["employees_2023"].strip()
    )

    if employee_raw:

        employee = parse_integer(
            employee_raw
        )

        if employee is None:
            invalid_employee.append(
                record
            )
        else:
            employee_values.append(
                (
                    employee,
                    record
                )
            )

            if employee <= 0:
                nonpositive_employee.append(
                    record
                )


    page = parse_integer(
        record["source_pdf_page"]
    )

    if page is None:
        invalid_turnover_pages.append(
            record
        )
    else:
        turnover_pages.append(
            page
        )


print(
    f"Valid turnover values: "
    f"{len(turnover_values)}"
)

print(
    f"Invalid turnover values: "
    f"{len(invalid_turnover)}"
)

print(
    f"Zero/negative turnover values: "
    f"{len(nonpositive_turnover)}"
)

if turnover_values:

    numeric_values = [
        value
        for value, record
        in turnover_values
    ]

    print(
        f"Turnover min: "
        f"{min(numeric_values)}"
    )

    print(
        f"Turnover max: "
        f"{max(numeric_values)}"
    )

    print(
        f"Turnover median: "
        f"{percentile(numeric_values, 0.50):.4f}"
    )


print(
    f"\nPopulated rank_2021 values: "
    f"{len(rank2021_turnover_values)}"
)

print(
    f"Invalid populated rank_2021 values: "
    f"{len(invalid_rank2021_turnover)}"
)

if rank2021_turnover_values:

    print(
        f"rank_2021 min/max: "
        f"{min(rank2021_turnover_values)} / "
        f"{max(rank2021_turnover_values)}"
    )


print(
    f"\nPopulated employee values: "
    f"{len(employee_values)}"
)

print(
    f"Invalid employee values: "
    f"{len(invalid_employee)}"
)

print(
    f"Zero/negative employee values: "
    f"{len(nonpositive_employee)}"
)

if employee_values:

    employee_numbers = [
        value
        for value, record
        in employee_values
    ]

    print(
        f"Employee min: "
        f"{min(employee_numbers):,}"
    )

    print(
        f"Employee max: "
        f"{max(employee_numbers):,}"
    )

    print(
        f"Employee median: "
        f"{percentile(employee_numbers, 0.50):,.2f}"
    )


print(
    f"\nValid turnover source pages: "
    f"{len(turnover_pages)}"
)

print(
    f"Invalid turnover source pages: "
    f"{len(invalid_turnover_pages)}"
)

if turnover_pages:

    print(
        f"Turnover source page min/max: "
        f"{min(turnover_pages)} / "
        f"{max(turnover_pages)}"
    )


# ============================================================
# PART B - GDP NUMERIC DOMAIN CHECK
# ============================================================

print("\n" + "=" * 120)
print("PART B - GDP-PER-CAPITA NUMERIC DOMAINS")
print("=" * 120)


gdp_values = []
invalid_gdp = []
nonpositive_gdp = []

rank2021_gdp_values = []
invalid_rank2021_gdp = []

gdp_pages = []
invalid_gdp_pages = []


for record in gdp:

    value = parse_float(
        record[
            "turnover_gdp_per_capita_2023"
        ]
    )

    if value is None:
        invalid_gdp.append(
            record
        )
    else:
        gdp_values.append(
            (
                value,
                record
            )
        )

        if value <= 0:
            nonpositive_gdp.append(
                record
            )


    rank2021_raw = (
        record["rank_2021"].strip()
    )

    if rank2021_raw:

        rank2021 = parse_integer(
            rank2021_raw
        )

        if rank2021 is None:
            invalid_rank2021_gdp.append(
                record
            )
        else:
            rank2021_gdp_values.append(
                rank2021
            )


    page = parse_integer(
        record["source_pdf_page"]
    )

    if page is None:
        invalid_gdp_pages.append(
            record
        )
    else:
        gdp_pages.append(
            page
        )


print(
    f"Valid GDP ratio values: "
    f"{len(gdp_values)}"
)

print(
    f"Invalid GDP ratio values: "
    f"{len(invalid_gdp)}"
)

print(
    f"Zero/negative GDP ratio values: "
    f"{len(nonpositive_gdp)}"
)

if gdp_values:

    numeric_values = [
        value
        for value, record
        in gdp_values
    ]

    print(
        f"GDP ratio min: "
        f"{min(numeric_values):,.0f}"
    )

    print(
        f"GDP ratio max: "
        f"{max(numeric_values):,.0f}"
    )

    print(
        f"GDP ratio median: "
        f"{percentile(numeric_values, 0.50):,.2f}"
    )


print(
    f"\nPopulated GDP rank_2021 values: "
    f"{len(rank2021_gdp_values)}"
)

print(
    f"Invalid populated GDP rank_2021 values: "
    f"{len(invalid_rank2021_gdp)}"
)

if rank2021_gdp_values:

    print(
        f"GDP rank_2021 min/max: "
        f"{min(rank2021_gdp_values)} / "
        f"{max(rank2021_gdp_values)}"
    )


print(
    f"\nValid GDP source pages: "
    f"{len(gdp_pages)}"
)

print(
    f"Invalid GDP source pages: "
    f"{len(invalid_gdp_pages)}"
)

if gdp_pages:

    print(
        f"GDP source page min/max: "
        f"{min(gdp_pages)} / "
        f"{max(gdp_pages)}"
    )


# ============================================================
# PART C - RANK ORDER CONSISTENCY
# ============================================================

print("\n" + "=" * 120)
print("PART C - RANK ORDER CONSISTENCY")
print("=" * 120)


turnover_order_violations = (
    check_descending(
        turnover,
        "turnover_2023_usd_bn",
        parse_float,
    )
)

gdp_order_violations = (
    check_descending(
        gdp,
        "turnover_gdp_per_capita_2023",
        parse_float,
    )
)


print(
    "Turnover descending-order violations: "
    f"{len(turnover_order_violations)}"
)

for violation in (
    turnover_order_violations[:20]
):

    print(
        "  "
        f"rank {violation['previous_rank']} "
        f"value {violation['previous_value']} "
        f"-> rank {violation['current_rank']} "
        f"value {violation['current_value']}"
    )


print(
    "\nGDP-ratio descending-order violations: "
    f"{len(gdp_order_violations)}"
)

for violation in (
    gdp_order_violations[:20]
):

    print(
        "  "
        f"rank {violation['previous_rank']} "
        f"value {violation['previous_value']} "
        f"-> rank {violation['current_rank']} "
        f"value {violation['current_value']}"
    )


# ============================================================
# PART D - SOURCE PAGE DOMAIN / DISTRIBUTION
# ============================================================

print("\n" + "=" * 120)
print("PART D - SOURCE PAGE DOMAIN AND DISTRIBUTION")
print("=" * 120)


turnover_outside_expected_pages = [
    record
    for record in turnover
    if (
        parse_integer(
            record["source_pdf_page"]
        ) is not None
        and not (
            74
            <= parse_integer(
                record["source_pdf_page"]
            )
            <= 116
        )
    )
]


gdp_outside_expected_pages = [
    record
    for record in gdp
    if (
        parse_integer(
            record["source_pdf_page"]
        ) is not None
        and not (
            118
            <= parse_integer(
                record["source_pdf_page"]
            )
            <= 154
        )
    )
]


print(
    "Turnover rows outside expected "
    "pages 74-116: "
    f"{len(turnover_outside_expected_pages)}"
)

print(
    "GDP rows outside expected "
    "pages 118-154: "
    f"{len(gdp_outside_expected_pages)}"
)


turnover_page_counts = Counter(
    turnover_pages
)

gdp_page_counts = Counter(
    gdp_pages
)


print("\nTurnover rows per source page:")

for page, count in sorted(
    turnover_page_counts.items()
):
    print(
        f"  page {page}: {count}"
    )


print("\nGDP rows per source page:")

for page, count in sorted(
    gdp_page_counts.items()
):
    print(
        f"  page {page}: {count}"
    )


# ============================================================
# PART E - EXTREME VALUE REVIEW
#
# These are NOT errors.
# We print extremes so they can be reviewed if necessary.
# ============================================================

print("\n" + "=" * 120)
print("PART E - EXTREME VALUE REVIEW")
print("=" * 120)


print("\nTop 5 turnover values:")

for value, record in sorted(
    turnover_values,
    key=lambda item: item[0],
    reverse=True,
)[:5]:

    print(
        f"  rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"{value} USD bn"
    )


print("\nBottom 5 turnover values:")

for value, record in sorted(
    turnover_values,
    key=lambda item: item[0],
)[:5]:

    print(
        f"  rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"{value} USD bn"
    )


print("\nTop 5 GDP ratio values:")

for value, record in sorted(
    gdp_values,
    key=lambda item: item[0],
    reverse=True,
)[:5]:

    print(
        f"  rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"{value:,.0f}"
    )


print("\nBottom 5 GDP ratio values:")

for value, record in sorted(
    gdp_values,
    key=lambda item: item[0],
)[:5]:

    print(
        f"  rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"{value:,.0f}"
    )


print("\nSmallest 10 populated employee values:")

for value, record in sorted(
    employee_values,
    key=lambda item: item[0],
)[:10]:

    print(
        f"  rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"{value:,} | "
        f"{record['employee_measure_type']} | "
        f"{record['employee_reference_date']}"
    )


print("\nLargest 10 populated employee values:")

for value, record in sorted(
    employee_values,
    key=lambda item: item[0],
    reverse=True,
)[:10]:

    print(
        f"  rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"{value:,} | "
        f"{record['employee_measure_type']} | "
        f"{record['employee_reference_date']}"
    )


# ============================================================
# PART F - FINAL CHECK COUNTS
# ============================================================

print("\n" + "=" * 120)
print("PART F - FINAL CHECK COUNTS")
print("=" * 120)


checks = {
    "turnover_invalid_numeric":
        len(invalid_turnover),

    "turnover_nonpositive":
        len(nonpositive_turnover),

    "turnover_rank2021_invalid":
        len(invalid_rank2021_turnover),

    "employee_invalid_numeric":
        len(invalid_employee),

    "employee_nonpositive":
        len(nonpositive_employee),

    "turnover_invalid_source_page":
        len(invalid_turnover_pages),

    "gdp_invalid_numeric":
        len(invalid_gdp),

    "gdp_nonpositive":
        len(nonpositive_gdp),

    "gdp_rank2021_invalid":
        len(invalid_rank2021_gdp),

    "gdp_invalid_source_page":
        len(invalid_gdp_pages),

    "turnover_order_violations":
        len(turnover_order_violations),

    "gdp_order_violations":
        len(gdp_order_violations),

    "turnover_rows_outside_expected_pages":
        len(turnover_outside_expected_pages),

    "gdp_rows_outside_expected_pages":
        len(gdp_outside_expected_pages),
}


for name, count in checks.items():

    print(
        f"{name:<45} "
        f"{count}"
    )


print("\n" + "=" * 120)
print(
    "PHASE 3 - STEP 18 DIAGNOSTIC SUMMARY"
)
print("=" * 120)

print(
    "Core numeric fields, rank ordering, "
    "source-page domains, and extreme values "
    "were reviewed."
)

print(
    "Extreme values are review signals only "
    "and were not treated as errors."
)

print(
    "No value was corrected."
)

print(
    "No raw or extracted dataset was modified."
)

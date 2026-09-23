from pathlib import Path
import csv

# ============================================================
# WCM PHASE 4 - STEP 01
# Define Cleaning and Standardisation Schema
#
# Purpose:
#   Define the structure of the cleaned WCM datasets before
#   changing or standardising any value.
#
# IMPORTANT:
#   - Raw CSV files are read only.
#   - No cleaned CSV is created yet.
#   - No raw value is overwritten.
#   - This step defines what Phase 4 intends to standardise.
# ============================================================

TURNOVER_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_raw.csv"
)

GDP_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_gdp_per_capita_raw.csv"
)


def read_header(path):
    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        reader = csv.reader(file)
        return next(reader)


print("=" * 120)
print(
    "WCM PHASE 4 - STEP 01 - "
    "DEFINE CLEANING AND STANDARDISATION SCHEMA"
)
print("=" * 120)

print("\nSOURCE FILE CHECK")

print(
    f"Turnover CSV exists: {TURNOVER_CSV.exists()}"
)

print(
    f"GDP CSV exists:      {GDP_CSV.exists()}"
)

if not TURNOVER_CSV.exists():
    raise SystemExit(
        "FAIL - TURNOVER RAW CSV NOT FOUND"
    )

if not GDP_CSV.exists():
    raise SystemExit(
        "FAIL - GDP RAW CSV NOT FOUND"
    )


turnover_columns = read_header(
    TURNOVER_CSV
)

gdp_columns = read_header(
    GDP_CSV
)


print("\n" + "=" * 120)
print("PART A - CURRENT RAW SCHEMAS")
print("=" * 120)

print("\nTURNOVER RAW COLUMNS")

for index, column in enumerate(
    turnover_columns,
    start=1
):
    print(
        f"{index:>2}. {column}"
    )


print("\nGDP RAW COLUMNS")

for index, column in enumerate(
    gdp_columns,
    start=1
):
    print(
        f"{index:>2}. {column}"
    )


# ============================================================
# Proposed additions
#
# These do NOT overwrite raw fields.
# ============================================================

turnover_additions = [
    (
        "organisation_name_standardised",
        "Controlled organisation-name standardisation "
        "for matching; preserve organisation raw value."
    ),
    (
        "organisation_match_key",
        "Technical matching key for controlled joins "
        "between WCM rankings."
    ),
    (
        "country_standardised",
        "Standardised country name while preserving "
        "the raw country value."
    ),
    (
        "economic_activity_standardised",
        "WCM-consistent standardised activity/sector "
        "without overwriting raw activity."
    ),
    (
        "type_standardised",
        "Standardised organisation-type formatting."
    ),
    (
        "employee_reference_date_standardised",
        "Standardised point date only when the source "
        "supports an unambiguous valid date."
    ),
    (
        "employee_reference_period_raw_type",
        "Classify whether employee reference information "
        "is a point date, reporting period, missing, "
        "or invalid source date."
    ),
    (
        "employee_reference_date_quality_flag",
        "Explicit quality flag for employee date values."
    ),
    (
        "employee_measure_type_standardised",
        "Standardised Headcount/FTE label while keeping "
        "the distinction between the two measures."
    ),
    (
        "employee_data_source_standardised",
        "Standardise source-label formatting such as "
        "Existing list versus existing list."
    ),
    (
        "employee_data_availability_flag",
        "Identify COMPLETE versus MISSING employee sets."
    ),
    (
        "source_quality_flag",
        "General row-level flag for confirmed source "
        "anomalies requiring analytical caution."
    ),
]


gdp_additions = [
    (
        "organisation_name_standardised",
        "Controlled organisation-name standardisation "
        "for matching; preserve organisation raw value."
    ),
    (
        "organisation_match_key",
        "Technical matching key for controlled joins "
        "between WCM rankings."
    ),
    (
        "country_standardised",
        "Standardised country name while preserving "
        "the raw country value."
    ),
    (
        "economic_activity_standardised",
        "Standardised activity for analysis while "
        "preserving source-level raw values."
    ),
    (
        "economic_activity_quality_flag",
        "Flag confirmed source anomalies such as "
        "Royal London and Ethias raw ICMIF activity."
    ),
    (
        "type_standardised",
        "Standardised organisation-type formatting."
    ),
    (
        "source_standardised",
        "Standardised source-label formatting."
    ),
    (
        "source_quality_flag",
        "General row-level flag for confirmed source "
        "anomalies requiring analytical caution."
    ),
]


print("\n" + "=" * 120)
print("PART B - PROPOSED TURNOVER CLEANED FIELDS")
print("=" * 120)

for index, (field, reason) in enumerate(
    turnover_additions,
    start=1
):
    print(
        f"\n{index:>2}. {field}"
    )
    print(
        f"    Reason: {reason}"
    )


print("\n" + "=" * 120)
print("PART C - PROPOSED GDP CLEANED FIELDS")
print("=" * 120)

for index, (field, reason) in enumerate(
    gdp_additions,
    start=1
):
    print(
        f"\n{index:>2}. {field}"
    )
    print(
        f"    Reason: {reason}"
    )


print("\n" + "=" * 120)
print("PART D - PHASE 3 EVIDENCE -> PHASE 4 TREATMENT")
print("=" * 120)

rules = [
    (
        "USA / United States of America",
        "Standardise country representation; "
        "preserve raw country."
    ),
    (
        "Producer+Consumer/ User",
        "Standardise spacing only; preserve raw type."
    ),
    (
        "Existing list / existing list",
        "Standardise capitalisation only; "
        "preserve raw employee source."
    ),
    (
        "Organisation punctuation/spacing variants",
        "Create matching key; do not overwrite raw name."
    ),
    (
        "Short-name / long-name variants",
        "Use only source-validated matching evidence; "
        "do not use unrestricted fuzzy replacement."
    ),
    (
        "31/9/2023",
        "Flag INVALID_SOURCE_DATE; "
        "do not invent a corrected date."
    ),
    (
        "2022-2023 / 2023/2024 / 2022/2023",
        "Classify as REPORTING_PERIOD rather than "
        "forcing into a point-date format."
    ),
    (
        "Headcount / FTE",
        "Preserve as distinct measures."
    ),
    (
        "Royal London / Ethias GDP activity = ICMIF",
        "Preserve raw ICMIF; create standardised "
        "Insurance value with explicit source-anomaly flag."
    ),
    (
        "Turnover summary classification discrepancy",
        "Do not alter detailed raw classifications; "
        "retain as documented unresolved source limitation."
    ),
    (
        "Missing employee fields",
        "Flag availability; do not impute."
    ),
]


for index, (issue, treatment) in enumerate(
    rules,
    start=1
):
    print(
        f"\n{index:>2}. ISSUE: {issue}"
    )
    print(
        f"    TREATMENT: {treatment}"
    )


print("\n" + "=" * 120)
print("PART E - NON-NEGOTIABLE CLEANING RULES")
print("=" * 120)

non_negotiable = [
    "Raw CSV files remain unchanged.",
    "Raw source fields remain present in cleaned outputs.",
    "Standardised values are stored in separate fields.",
    "No missing employee values are imputed.",
    "No invalid source date is silently corrected.",
    "No unrestricted fuzzy organisation-name merge is allowed.",
    "Headcount and FTE remain distinguishable.",
    "Source-level anomalies receive explicit quality flags.",
    "Unresolved turnover classification discrepancy is not forced to reconcile.",
]


for index, rule in enumerate(
    non_negotiable,
    start=1
):
    print(
        f"{index:>2}. {rule}"
    )


print("\n" + "=" * 120)
print("PHASE 4 - STEP 01 SUMMARY")
print("=" * 120)

print(
    f"Turnover raw fields: "
    f"{len(turnover_columns)}"
)

print(
    f"Proposed turnover added fields: "
    f"{len(turnover_additions)}"
)

print(
    f"Expected turnover cleaned fields: "
    f"{len(turnover_columns) + len(turnover_additions)}"
)

print(
    f"\nGDP raw fields: "
    f"{len(gdp_columns)}"
)

print(
    f"Proposed GDP added fields: "
    f"{len(gdp_additions)}"
)

print(
    f"Expected GDP cleaned fields: "
    f"{len(gdp_columns) + len(gdp_additions)}"
)

print(
    "\nNo raw or cleaned dataset was modified."
)

print(
    "STEP 01 RESULT: SCHEMA DEFINITION COMPLETE"
)

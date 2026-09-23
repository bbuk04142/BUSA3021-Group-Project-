from pathlib import Path
from collections import Counter, defaultdict
import csv


# ============================================================
# WCM PHASE 4 - STEP 03
# Validate Categorical Standardisation Rules
#
# Purpose:
#   Inspect categorical values across both raw WCM datasets
#   before any cleaning transformation is performed.
#
# Checks:
#   1. Organisation type
#   2. Data-source labels
#   3. Economic activity
#   4. Case/whitespace variants
#   5. Known Phase 3 anomalies
#
# IMPORTANT:
#   - Raw files are read only.
#   - No cleaned dataset is created.
#   - No raw value is changed.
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
    ) as file:

        return list(
            csv.DictReader(file)
        )


def count_values(rows, field):

    return Counter(
        row[field].strip()
        for row in rows
        if row[field].strip()
    )


def find_case_whitespace_variants(values):

    groups = defaultdict(list)

    for value in values:

        key = " ".join(
            value.lower().split()
        )

        groups[key].append(value)

    return {
        key: sorted(set(group))
        for key, group in groups.items()
        if len(set(group)) > 1
    }


def print_counts(title, counts):

    print("\n" + title)

    for value, count in sorted(
        counts.items(),
        key=lambda item: (
            item[0].lower(),
            item[0]
        )
    ):
        print(
            f"{value} | {count}"
        )


turnover = load_csv(
    TURNOVER_CSV
)

gdp = load_csv(
    GDP_CSV
)


print("=" * 120)
print(
    "WCM PHASE 4 - STEP 03 - "
    "VALIDATE CATEGORICAL STANDARDISATION RULES"
)
print("=" * 120)

print(
    f"\nTurnover rows: {len(turnover)}"
)

print(
    f"GDP rows:      {len(gdp)}"
)


# ============================================================
# PART A - TYPE VALUES
# ============================================================

print("\n" + "=" * 120)
print("PART A - ORGANISATION TYPE VALUES")
print("=" * 120)


turnover_type = count_values(
    turnover,
    "type"
)

gdp_type = count_values(
    gdp,
    "type"
)


print_counts(
    "TURNOVER TYPE VALUES",
    turnover_type
)

print_counts(
    "GDP TYPE VALUES",
    gdp_type
)


all_type_values = (
    set(turnover_type)
    | set(gdp_type)
)


type_variants = (
    find_case_whitespace_variants(
        all_type_values
    )
)


print(
    "\nCase/whitespace-only type "
    f"variant groups: {len(type_variants)}"
)

if type_variants:

    for key, values in type_variants.items():

        print(
            f"\nComparison key: {key}"
        )

        for value in values:
            print(
                f"  - {value}"
            )

else:

    print("None detected.")


print(
    "\nKnown formatting candidate:"
)

candidate = "Producer+Consumer/ User"

print(
    f"{candidate}: "
    f"turnover={turnover_type.get(candidate, 0)}, "
    f"gdp={gdp_type.get(candidate, 0)}"
)


# ============================================================
# PART B - SOURCE VALUES
# ============================================================

print("\n" + "=" * 120)
print("PART B - DATA SOURCE VALUES")
print("=" * 120)


turnover_economic_source = count_values(
    turnover,
    "economic_data_source"
)

turnover_employee_source = count_values(
    turnover,
    "employee_data_source"
)

gdp_source = count_values(
    gdp,
    "source"
)


print_counts(
    "TURNOVER ECONOMIC DATA SOURCE",
    turnover_economic_source
)

print_counts(
    "TURNOVER EMPLOYEE DATA SOURCE",
    turnover_employee_source
)

print_counts(
    "GDP SOURCE",
    gdp_source
)


all_source_values = (
    set(turnover_economic_source)
    | set(turnover_employee_source)
    | set(gdp_source)
)


source_variants = (
    find_case_whitespace_variants(
        all_source_values
    )
)


print(
    "\nCase/whitespace-only source "
    f"variant groups: {len(source_variants)}"
)

if source_variants:

    for key, values in source_variants.items():

        print(
            f"\nComparison key: {key}"
        )

        for value in values:
            print(
                f"  - {value}"
            )

else:

    print("None detected.")


print(
    "\nKnown employee-source candidate:"
)

for value in [
    "Existing list",
    "existing list",
]:

    print(
        f"{value}: "
        f"{turnover_employee_source.get(value, 0)}"
    )


# ============================================================
# PART C - ECONOMIC ACTIVITY VALUES
# ============================================================

print("\n" + "=" * 120)
print("PART C - ECONOMIC ACTIVITY VALUES")
print("=" * 120)


turnover_activity = count_values(
    turnover,
    "economic_activity"
)

gdp_activity = count_values(
    gdp,
    "economic_activity"
)


print_counts(
    "TURNOVER ECONOMIC ACTIVITY",
    turnover_activity
)

print_counts(
    "GDP ECONOMIC ACTIVITY",
    gdp_activity
)


all_activity_values = (
    set(turnover_activity)
    | set(gdp_activity)
)


activity_variants = (
    find_case_whitespace_variants(
        all_activity_values
    )
)


print(
    "\nCase/whitespace-only activity "
    f"variant groups: {len(activity_variants)}"
)

if activity_variants:

    for key, values in activity_variants.items():

        print(
            f"\nComparison key: {key}"
        )

        for value in values:
            print(
                f"  - {value}"
            )

else:

    print("None detected.")


# ============================================================
# PART D - KNOWN ICMIF ANOMALY
# ============================================================

print("\n" + "=" * 120)
print("PART D - GDP ICMIF ACTIVITY CHECK")
print("=" * 120)


icmif_rows = [
    row
    for row in gdp
    if row["economic_activity"].strip()
    == "ICMIF"
]


print(
    f"\nGDP rows with economic_activity=ICMIF: "
    f"{len(icmif_rows)}"
)


for row in icmif_rows:

    print(
        f"rank={row['rank_2023']} | "
        f"organisation={row['organisation']} | "
        f"country={row['country']} | "
        f"type={row['type']} | "
        f"source={row['source']} | "
        f"PDF page={row['source_pdf_page']}"
    )


# ============================================================
# PART E - PROPOSED RULES
# ============================================================

print("\n" + "=" * 120)
print("PART E - CURRENT EVIDENCE-SUPPORTED RULES")
print("=" * 120)


print(
    "\nTYPE STANDARDISATION"
)

print(
    "Producer+Consumer/ User"
    " -> Producer+Consumer/User"
)

print(
    "\nThis is formatting standardisation only."
)

print(
    "Raw type remains unchanged."
)


print(
    "\nSOURCE STANDARDISATION"
)

print(
    "existing list"
    " -> Existing list"
)

print(
    "\nThis is capitalisation standardisation only."
)

print(
    "Raw source remains unchanged."
)


print(
    "\nECONOMIC ACTIVITY"
)

print(
    "No general raw activity replacement is approved "
    "in this step."
)

print(
    "Fishing, Housing, Industry and Utilities remain "
    "their source-level detailed values."
)

print(
    "Published-summary grouping must be represented "
    "separately if needed."
)

print(
    "\nGDP ICMIF rows are treated separately because "
    "Phase 3 source validation identified them as "
    "source-level activity anomalies."
)

print(
    "Raw ICMIF values must remain preserved."
)


# ============================================================
# PART F - EXPECTED FUTURE TREATMENT
# ============================================================

print("\n" + "=" * 120)
print("PART F - EXPECTED CLEANING DESIGN")
print("=" * 120)


future_rules = [
    (
        "type_standardised",
        "Correct formatting-only type variants."
    ),
    (
        "employee_data_source_standardised",
        "Correct formatting/capitalisation-only "
        "employee-source variants."
    ),
    (
        "economic_activity_standardised",
        "Preserve detailed WCM activity unless a "
        "specific source-supported anomaly exists."
    ),
    (
        "economic_activity_quality_flag",
        "Flag confirmed source anomalies rather than "
        "silently replacing raw evidence."
    ),
]


for field, rule in future_rules:

    print(
        f"\n{field}"
    )

    print(
        f"  {rule}"
    )


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 120)
print("PHASE 4 - STEP 03 SUMMARY")
print("=" * 120)


print(
    f"Combined unique type labels: "
    f"{len(all_type_values)}"
)

print(
    f"Combined unique source labels: "
    f"{len(all_source_values)}"
)

print(
    f"Combined unique activity labels: "
    f"{len(all_activity_values)}"
)

print(
    f"GDP ICMIF anomaly rows: "
    f"{len(icmif_rows)}"
)

print(
    "\nNo raw value was modified."
)

print(
    "No cleaned dataset was created."
)

print(
    "STEP 03 RESULT: "
    "CATEGORICAL RULE REVIEW COMPLETE"
)

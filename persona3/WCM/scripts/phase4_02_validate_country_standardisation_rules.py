from pathlib import Path
from collections import Counter
import csv

# ============================================================
# WCM PHASE 4 - STEP 02
# Validate Country Standardisation Rules
#
# Purpose:
#   Inspect country values across both raw WCM datasets and
#   define only evidence-supported country standardisation.
#
# IMPORTANT:
#   - Raw CSV files are read only.
#   - No cleaned CSV is created.
#   - No country value is changed in this step.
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
        return list(csv.DictReader(file))


def country_counts(rows):
    return Counter(
        row["country"].strip()
        for row in rows
        if row["country"].strip()
    )


turnover = load_csv(TURNOVER_CSV)
gdp = load_csv(GDP_CSV)

turnover_counts = country_counts(turnover)
gdp_counts = country_counts(gdp)

all_countries = sorted(
    set(turnover_counts)
    | set(gdp_counts)
)


print("=" * 120)
print(
    "WCM PHASE 4 - STEP 02 - "
    "VALIDATE COUNTRY STANDARDISATION RULES"
)
print("=" * 120)

print(f"\nTurnover rows: {len(turnover)}")
print(f"GDP rows:      {len(gdp)}")

print("\n" + "=" * 120)
print("PART A - COUNTRY VALUES ACROSS BOTH DATASETS")
print("=" * 120)

print(
    f"\nUnique turnover country values: "
    f"{len(turnover_counts)}"
)

print(
    f"Unique GDP country values: "
    f"{len(gdp_counts)}"
)

print(
    f"Combined unique raw country values: "
    f"{len(all_countries)}"
)

print(
    "\nCOUNTRY"
    " | TURNOVER COUNT"
    " | GDP COUNT"
)

for country in all_countries:
    print(
        f"{country}"
        f" | {turnover_counts.get(country, 0)}"
        f" | {gdp_counts.get(country, 0)}"
    )


# ============================================================
# Known evidence-supported semantic equivalence
# ============================================================

USA_VARIANTS = {
    "USA",
    "United States of America",
}


print("\n" + "=" * 120)
print("PART B - KNOWN COUNTRY VARIANT CHECK")
print("=" * 120)

for value in sorted(USA_VARIANTS):

    print(
        f"{value}: "
        f"turnover={turnover_counts.get(value, 0)}, "
        f"gdp={gdp_counts.get(value, 0)}"
    )


usa_rows = []

for dataset_name, rows in [
    ("TURNOVER", turnover),
    ("GDP", gdp),
]:

    for row in rows:

        if row["country"].strip() in USA_VARIANTS:

            usa_rows.append(
                (
                    dataset_name,
                    row["rank_2023"],
                    row["organisation"],
                    row["country"].strip(),
                    row["source_pdf_page"],
                )
            )


print("\nRows using USA variants:")

for (
    dataset_name,
    rank,
    organisation,
    country,
    page,
) in usa_rows:

    print(
        f"{dataset_name:<8} | "
        f"rank {rank:<3} | "
        f"{organisation} | "
        f"{country} | "
        f"PDF page {page}"
    )


# ============================================================
# Check simple case / whitespace duplicates
# ============================================================

print("\n" + "=" * 120)
print("PART C - CASE / WHITESPACE VARIANT CHECK")
print("=" * 120)


normalised_groups = {}

for country in all_countries:

    key = " ".join(
        country.lower().split()
    )

    normalised_groups.setdefault(
        key,
        []
    ).append(country)


variant_groups = {
    key: values
    for key, values
    in normalised_groups.items()
    if len(values) > 1
}


print(
    f"Case/whitespace variant groups: "
    f"{len(variant_groups)}"
)

if variant_groups:

    for key, values in variant_groups.items():

        print(
            f"\nComparison key: {key}"
        )

        for value in values:
            print(
                f"  - {value}"
            )

else:

    print(
        "None detected."
    )


# ============================================================
# Proposed controlled mapping
# ============================================================

print("\n" + "=" * 120)
print("PART D - PROPOSED CONTROLLED COUNTRY MAPPING")
print("=" * 120)


country_mapping = {
    "USA": "United States",
    "United States of America": "United States",
}


for raw_value, standard_value in (
    country_mapping.items()
):

    total_count = (
        turnover_counts.get(
            raw_value,
            0
        )
        +
        gdp_counts.get(
            raw_value,
            0
        )
    )

    print(
        f"{raw_value}"
        f" -> {standard_value}"
        f" | rows affected across both datasets: "
        f"{total_count}"
    )


unmapped_countries = [
    country
    for country in all_countries
    if country not in country_mapping
]


print(
    f"\nOther raw country values retained "
    f"unchanged at this stage: "
    f"{len(unmapped_countries)}"
)


for country in unmapped_countries:
    print(
        f"  {country} -> {country}"
    )


print("\n" + "=" * 120)
print("PART E - VALIDATION RULE")
print("=" * 120)

print(
    "Only the following semantic country "
    "standardisation is currently proposed:"
)

print(
    "  USA -> United States"
)

print(
    "  United States of America -> United States"
)

print(
    "\nAll other country labels remain unchanged "
    "unless later evidence supports another mapping."
)

print(
    "\nThe original country field will remain "
    "available in cleaned datasets."
)


print("\n" + "=" * 120)
print("PHASE 4 - STEP 02 SUMMARY")
print("=" * 120)

print(
    f"Combined raw country labels reviewed: "
    f"{len(all_countries)}"
)

print(
    f"Controlled mappings proposed: "
    f"{len(country_mapping)}"
)

print(
    "No raw value was modified."
)

print(
    "No cleaned dataset was created."
)

print(
    "STEP 02 RESULT: COUNTRY RULE REVIEW COMPLETE"
)

from pathlib import Path
import pandas as pd

print("=" * 92)
print("WCM PHASE 5 - STEP 01")
print("CLEANED DATA INVENTORY FOR PERSONA 3 FEASIBILITY")
print("=" * 92)

turnover_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_cleaned.csv"
)

gdp_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv"
)

turnover = pd.read_csv(turnover_path, dtype=str)
gdp = pd.read_csv(gdp_path, dtype=str)

print("\n[1] DATASET STRUCTURE")
print(f"Turnover dataset: {len(turnover)} rows x {len(turnover.columns)} columns")
print(f"GDP dataset:      {len(gdp)} rows x {len(gdp.columns)} columns")

print("\n[2] TURNOVER CLEANED DATASET FIELDS")

for i, column in enumerate(turnover.columns, start=1):
    non_missing = turnover[column].notna().sum()
    unique = turnover[column].dropna().nunique()

    print(
        f"{i:02d}. {column:<45} "
        f"non-missing={non_missing:<3} "
        f"unique={unique}"
    )

print("\n[3] GDP CLEANED DATASET FIELDS")

for i, column in enumerate(gdp.columns, start=1):
    non_missing = gdp[column].notna().sum()
    unique = gdp[column].dropna().nunique()

    print(
        f"{i:02d}. {column:<45} "
        f"non-missing={non_missing:<3} "
        f"unique={unique}"
    )

print("\n[4] STANDARDISED ECONOMIC ACTIVITY VALUES")

print("\nTurnover:")
for value, count in (
    turnover["economic_activity_standardised"]
    .value_counts(dropna=False)
    .items()
):
    print(f"  {value}: {count}")

print("\nGDP:")
for value, count in (
    gdp["economic_activity_standardised"]
    .value_counts(dropna=False)
    .items()
):
    print(f"  {value}: {count}")

print("\n[5] COUNTRY COVERAGE")

print(
    "Turnover standardised countries:",
    turnover["country_standardised"].nunique(dropna=True)
)

print(
    "GDP standardised countries:",
    gdp["country_standardised"].nunique(dropna=True)
)

print("\nAustralia rows:")

turnover_aus = turnover[
    turnover["country_standardised"].eq("Australia")
]

gdp_aus = gdp[
    gdp["country_standardised"].eq("Australia")
]

print(f"Turnover Australia rows: {len(turnover_aus)}")
print(f"GDP Australia rows:      {len(gdp_aus)}")

if len(turnover_aus):
    print("\nTurnover Australian organisations:")
    print(
        turnover_aus[
            [
                "rank_2023",
                "organisation",
                "economic_activity_standardised",
                "type_standardised",
                "turnover_2023_usd_bn",
                "employees_2023",
            ]
        ].to_string(index=False)
    )

if len(gdp_aus):
    print("\nGDP Australian organisations:")
    print(
        gdp_aus[
            [
                "rank_2023",
                "organisation",
                "economic_activity_standardised",
                "type_standardised",
                "turnover_gdp_per_capita_2023",
            ]
        ].to_string(index=False)
    )

print("\n[6] PERSONA 3 REQUIREMENT KEYWORD FIELD SEARCH")

requirements = {
    "state_or_subnational_location": [
        "state", "territory", "location", "postcode"
    ],
    "occupation": [
        "occupation", "anzsco", "job", "role"
    ],
    "shortage": [
        "shortage", "shortage_severity"
    ],
    "employment_growth_or_projection": [
        "growth", "projection", "forecast", "demand"
    ],
    "training_driver": [
        "training", "skill_gap"
    ],
    "suitability_driver": [
        "suitability"
    ],
    "retention_driver": [
        "retention", "turnover_rate"
    ],
    "organisation_count_or_identity": [
        "organisation", "organisation_name"
    ],
    "economic_significance": [
        "turnover_2023_usd_bn",
        "turnover_gdp_per_capita_2023"
    ],
    "sector_or_activity": [
        "economic_activity"
    ],
}

all_columns = sorted(
    set(turnover.columns).union(set(gdp.columns))
)

for requirement, keywords in requirements.items():

    matches = [
        column
        for column in all_columns
        if any(
            keyword.lower() in column.lower()
            for keyword in keywords
        )
    ]

    print(f"\n{requirement}:")
    if matches:
        for match in matches:
            print(f"  {match}")
    else:
        print("  NO MATCHING FIELD NAME FOUND")

print("\n" + "=" * 92)
print("STEP 01 INVENTORY COMPLETE")
print("=" * 92)

print("\nRead-only inspection:")
print("- No raw dataset was modified.")
print("- No cleaned dataset was modified.")
print("- No feasibility classification was assigned yet.")
print("- No external dataset was assumed.")

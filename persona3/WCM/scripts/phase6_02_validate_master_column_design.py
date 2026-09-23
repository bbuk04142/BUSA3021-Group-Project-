from pathlib import Path
import pandas as pd

print("=" * 108)
print("WCM PHASE 6 - STEP 02")
print("ANALYSIS MASTER COLUMN DESIGN VALIDATION")
print("=" * 108)

turnover_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_cleaned.csv"
)

gdp_path = Path(
    "persona3/WCM/cleaned_data/"
    "wcm_top300_turnover_gdp_per_capita_cleaned.csv"
)

turnover = pd.read_csv(turnover_path)
gdp = pd.read_csv(gdp_path)

assert len(turnover) == 300
assert len(gdp) == 300

print("\n[1] CURRENT CLEANED SCHEMAS")

print("\nTURNOVER CLEANED COLUMNS:")
for i, col in enumerate(turnover.columns, start=1):
    print(f"{i:02d}. {col}")

print("\nGDP CLEANED COLUMNS:")
for i, col in enumerate(gdp.columns, start=1):
    print(f"{i:02d}. {col}")

# ------------------------------------------------------------------
# Shared columns
# ------------------------------------------------------------------

print("\n[2] SHARED COLUMN NAMES")

shared = [
    col
    for col in turnover.columns
    if col in gdp.columns
]

for col in shared:
    print(f"- {col}")

print(f"\nShared column count: {len(shared)}")

# ------------------------------------------------------------------
# Dataset-specific columns
# ------------------------------------------------------------------

print("\n[3] TURNOVER-ONLY COLUMN NAMES")

turnover_only_columns = [
    col
    for col in turnover.columns
    if col not in gdp.columns
]

for col in turnover_only_columns:
    print(f"- {col}")

print(f"\nTurnover-only column count: {len(turnover_only_columns)}")

print("\n[4] GDP-ONLY COLUMN NAMES")

gdp_only_columns = [
    col
    for col in gdp.columns
    if col not in turnover.columns
]

for col in gdp_only_columns:
    print(f"- {col}")

print(f"\nGDP-only column count: {len(gdp_only_columns)}")

# ------------------------------------------------------------------
# Validate candidate unified descriptive fields
# ------------------------------------------------------------------

print("\n[5] CANDIDATE UNIFIED FIELD VALIDATION")

candidate_unified = [
    "country_standardised",
    "economic_activity_standardised",
    "type_standardised",
]

matched = turnover.merge(
    gdp,
    on="organisation_match_key",
    how="inner",
    suffixes=("_turnover", "_gdp"),
    validate="one_to_one",
)

for field in candidate_unified:

    t = f"{field}_turnover"
    g = f"{field}_gdp"

    mismatch = (
        matched[t].fillna("").astype(str).str.strip()
        !=
        matched[g].fillna("").astype(str).str.strip()
    ).sum()

    print(
        f"{field}: "
        f"matched rows={len(matched)}, "
        f"mismatches={mismatch}"
    )

    assert mismatch == 0

print("Candidate unified descriptive fields: PASS")

# ------------------------------------------------------------------
# Organisation display-name assessment
# ------------------------------------------------------------------

print("\n[6] ORGANISATION DISPLAY-NAME ASSESSMENT")

name_mismatch = (
    matched["organisation_name_standardised_turnover"]
    .fillna("")
    .astype(str)
    .str.strip()
    !=
    matched["organisation_name_standardised_gdp"]
    .fillna("")
    .astype(str)
    .str.strip()
)

print(
    "Standardised organisation-name mismatches among matched rows:",
    int(name_mismatch.sum())
)

if name_mismatch.sum() > 0:

    cols = [
        "organisation_turnover",
        "organisation_gdp",
        "organisation_name_standardised_turnover",
        "organisation_name_standardised_gdp",
        "organisation_match_key",
    ]

    print(
        matched.loc[name_mismatch, cols]
        .to_string(index=False)
    )

# ------------------------------------------------------------------
# Candidate master field groups
# ------------------------------------------------------------------

print("\n[7] PROPOSED MASTER FIELD GROUPS")

identity_fields = [
    "organisation_match_key",
    "organisation_name",
    "country_standardised",
    "economic_activity_standardised",
    "type_standardised",
    "ranking_membership",
]

turnover_fields = [
    "turnover_rank_2023",
    "turnover_rank_2021",
    "turnover_2023_usd_bn",
    "turnover_economic_data_source",
    "employees_2023",
    "employee_reference_date_raw",
    "employee_reference_date_standardised",
    "employee_reference_period_raw_type",
    "employee_reference_date_quality_flag",
    "employee_measure_type_standardised",
    "employee_data_source_standardised",
    "employee_data_availability_flag",
    "turnover_source_quality_flag",
    "turnover_source_pdf_page",
]

gdp_fields = [
    "gdp_rank_2023",
    "gdp_rank_2021",
    "turnover_gdp_per_capita_2023",
    "gdp_source_standardised",
    "gdp_economic_activity_quality_flag",
    "gdp_source_quality_flag",
    "gdp_source_pdf_page",
]

print("\nIDENTITY / UNIFIED:")
for col in identity_fields:
    print(f"- {col}")

print("\nTURNOVER-SPECIFIC:")
for col in turnover_fields:
    print(f"- {col}")

print("\nGDP-RANKING-SPECIFIC:")
for col in gdp_fields:
    print(f"- {col}")

print(
    "\nProposed master column count:",
    len(identity_fields)
    + len(turnover_fields)
    + len(gdp_fields)
)

# ------------------------------------------------------------------
# Check that proposed source fields can actually be constructed
# ------------------------------------------------------------------

print("\n[8] SOURCE-FIELD CONSTRUCTABILITY")

required_turnover_source_fields = [
    "rank_2023",
    "rank_2021",
    "turnover_2023_usd_bn",
    "economic_data_source",
    "employees_2023",
    "employee_reference_date",
    "employee_reference_date_standardised",
    "employee_reference_period_raw_type",
    "employee_reference_date_quality_flag",
    "employee_measure_type_standardised",
    "employee_data_source_standardised",
    "employee_data_availability_flag",
    "source_quality_flag",
    "source_pdf_page",
]

required_gdp_source_fields = [
    "rank_2023",
    "rank_2021",
    "turnover_gdp_per_capita_2023",
    "source_standardised",
    "economic_activity_quality_flag",
    "source_quality_flag",
    "source_pdf_page",
]

missing_turnover = [
    col for col in required_turnover_source_fields
    if col not in turnover.columns
]

missing_gdp = [
    col for col in required_gdp_source_fields
    if col not in gdp.columns
]

print(f"Missing turnover source fields: {len(missing_turnover)}")
for col in missing_turnover:
    print(f"  MISSING: {col}")

print(f"Missing GDP source fields: {len(missing_gdp)}")
for col in missing_gdp:
    print(f"  MISSING: {col}")

assert not missing_turnover
assert not missing_gdp

print("Proposed source fields constructable: PASS")

# ------------------------------------------------------------------
# Raw-value preservation assessment
# ------------------------------------------------------------------

print("\n[9] RAW / STANDARDISED TRACEABILITY")

traceability_pairs = [
    (
        "country",
        "country_standardised",
        turnover,
        "Turnover country"
    ),
    (
        "economic_activity",
        "economic_activity_standardised",
        turnover,
        "Turnover economic activity"
    ),
    (
        "type",
        "type_standardised",
        turnover,
        "Turnover type"
    ),
    (
        "employee_reference_date",
        "employee_reference_date_standardised",
        turnover,
        "Employee reference date"
    ),
    (
        "employee_data_source",
        "employee_data_source_standardised",
        turnover,
        "Employee data source"
    ),
    (
        "country",
        "country_standardised",
        gdp,
        "GDP country"
    ),
    (
        "economic_activity",
        "economic_activity_standardised",
        gdp,
        "GDP economic activity"
    ),
    (
        "type",
        "type_standardised",
        gdp,
        "GDP type"
    ),
    (
        "source",
        "source_standardised",
        gdp,
        "GDP source"
    ),
]

for raw_col, std_col, df, label in traceability_pairs:

    raw_exists = raw_col in df.columns
    std_exists = std_col in df.columns

    print(
        f"{label}: "
        f"raw={'YES' if raw_exists else 'NO'}, "
        f"standardised={'YES' if std_exists else 'NO'}"
    )

    assert raw_exists
    assert std_exists

print("Raw/standardised traceability available in cleaned inputs: PASS")

# ------------------------------------------------------------------
# Final assessment
# ------------------------------------------------------------------

print("\n[10] STEP 02 ASSESSMENT")

print(
    "The cleaned datasets contain the fields required to construct "
    "a compact analysis master while preserving source traceability."
)

print(
    "\nThe master should NOT simply contain every cleaned column "
    "with turnover/GDP suffixes."
)

print(
    "\nRecommended design:"
)

print(
    "- one row per source-supported organisation;"
)

print(
    "- one organisation match key;"
)

print(
    "- one analyst-friendly organisation display name;"
)

print(
    "- unified standardised country/activity/type where validated;"
)

print(
    "- separate turnover-ranking and GDP-ranking measures;"
)

print(
    "- explicit ranking-membership indicator;"
)

print(
    "- retain important source, employee and quality fields;"
)

print(
    "- keep full cleaned datasets as the detailed provenance layer."
)

print(
    "\nIMPORTANT: organisation display-name construction still depends "
    "on the result printed in Section [6]."
)

print("\n" + "=" * 108)
print("PHASE 6 STEP 02 COLUMN DESIGN VALIDATION COMPLETE")
print("=" * 108)

print("\nRead-only:")
print("- No master CSV was created.")
print("- Cleaned datasets were not modified.")
print("- Feasibility outputs were not modified.")
print("- PROCESS_LOG.md was not modified.")

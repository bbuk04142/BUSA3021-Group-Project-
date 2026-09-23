from pathlib import Path
import pandas as pd

print("=" * 108)
print("WCM PHASE 6 - STEP 05")
print("ANALYSIS MASTER DATASET INDEPENDENT QA")
print("=" * 108)

master_path = Path(
    "persona3/WCM/analysis_package/data/"
    "wcm_persona3_analysis_master.csv"
)

master = pd.read_csv(master_path)

print("\n[1] FILE AND SCHEMA")

print(f"File: {master_path}")
print(f"Rows: {len(master)}")
print(f"Columns: {len(master.columns)}")

expected_columns = [
    "organisation_match_key",
    "organisation_name",
    "country_standardised",
    "economic_activity_standardised",
    "type_standardised",
    "ranking_membership",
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
    "gdp_rank_2023",
    "gdp_rank_2021",
    "turnover_gdp_per_capita_2023",
    "gdp_source_standardised",
    "gdp_economic_activity_quality_flag",
    "gdp_source_quality_flag",
    "gdp_source_pdf_page",
]

assert master.shape == (339, 27)
assert master.columns.tolist() == expected_columns

print("Expected 339 x 27 schema: PASS")
print("Expected column order:     PASS")

# ------------------------------------------------------------------
# Identity integrity
# ------------------------------------------------------------------

print("\n[2] ORGANISATION IDENTITY INTEGRITY")

assert master["organisation_match_key"].notna().all()
assert master["organisation_match_key"].is_unique

for field in [
    "organisation_name",
    "country_standardised",
    "economic_activity_standardised",
    "type_standardised",
    "ranking_membership",
]:
    blanks = (
        master[field]
        .fillna("")
        .astype(str)
        .str.strip()
        .eq("")
        .sum()
    )

    print(f"{field} blank values: {blanks}")
    assert blanks == 0

normalised_names = (
    master["organisation_name"]
    .astype(str)
    .str.strip()
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
)

name_collision_rows = normalised_names.duplicated(
    keep=False
).sum()

print(f"Duplicate match keys: 0")
print(f"Simple display-name collision rows: {name_collision_rows}")

assert name_collision_rows == 0

print("Organisation identity integrity: PASS")

# ------------------------------------------------------------------
# Membership
# ------------------------------------------------------------------

print("\n[3] RANKING MEMBERSHIP")

membership = (
    master["ranking_membership"]
    .value_counts()
)

print(membership.to_string())

assert membership.to_dict() == {
    "BOTH": 261,
    "TURNOVER_ONLY": 39,
    "GDP_ONLY": 39,
}

print("Ranking membership counts: PASS")

# ------------------------------------------------------------------
# Ranking-specific structural completeness
# ------------------------------------------------------------------

print("\n[4] RANKING-SPECIFIC STRUCTURAL COMPLETENESS")

turnover_present = master["turnover_rank_2023"].notna()
gdp_present = master["gdp_rank_2023"].notna()

print(f"Rows with turnover ranking: {int(turnover_present.sum())}")
print(f"Rows with GDP ranking:      {int(gdp_present.sum())}")

assert turnover_present.sum() == 300
assert gdp_present.sum() == 300

both = master["ranking_membership"].eq("BOTH")
turnover_only = master["ranking_membership"].eq("TURNOVER_ONLY")
gdp_only = master["ranking_membership"].eq("GDP_ONLY")

assert master.loc[both, "turnover_rank_2023"].notna().all()
assert master.loc[both, "gdp_rank_2023"].notna().all()

assert master.loc[turnover_only, "turnover_rank_2023"].notna().all()
assert master.loc[turnover_only, "gdp_rank_2023"].isna().all()

assert master.loc[gdp_only, "turnover_rank_2023"].isna().all()
assert master.loc[gdp_only, "gdp_rank_2023"].notna().all()

print("BOTH structural pattern:          PASS")
print("TURNOVER_ONLY structural pattern: PASS")
print("GDP_ONLY structural pattern:      PASS")

# ------------------------------------------------------------------
# Ranking coverage
# ------------------------------------------------------------------

print("\n[5] 2023 RANK COVERAGE")

turnover_ranks = (
    pd.to_numeric(
        master.loc[
            turnover_present,
            "turnover_rank_2023"
        ],
        errors="coerce"
    )
    .astype(int)
    .tolist()
)

gdp_ranks = (
    pd.to_numeric(
        master.loc[
            gdp_present,
            "gdp_rank_2023"
        ],
        errors="coerce"
    )
    .astype(int)
    .tolist()
)

assert sorted(turnover_ranks) == list(range(1, 301))
assert sorted(gdp_ranks) == list(range(1, 301))

assert len(set(turnover_ranks)) == 300
assert len(set(gdp_ranks)) == 300

print("Turnover ranks exactly 1-300: PASS")
print("GDP ranks exactly 1-300:      PASS")
print("No duplicate 2023 ranks:      PASS")

# ------------------------------------------------------------------
# Measure alignment
# ------------------------------------------------------------------

print("\n[6] RANKING MEASURE ALIGNMENT")

turnover_value_present = (
    master["turnover_2023_usd_bn"]
    .notna()
)

gdp_value_present = (
    master["turnover_gdp_per_capita_2023"]
    .notna()
)

print(
    "Turnover values present:",
    int(turnover_value_present.sum())
)

print(
    "GDP ratio values present:",
    int(gdp_value_present.sum())
)

assert turnover_value_present.sum() == 300
assert gdp_value_present.sum() == 300

assert (
    turnover_value_present
    ==
    turnover_present
).all()

assert (
    gdp_value_present
    ==
    gdp_present
).all()

print("Turnover measure/ranking alignment: PASS")
print("GDP measure/ranking alignment:      PASS")

# ------------------------------------------------------------------
# Employee-data consistency
# ------------------------------------------------------------------

print("\n[7] EMPLOYEE DATA CONSISTENCY")

employee_flag_counts = (
    master.loc[
        turnover_present,
        "employee_data_availability_flag"
    ]
    .value_counts(dropna=False)
)

print(employee_flag_counts.to_string())

complete = (
    master["employee_data_availability_flag"]
    .eq("COMPLETE")
)

missing = (
    master["employee_data_availability_flag"]
    .eq("MISSING")
)

print(
    f"COMPLETE employee records: {int(complete.sum())}"
)

print(
    f"MISSING employee records:  {int(missing.sum())}"
)

assert complete.sum() == 154
assert missing.sum() == 146

assert master.loc[complete, "employees_2023"].notna().all()
assert master.loc[missing, "employees_2023"].isna().all()

# GDP-only rows have no turnover employee record by design.
assert master.loc[
    gdp_only,
    "employee_data_availability_flag"
].isna().all()

print("Employee availability counts: PASS")
print("Employee value/flag alignment: PASS")
print("GDP-only structural employee blanks: PASS")

# ------------------------------------------------------------------
# Employee date quality
# ------------------------------------------------------------------

print("\n[8] EMPLOYEE REFERENCE-DATE QUALITY")

date_quality = (
    master.loc[
        turnover_present,
        "employee_reference_date_quality_flag"
    ]
    .value_counts(dropna=False)
)

print(date_quality.to_string())

# Preserve known source-level invalid Danish Crown date.
danish = master[
    master["organisation_name"]
    .str.contains(
        "Danish Crown",
        case=False,
        na=False
    )
]

print(f"\nDanish Crown matching rows: {len(danish)}")

assert len(danish) == 1

print(
    danish[
        [
            "organisation_name",
            "employee_reference_date_raw",
            "employee_reference_date_standardised",
            "employee_reference_date_quality_flag",
        ]
    ].to_string(index=False)
)

assert (
    danish.iloc[0]["employee_reference_date_raw"]
    ==
    "31/9/2023"
)

assert pd.isna(
    danish.iloc[0][
        "employee_reference_date_standardised"
    ]
)

print("Known Danish Crown source anomaly preserved: PASS")

# ------------------------------------------------------------------
# Australian records
# ------------------------------------------------------------------

print("\n[9] AUSTRALIAN ORGANISATIONS")

australia = master[
    master["country_standardised"]
    .eq("Australia")
].copy()

print(f"Australian organisations: {len(australia)}")

print(
    australia[
        [
            "organisation_name",
            "economic_activity_standardised",
            "type_standardised",
            "ranking_membership",
            "turnover_rank_2023",
            "gdp_rank_2023",
            "turnover_2023_usd_bn",
        ]
    ].to_string(index=False)
)

assert len(australia) == 3
assert australia["ranking_membership"].eq("BOTH").all()

expected_australian_names = {
    "Capricorn Society",
    "Co-operative Bulk Handling (CBH Group)",
    "Hospital Contribution Fund (HCF)",
}

assert set(
    australia["organisation_name"]
) == expected_australian_names

print("Australian organisation coverage: PASS")

# ------------------------------------------------------------------
# Missingness interpretation
# ------------------------------------------------------------------

print("\n[10] STRUCTURAL MISSINGNESS CHECK")

turnover_only_gdp_blanks = (
    master.loc[
        turnover_only,
        [
            "gdp_rank_2023",
            "turnover_gdp_per_capita_2023",
            "gdp_source_standardised",
        ]
    ]
    .isna()
    .all()
    .all()
)

gdp_only_turnover_blanks = (
    master.loc[
        gdp_only,
        [
            "turnover_rank_2023",
            "turnover_2023_usd_bn",
            "turnover_economic_data_source",
        ]
    ]
    .isna()
    .all()
    .all()
)

assert turnover_only_gdp_blanks
assert gdp_only_turnover_blanks

print("Turnover-only GDP structural blanks: PASS")
print("GDP-only turnover structural blanks: PASS")

# ------------------------------------------------------------------
# Final QA result
# ------------------------------------------------------------------

print("\n[11] FINAL QA RESULT")

print("MASTER DATASET QA: PASS")

print("\nValidated:")
print("- 339 unique source-supported organisations")
print("- 27 expected master columns")
print("- 261 BOTH / 39 TURNOVER_ONLY / 39 GDP_ONLY")
print("- complete turnover ranks 1-300")
print("- complete GDP ranks 1-300")
print("- ranking measures aligned with membership")
print("- employee completeness structure preserved")
print("- known employee-date anomaly preserved")
print("- three Australian organisations preserved")
print("- structural missingness behaves as designed")

print("\nInterpretation controls:")
print("- 339 rows are a UNION, not a Top 339 ranking.")
print("- The master is not an Australian CME population dataset.")
print("- Turnover and GDP-per-capita ratio remain distinct measures.")
print("- Structural blanks must not automatically be imputed.")
print("- Full cleaned datasets remain the detailed provenance layer.")

print("\n" + "=" * 108)
print("PHASE 6 STEP 05 MASTER DATASET QA COMPLETE")
print("=" * 108)

print("\nRead-only:")
print("- Master CSV was read but not modified.")
print("- Cleaned datasets were not modified.")
print("- Feasibility outputs were not modified.")
print("- PROCESS_LOG.md was not modified.")

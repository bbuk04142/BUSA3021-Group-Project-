from pathlib import Path
import pandas as pd
import numpy as np

print("=" * 108)
print("WCM PHASE 6 - STEP 04")
print("CREATE PERSONA 3 ANALYSIS MASTER DATASET")
print("=" * 108)

turnover_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_cleaned.csv"
)

gdp_path = Path(
    "persona3/WCM/cleaned_data/"
    "wcm_top300_turnover_gdp_per_capita_cleaned.csv"
)

output_dir = Path(
    "persona3/WCM/analysis_package/data"
)

output_path = output_dir / "wcm_persona3_analysis_master.csv"

turnover = pd.read_csv(turnover_path)
gdp = pd.read_csv(gdp_path)

assert len(turnover) == 300
assert len(gdp) == 300

print("\n[1] INPUT DATASETS")
print(f"Turnover cleaned: {len(turnover)} rows x {len(turnover.columns)} columns")
print(f"GDP cleaned:      {len(gdp)} rows x {len(gdp.columns)} columns")

# ------------------------------------------------------------------
# Validated one-to-one outer join
# ------------------------------------------------------------------

outer = turnover.merge(
    gdp,
    on="organisation_match_key",
    how="outer",
    suffixes=("_turnover", "_gdp"),
    validate="one_to_one",
    indicator=True,
)

assert len(outer) == 339
assert (outer["_merge"] == "both").sum() == 261
assert (outer["_merge"] == "left_only").sum() == 39
assert (outer["_merge"] == "right_only").sum() == 39

print("\n[2] VALIDATED OUTER JOIN")
print(f"Union organisations: {len(outer)}")
print(f"Both rankings:       {(outer['_merge'] == 'both').sum()}")
print(f"Turnover only:       {(outer['_merge'] == 'left_only').sum()}")
print(f"GDP only:            {(outer['_merge'] == 'right_only').sum()}")

# ------------------------------------------------------------------
# Unified fields
# ------------------------------------------------------------------

print("\n[3] BUILD UNIFIED IDENTITY FIELDS")

outer["organisation_name"] = (
    outer["organisation_name_standardised_turnover"]
    .combine_first(
        outer["organisation_name_standardised_gdp"]
    )
)

outer["country_standardised_master"] = (
    outer["country_standardised_turnover"]
    .combine_first(
        outer["country_standardised_gdp"]
    )
)

outer["economic_activity_standardised_master"] = (
    outer["economic_activity_standardised_turnover"]
    .combine_first(
        outer["economic_activity_standardised_gdp"]
    )
)

outer["type_standardised_master"] = (
    outer["type_standardised_turnover"]
    .combine_first(
        outer["type_standardised_gdp"]
    )
)

membership_map = {
    "both": "BOTH",
    "left_only": "TURNOVER_ONLY",
    "right_only": "GDP_ONLY",
}

outer["ranking_membership"] = (
    outer["_merge"]
    .astype("object")
    .map(membership_map)
)

# Validate shared standardised fields before collapsing them.
both = outer["_merge"].eq("both")

for field in [
    "country_standardised",
    "economic_activity_standardised",
    "type_standardised",
]:
    left = outer.loc[both, f"{field}_turnover"]
    right = outer.loc[both, f"{field}_gdp"]

    mismatch = (
        left.fillna("").astype(str).str.strip()
        !=
        right.fillna("").astype(str).str.strip()
    ).sum()

    assert mismatch == 0

for field in [
    "organisation_name",
    "country_standardised_master",
    "economic_activity_standardised_master",
    "type_standardised_master",
    "ranking_membership",
]:
    blanks = (
        outer[field]
        .fillna("")
        .astype(str)
        .str.strip()
        .eq("")
        .sum()
    )
    assert blanks == 0

print("Unified identity construction: PASS")

# ------------------------------------------------------------------
# Build compact master
# ------------------------------------------------------------------

print("\n[4] BUILD COMPACT MASTER SCHEMA")

master = pd.DataFrame({
    # Identity / unified
    "organisation_match_key":
        outer["organisation_match_key"],

    "organisation_name":
        outer["organisation_name"],

    "country_standardised":
        outer["country_standardised_master"],

    "economic_activity_standardised":
        outer["economic_activity_standardised_master"],

    "type_standardised":
        outer["type_standardised_master"],

    "ranking_membership":
        outer["ranking_membership"],

    # Turnover ranking
    "turnover_rank_2023":
        outer["rank_2023_turnover"],

    "turnover_rank_2021":
        outer["rank_2021_turnover"],

    "turnover_2023_usd_bn":
        outer["turnover_2023_usd_bn"],

    "turnover_economic_data_source":
        outer["economic_data_source"],

    "employees_2023":
        outer["employees_2023"],

    "employee_reference_date_raw":
        outer["employee_reference_date"],

    "employee_reference_date_standardised":
        outer["employee_reference_date_standardised"],

    "employee_reference_period_raw_type":
        outer["employee_reference_period_raw_type"],

    "employee_reference_date_quality_flag":
        outer["employee_reference_date_quality_flag"],

    "employee_measure_type_standardised":
        outer["employee_measure_type_standardised"],

    "employee_data_source_standardised":
        outer["employee_data_source_standardised"],

    "employee_data_availability_flag":
        outer["employee_data_availability_flag"],

    "turnover_source_quality_flag":
        outer["source_quality_flag_turnover"],

    "turnover_source_pdf_page":
        outer["source_pdf_page_turnover"],

    # GDP-per-capita ranking
    "gdp_rank_2023":
        outer["rank_2023_gdp"],

    "gdp_rank_2021":
        outer["rank_2021_gdp"],

    "turnover_gdp_per_capita_2023":
        outer["turnover_gdp_per_capita_2023"],

    "gdp_source_standardised":
        outer["source_standardised"],

    "gdp_economic_activity_quality_flag":
        outer["economic_activity_quality_flag"],

    "gdp_source_quality_flag":
        outer["source_quality_flag_gdp"],

    "gdp_source_pdf_page":
        outer["source_pdf_page_gdp"],
})

assert master.shape == (339, 27)

# ------------------------------------------------------------------
# Sort for analyst usability
# ------------------------------------------------------------------

membership_order = {
    "BOTH": 0,
    "TURNOVER_ONLY": 1,
    "GDP_ONLY": 2,
}

master["_membership_sort"] = (
    master["ranking_membership"]
    .map(membership_order)
)

master["_turnover_rank_sort"] = (
    pd.to_numeric(
        master["turnover_rank_2023"],
        errors="coerce"
    )
    .fillna(np.inf)
)

master["_gdp_rank_sort"] = (
    pd.to_numeric(
        master["gdp_rank_2023"],
        errors="coerce"
    )
    .fillna(np.inf)
)

master = (
    master
    .sort_values(
        [
            "_membership_sort",
            "_turnover_rank_sort",
            "_gdp_rank_sort",
            "organisation_name",
        ],
        kind="stable",
    )
    .drop(
        columns=[
            "_membership_sort",
            "_turnover_rank_sort",
            "_gdp_rank_sort",
        ]
    )
    .reset_index(drop=True)
)

print(f"Master shape: {master.shape[0]} rows x {master.shape[1]} columns")

# ------------------------------------------------------------------
# Pre-write integrity checks
# ------------------------------------------------------------------

print("\n[5] PRE-WRITE INTEGRITY CHECKS")

assert master["organisation_match_key"].notna().all()
assert master["organisation_match_key"].is_unique

assert (
    master["organisation_name"]
    .fillna("")
    .astype(str)
    .str.strip()
    .ne("")
    .all()
)

membership_counts = (
    master["ranking_membership"]
    .value_counts()
)

assert membership_counts.get("BOTH", 0) == 261
assert membership_counts.get("TURNOVER_ONLY", 0) == 39
assert membership_counts.get("GDP_ONLY", 0) == 39

turnover_rows = master["turnover_rank_2023"].notna().sum()
gdp_rows = master["gdp_rank_2023"].notna().sum()

assert turnover_rows == 300
assert gdp_rows == 300

australia = master[
    master["country_standardised"].eq("Australia")
]

assert len(australia) == 3

print("Unique organisation keys: PASS")
print("Non-blank display names:   PASS")
print("Ranking membership:        PASS")
print("Turnover coverage = 300:   PASS")
print("GDP coverage = 300:        PASS")
print("Australia coverage = 3:    PASS")

# ------------------------------------------------------------------
# Write package output
# ------------------------------------------------------------------

print("\n[6] WRITE ANALYSIS MASTER")

output_dir.mkdir(
    parents=True,
    exist_ok=True
)

master.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig",
)

print(f"Created: {output_path}")

# ------------------------------------------------------------------
# Read-back validation
# ------------------------------------------------------------------

print("\n[7] READ-BACK VALIDATION")

check = pd.read_csv(output_path)

assert check.shape == (339, 27)
assert check["organisation_match_key"].is_unique
assert check["organisation_match_key"].notna().all()

assert (
    check["ranking_membership"]
    .value_counts()
    .to_dict()
    ==
    {
        "BOTH": 261,
        "TURNOVER_ONLY": 39,
        "GDP_ONLY": 39,
    }
)

assert check["turnover_rank_2023"].notna().sum() == 300
assert check["gdp_rank_2023"].notna().sum() == 300

assert (
    check["country_standardised"]
    .eq("Australia")
    .sum()
    == 3
)

print("CSV read-back shape:       PASS")
print("Unique match keys:         PASS")
print("Membership counts:         PASS")
print("Turnover coverage:         PASS")
print("GDP coverage:              PASS")
print("Australian coverage:       PASS")

# ------------------------------------------------------------------
# Preview
# ------------------------------------------------------------------

print("\n[8] MASTER PREVIEW - FIRST 10 ROWS")

preview_cols = [
    "organisation_name",
    "country_standardised",
    "economic_activity_standardised",
    "ranking_membership",
    "turnover_rank_2023",
    "gdp_rank_2023",
]

print(
    check[preview_cols]
    .head(10)
    .to_string(index=False)
)

print("\n[9] IMPORTANT INTERPRETATION")

print(
    "- 339 rows represent the UNION of the two WCM ranking datasets."
)

print(
    "- This does NOT mean WCM contains a single Top 339 ranking."
)

print(
    "- Turnover-ranking measures are available for 300 organisations."
)

print(
    "- GDP-per-capita-ranking measures are available for 300 organisations."
)

print(
    "- Missing ranking-specific values for source-only organisations are structural, "
    "not automatically data-quality errors."
)

print(
    "- The master must not be treated as the Australian CME population."
)

print(
    "- Detailed cleaned datasets remain the provenance layer for raw/source-specific fields."
)

print("\n" + "=" * 108)
print("PHASE 6 STEP 04 ANALYSIS MASTER CREATION COMPLETE")
print("=" * 108)

print("\nModified/created:")
print(f"- CREATED: {output_path}")
print("- Cleaned input datasets were NOT modified.")
print("- Feasibility outputs were NOT modified.")
print("- PROCESS_LOG.md was NOT modified.")

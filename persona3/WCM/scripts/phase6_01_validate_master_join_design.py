from pathlib import Path
import pandas as pd

print("=" * 108)
print("WCM PHASE 6 - STEP 01")
print("ANALYSIS MASTER DATASET JOIN DESIGN VALIDATION")
print("=" * 108)

turnover_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_cleaned.csv"
)

gdp_path = Path(
    "persona3/WCM/cleaned_data/"
    "wcm_top300_turnover_gdp_per_capita_cleaned.csv"
)

assert turnover_path.exists(), f"Missing file: {turnover_path}"
assert gdp_path.exists(), f"Missing file: {gdp_path}"

turnover = pd.read_csv(turnover_path)
gdp = pd.read_csv(gdp_path)

print("\n[1] INPUT DATASETS")

print(f"Turnover cleaned: {turnover.shape[0]} rows x {turnover.shape[1]} columns")
print(f"GDP cleaned:      {gdp.shape[0]} rows x {gdp.shape[1]} columns")

assert len(turnover) == 300
assert len(gdp) == 300

# ------------------------------------------------------------------
# Organisation match-key integrity
# ------------------------------------------------------------------

print("\n[2] ORGANISATION MATCH-KEY INTEGRITY")

required = [
    "organisation",
    "organisation_name_standardised",
    "organisation_match_key",
]

for column in required:
    assert column in turnover.columns, f"Missing turnover column: {column}"
    assert column in gdp.columns, f"Missing GDP column: {column}"

turnover_blank_keys = (
    turnover["organisation_match_key"]
    .fillna("")
    .astype(str)
    .str.strip()
    .eq("")
    .sum()
)

gdp_blank_keys = (
    gdp["organisation_match_key"]
    .fillna("")
    .astype(str)
    .str.strip()
    .eq("")
    .sum()
)

turnover_duplicate_keys = (
    turnover["organisation_match_key"]
    .duplicated(keep=False)
    .sum()
)

gdp_duplicate_keys = (
    gdp["organisation_match_key"]
    .duplicated(keep=False)
    .sum()
)

print(f"Turnover blank match keys:     {turnover_blank_keys}")
print(f"GDP blank match keys:          {gdp_blank_keys}")
print(f"Turnover duplicate-key rows:   {turnover_duplicate_keys}")
print(f"GDP duplicate-key rows:        {gdp_duplicate_keys}")

assert turnover_blank_keys == 0
assert gdp_blank_keys == 0
assert turnover_duplicate_keys == 0
assert gdp_duplicate_keys == 0

print("Match-key uniqueness: PASS")

# ------------------------------------------------------------------
# Compare organisation coverage
# ------------------------------------------------------------------

print("\n[3] ORGANISATION COVERAGE")

turnover_keys = set(turnover["organisation_match_key"])
gdp_keys = set(gdp["organisation_match_key"])

matched = turnover_keys & gdp_keys
turnover_only = turnover_keys - gdp_keys
gdp_only = gdp_keys - turnover_keys
union = turnover_keys | gdp_keys

print(f"Matched organisations:     {len(matched)}")
print(f"Turnover-only:             {len(turnover_only)}")
print(f"GDP-only:                  {len(gdp_only)}")
print(f"Union organisations:       {len(union)}")

assert len(matched) == 261
assert len(turnover_only) == 39
assert len(gdp_only) == 39
assert len(union) == 339

print("Phase 4 organisation reconciliation reproduced: PASS")

# ------------------------------------------------------------------
# Test possible join designs
# ------------------------------------------------------------------

print("\n[4] JOIN DESIGN COMPARISON")

inner = turnover.merge(
    gdp,
    on="organisation_match_key",
    how="inner",
    suffixes=("_turnover", "_gdp"),
    validate="one_to_one",
)

left = turnover.merge(
    gdp,
    on="organisation_match_key",
    how="left",
    suffixes=("_turnover", "_gdp"),
    validate="one_to_one",
    indicator=True,
)

outer = turnover.merge(
    gdp,
    on="organisation_match_key",
    how="outer",
    suffixes=("_turnover", "_gdp"),
    validate="one_to_one",
    indicator=True,
)

print(f"INNER JOIN rows: {len(inner)}")
print(f"LEFT JOIN rows:  {len(left)}")
print(f"OUTER JOIN rows: {len(outer)}")

print("\nOuter-join membership:")
print(outer["_merge"].value_counts().to_string())

assert len(inner) == 261
assert len(left) == 300
assert len(outer) == 339

assert (outer["_merge"] == "both").sum() == 261
assert (outer["_merge"] == "left_only").sum() == 39
assert (outer["_merge"] == "right_only").sum() == 39

print("\nJoin cardinality validation: PASS")

# ------------------------------------------------------------------
# Check whether matched rows agree on shared descriptive fields
# ------------------------------------------------------------------

print("\n[5] MATCHED-ROW DESCRIPTIVE CONSISTENCY")

shared_fields = [
    "country_standardised",
    "economic_activity_standardised",
    "type_standardised",
]

matched_df = turnover.merge(
    gdp,
    on="organisation_match_key",
    how="inner",
    suffixes=("_turnover", "_gdp"),
    validate="one_to_one",
)

for field in shared_fields:

    left_field = f"{field}_turnover"
    right_field = f"{field}_gdp"

    mismatches = matched_df[
        matched_df[left_field].fillna("").astype(str).str.strip()
        !=
        matched_df[right_field].fillna("").astype(str).str.strip()
    ]

    print(f"{field} mismatches: {len(mismatches)}")

    if len(mismatches) > 0:
        print(
            mismatches[
                [
                    "organisation_turnover",
                    left_field,
                    right_field,
                ]
            ]
            .head(10)
            .to_string(index=False)
        )

# ------------------------------------------------------------------
# Australian coverage after outer join
# ------------------------------------------------------------------

print("\n[6] AUSTRALIAN ORGANISATION COVERAGE")

country_turnover = outer.get("country_standardised_turnover")
country_gdp = outer.get("country_standardised_gdp")

australia_mask = (
    country_turnover.fillna("").eq("Australia")
    |
    country_gdp.fillna("").eq("Australia")
)

australia = outer.loc[australia_mask].copy()

print(f"Australian organisations in union: {len(australia)}")

display_columns = [
    "organisation_turnover",
    "organisation_gdp",
    "organisation_match_key",
    "_merge",
]

print(
    australia[display_columns]
    .to_string(index=False)
)

# ------------------------------------------------------------------
# Determine safe handoff design
# ------------------------------------------------------------------

print("\n[7] MASTER DATASET DESIGN ASSESSMENT")

print("INNER JOIN:")
print("- Preserves only organisations appearing in both rankings.")
print("- Would discard 39 turnover-only and 39 GDP-only organisations.")

print("\nLEFT JOIN:")
print("- Preserves all 300 turnover-ranking organisations.")
print("- Still discards 39 organisations appearing only in the GDP ranking.")

print("\nOUTER JOIN:")
print("- Preserves all source-supported organisations from both rankings.")
print("- Retains matched, turnover-only and GDP-only records explicitly.")
print("- Supports a source-membership flag for downstream analysts.")

print("\nRecommended candidate design:")
print("ONE ROW PER SOURCE-SUPPORTED ORGANISATION")
print("using a validated ONE-TO-ONE OUTER JOIN on organisation_match_key.")

print("\nIMPORTANT:")
print("- This is a design validation only.")
print("- No master CSV has been created.")
print("- Shared-field mismatches must be reviewed before final master construction.")
print("- Raw/source-specific values must remain traceable.")
print("- WCM Top 300 must not be treated as the Australian CME population.")

print("\n" + "=" * 108)
print("PHASE 6 STEP 01 JOIN DESIGN VALIDATION COMPLETE")
print("=" * 108)

print("\nRead-only:")
print("- Cleaned datasets were not modified.")
print("- Feasibility outputs were not modified.")
print("- PROCESS_LOG.md was not modified.")
print("- No analysis-package file was created.")

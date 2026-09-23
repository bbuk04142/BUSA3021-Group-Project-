from pathlib import Path
import pandas as pd

print("=" * 108)
print("WCM PHASE 6 - STEP 03")
print("ORGANISATION DISPLAY-NAME RULE VALIDATION")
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

# ------------------------------------------------------------------
# Build read-only outer-join test frame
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

print("\n[1] OUTER-JOIN MEMBERSHIP")

membership = outer["_merge"].value_counts()

print(membership.to_string())

assert (outer["_merge"] == "both").sum() == 261
assert (outer["_merge"] == "left_only").sum() == 39
assert (outer["_merge"] == "right_only").sum() == 39

print("Membership structure: PASS")

# ------------------------------------------------------------------
# Inspect name availability
# ------------------------------------------------------------------

print("\n[2] DISPLAY-NAME SOURCE AVAILABILITY")

t_name = outer["organisation_name_standardised_turnover"]
g_name = outer["organisation_name_standardised_gdp"]

t_available = (
    t_name.notna()
    & t_name.astype(str).str.strip().ne("")
)

g_available = (
    g_name.notna()
    & g_name.astype(str).str.strip().ne("")
)

print(f"Turnover standardised name available: {int(t_available.sum())}")
print(f"GDP standardised name available:      {int(g_available.sum())}")
print(f"Neither available:                    {int((~t_available & ~g_available).sum())}")

assert t_available.sum() == 300
assert g_available.sum() == 300
assert (~t_available & ~g_available).sum() == 0

print("Name-source availability: PASS")

# ------------------------------------------------------------------
# Identify matched name differences
# ------------------------------------------------------------------

print("\n[3] MATCHED ORGANISATION NAME DIFFERENCES")

both = outer["_merge"].eq("both")

name_difference = (
    both
    &
    (
        t_name.fillna("").astype(str).str.strip()
        !=
        g_name.fillna("").astype(str).str.strip()
    )
)

different = outer.loc[
    name_difference,
    [
        "organisation_match_key",
        "organisation_turnover",
        "organisation_gdp",
        "organisation_name_standardised_turnover",
        "organisation_name_standardised_gdp",
        "country_standardised_turnover",
        "economic_activity_standardised_turnover",
        "type_standardised_turnover",
    ],
].copy()

print(f"Matched organisations with different display names: {len(different)}")

print(
    different.to_string(index=False)
)

assert len(different) == 9

# ------------------------------------------------------------------
# Validate same-entity descriptive agreement for these 9
# ------------------------------------------------------------------

print("\n[4] NINE-NAME-VARIANT DESCRIPTIVE CONSISTENCY")

checks = [
    "country_standardised",
    "economic_activity_standardised",
    "type_standardised",
]

for field in checks:

    t = outer.loc[name_difference, f"{field}_turnover"]
    g = outer.loc[name_difference, f"{field}_gdp"]

    mismatches = (
        t.fillna("").astype(str).str.strip()
        !=
        g.fillna("").astype(str).str.strip()
    ).sum()

    print(f"{field} mismatches among 9 variants: {int(mismatches)}")

    assert mismatches == 0

print("Nine name variants retain matching descriptive identity: PASS")

# ------------------------------------------------------------------
# Test proposed display-name rule
# ------------------------------------------------------------------

print("\n[5] PROPOSED DISPLAY-NAME RULE")

print(
    "Rule: use turnover organisation_name_standardised when available; "
    "otherwise use GDP organisation_name_standardised."
)

outer["candidate_organisation_name"] = (
    outer["organisation_name_standardised_turnover"]
    .combine_first(
        outer["organisation_name_standardised_gdp"]
    )
)

blank_candidate = (
    outer["candidate_organisation_name"]
    .fillna("")
    .astype(str)
    .str.strip()
    .eq("")
    .sum()
)

print(f"Candidate names created: {outer['candidate_organisation_name'].notna().sum()}")
print(f"Blank candidate names:   {blank_candidate}")

assert blank_candidate == 0
assert outer["candidate_organisation_name"].notna().sum() == 339

# ------------------------------------------------------------------
# Confirm which source supplied each display name
# ------------------------------------------------------------------

print("\n[6] DISPLAY-NAME SOURCE COUNTS")

outer["candidate_name_source"] = "GDP_ONLY"

outer.loc[
    t_available,
    "candidate_name_source"
] = "TURNOVER"

print(
    outer["candidate_name_source"]
    .value_counts()
    .to_string()
)

assert (outer["candidate_name_source"] == "TURNOVER").sum() == 300
assert (outer["candidate_name_source"] == "GDP_ONLY").sum() == 39

print("Display-name source counts: PASS")

# ------------------------------------------------------------------
# Confirm no display-name collision across 339 rows
# ------------------------------------------------------------------

print("\n[7] DISPLAY-NAME COLLISION CHECK")

normalised_display = (
    outer["candidate_organisation_name"]
    .astype(str)
    .str.strip()
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
)

collision_mask = normalised_display.duplicated(keep=False)

collision_count = int(collision_mask.sum())

print(f"Rows involved in simple display-name collisions: {collision_count}")

if collision_count > 0:

    collision_rows = outer.loc[
        collision_mask,
        [
            "organisation_match_key",
            "candidate_organisation_name",
            "_merge",
        ],
    ].sort_values("candidate_organisation_name")

    print(
        collision_rows.to_string(index=False)
    )

# A collision is not automatically a data error.
# Do not assert zero here; inspect empirically.

# ------------------------------------------------------------------
# Australian organisations
# ------------------------------------------------------------------

print("\n[8] AUSTRALIAN DISPLAY NAMES")

country = (
    outer["country_standardised_turnover"]
    .combine_first(
        outer["country_standardised_gdp"]
    )
)

australia = outer.loc[
    country.eq("Australia"),
    [
        "candidate_organisation_name",
        "organisation_match_key",
        "_merge",
    ],
]

print(australia.to_string(index=False))

assert len(australia) == 3

# ------------------------------------------------------------------
# Final assessment
# ------------------------------------------------------------------

print("\n[9] STEP 03 ASSESSMENT")

print(
    "The turnover-first display-name rule provides one non-blank "
    "source-derived organisation name for all 339 union organisations."
)

print(
    "\nFor matched organisations, this rule does NOT change the "
    "organisation matching decision. organisation_match_key remains "
    "the validated technical linkage key."
)

print(
    "\nThe nine matched name differences are retained in the detailed "
    "cleaned source datasets. The master display name is an "
    "analyst-friendly representative label only."
)

print(
    "\nNo synthetic company name, fuzzy match or unsupported alias "
    "has been created by this test."
)

print("\nIMPORTANT:")
print(
    "- Review Section [7] before finalising the display-name rule."
)
print(
    "- Any display-name collision must be investigated before master creation."
)
print(
    "- No master CSV has been created in this step."
)

print("\n" + "=" * 108)
print("PHASE 6 STEP 03 DISPLAY-NAME VALIDATION COMPLETE")
print("=" * 108)

print("\nRead-only:")
print("- Cleaned datasets were not modified.")
print("- Feasibility outputs were not modified.")
print("- PROCESS_LOG.md was not modified.")
print("- No analysis-package file was created.")

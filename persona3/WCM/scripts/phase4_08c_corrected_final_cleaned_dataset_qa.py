import pandas as pd
from pathlib import Path

print("=" * 92)
print("PHASE 4 - STEP 08C")
print("FINAL CLEANED DATASET QUALITY ASSURANCE")
print("=" * 92)

turnover_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_cleaned.csv"
)

gdp_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv"
)

turnover = pd.read_csv(turnover_path)
gdp = pd.read_csv(gdp_path)

print("\n[1] FILE / STRUCTURE CHECK")

print(f"Turnover: {len(turnover)} rows x {len(turnover.columns)} columns")
print(f"GDP:      {len(gdp)} rows x {len(gdp.columns)} columns")

required_turnover_added = [
    "organisation_name_standardised",
    "organisation_match_key",
    "country_standardised",
    "economic_activity_standardised",
    "type_standardised",
    "employee_reference_date_standardised",
    "employee_reference_period_raw_type",
    "employee_reference_date_quality_flag",
    "employee_measure_type_standardised",
    "employee_data_source_standardised",
    "employee_data_availability_flag",
    "source_quality_flag",
]

required_gdp_added = [
    "organisation_name_standardised",
    "organisation_match_key",
    "country_standardised",
    "economic_activity_standardised",
    "economic_activity_quality_flag",
    "type_standardised",
    "source_standardised",
    "source_quality_flag",
]

missing_turnover_columns = [
    c for c in required_turnover_added
    if c not in turnover.columns
]

missing_gdp_columns = [
    c for c in required_gdp_added
    if c not in gdp.columns
]

print(f"Missing turnover required columns: {len(missing_turnover_columns)}")
print(f"Missing GDP required columns:      {len(missing_gdp_columns)}")


# ---------------------------------------------------------------------
# Rank integrity
# ---------------------------------------------------------------------

print("\n[2] RANK INTEGRITY")

def rank_check(df):
    numeric = pd.to_numeric(df["rank_2023"], errors="coerce")

    return {
        "missing_or_invalid": int(numeric.isna().sum()),
        "duplicates": int(numeric.duplicated().sum()),
        "min": int(numeric.min()) if numeric.notna().any() else None,
        "max": int(numeric.max()) if numeric.notna().any() else None,
        "exact_1_to_300": (
            set(numeric.dropna().astype(int))
            == set(range(1, 301))
        ),
    }

turnover_rank = rank_check(turnover)
gdp_rank = rank_check(gdp)

print("Turnover:", turnover_rank)
print("GDP:     ", gdp_rank)


# ---------------------------------------------------------------------
# Required standardised-field blanks
# ---------------------------------------------------------------------

print("\n[3] REQUIRED STANDARDISED FIELD COMPLETENESS")

turnover_required_nonblank = [
    "organisation_name_standardised",
    "organisation_match_key",
    "country_standardised",
    "economic_activity_standardised",
    "type_standardised",
    "employee_data_availability_flag",
    "source_quality_flag",
]

gdp_required_nonblank = [
    "organisation_name_standardised",
    "organisation_match_key",
    "country_standardised",
    "economic_activity_standardised",
    "economic_activity_quality_flag",
    "type_standardised",
    "source_standardised",
    "source_quality_flag",
]

turnover_blank_counts = {
    c: int(turnover[c].isna().sum())
    for c in turnover_required_nonblank
}

gdp_blank_counts = {
    c: int(gdp[c].isna().sum())
    for c in gdp_required_nonblank
}

print("Turnover blank counts:")
for key, value in turnover_blank_counts.items():
    print(f"  {key}: {value}")

print("GDP blank counts:")
for key, value in gdp_blank_counts.items():
    print(f"  {key}: {value}")


# ---------------------------------------------------------------------
# Standardisation relationship checks
# ---------------------------------------------------------------------

print("\n[4] STANDARDISATION RELATIONSHIP CHECKS")

turnover_country_changed = (
    turnover["country"] != turnover["country_standardised"]
).sum()

gdp_country_changed = (
    gdp["country"] != gdp["country_standardised"]
).sum()

turnover_type_changed = (
    turnover["type"] != turnover["type_standardised"]
).sum()

gdp_type_changed = (
    gdp["type"] != gdp["type_standardised"]
).sum()

turnover_activity_changed = (
    turnover["economic_activity"]
    != turnover["economic_activity_standardised"]
).sum()

gdp_activity_changed = (
    gdp["economic_activity"]
    != gdp["economic_activity_standardised"]
).sum()

print(f"Turnover country changed rows:  {turnover_country_changed}")
print(f"GDP country changed rows:       {gdp_country_changed}")
print(f"Turnover type changed rows:     {turnover_type_changed}")
print(f"GDP type changed rows:          {gdp_type_changed}")
print(f"Turnover activity changed rows: {turnover_activity_changed}")
print(f"GDP activity changed rows:      {gdp_activity_changed}")


# ---------------------------------------------------------------------
# Employee consistency
# ---------------------------------------------------------------------

print("\n[5] EMPLOYEE CONSISTENCY")

employee_fields = [
    "employees_2023",
    "employee_reference_date",
    "employee_measure_type",
    "employee_data_source",
]

complete = (
    turnover["employee_data_availability_flag"] == "COMPLETE"
)

missing = (
    turnover["employee_data_availability_flag"] == "MISSING"
)

partial = (
    turnover["employee_data_availability_flag"] == "PARTIAL"
)

complete_with_missing_field = int(
    turnover.loc[complete, employee_fields]
    .isna()
    .any(axis=1)
    .sum()
)

missing_with_present_field = int(
    turnover.loc[missing, employee_fields]
    .notna()
    .any(axis=1)
    .sum()
)

print(f"COMPLETE rows: {int(complete.sum())}")
print(f"MISSING rows:  {int(missing.sum())}")
print(f"PARTIAL rows:  {int(partial.sum())}")
print(
    "COMPLETE rows containing a missing employee field:",
    complete_with_missing_field,
)
print(
    "MISSING rows containing a populated employee field:",
    missing_with_present_field,
)


# ---------------------------------------------------------------------
# Employee date / period flag consistency
# ---------------------------------------------------------------------

print("\n[6] EMPLOYEE DATE FLAG CONSISTENCY")

date_type_counts = (
    turnover["employee_reference_period_raw_type"]
    .value_counts(dropna=False)
    .to_dict()
)

date_quality_counts = (
    turnover["employee_reference_date_quality_flag"]
    .value_counts(dropna=False)
    .to_dict()
)

print("Reference type counts:", date_type_counts)
print("Quality flag counts:  ", date_quality_counts)

point_mask = (
    turnover["employee_reference_period_raw_type"] == "POINT_DATE"
)

period_mask = (
    turnover["employee_reference_period_raw_type"] == "REPORTING_PERIOD"
)

invalid_mask = (
    turnover["employee_reference_period_raw_type"] == "INVALID_SOURCE_DATE"
)

missing_date_mask = (
    turnover["employee_reference_period_raw_type"] == "MISSING"
)

point_without_standardised_date = int(
    turnover.loc[
        point_mask,
        "employee_reference_date_standardised"
    ].isna().sum()
)

nonpoint_with_standardised_date = int(
    turnover.loc[
        ~point_mask,
        "employee_reference_date_standardised"
    ].notna().sum()
)

print(
    "POINT_DATE without standardised date:",
    point_without_standardised_date,
)

print(
    "Non-POINT_DATE with standardised date:",
    nonpoint_with_standardised_date,
)


# ---------------------------------------------------------------------
# Explicit anomaly preservation
# ---------------------------------------------------------------------

print("\n[7] KNOWN SOURCE ANOMALY / FLAG CHECK")

danish = turnover.loc[
    turnover["organisation"] == "Danish Crown Amba"
]

danish_ok = False

if len(danish) == 1:
    row = danish.iloc[0]

    danish_ok = (
        str(row["employee_reference_date"]).strip() == "31/9/2023"
        and row["employee_reference_period_raw_type"]
        == "INVALID_SOURCE_DATE"
        and row["employee_reference_date_quality_flag"]
        == "INVALID_SOURCE_DATE_RETAINED_RAW"
        and pd.isna(row["employee_reference_date_standardised"])
    )

    print("Danish Crown raw date:", row["employee_reference_date"])
    print(
        "Danish Crown date type:",
        row["employee_reference_period_raw_type"],
    )
    print(
        "Danish Crown quality flag:",
        row["employee_reference_date_quality_flag"],
    )
    print(
        "Danish Crown standardised date:",
        row["employee_reference_date_standardised"],
    )
else:
    print(f"Danish Crown rows found: {len(danish)}")


icmif = gdp.loc[
    gdp["economic_activity"] == "ICMIF",
    [
        "organisation",
        "economic_activity",
        "economic_activity_standardised",
        "economic_activity_quality_flag",
    ],
]

print("\nRaw ICMIF rows:")
print(icmif.to_string(index=False))

icmif_ok = (
    len(icmif) == 2
    and (icmif["economic_activity_standardised"] == "Insurance").all()
    and (
        icmif["economic_activity_quality_flag"]
        == "SOURCE_ICMIF_STANDARDISED_TO_INSURANCE"
    ).all()
)


# ---------------------------------------------------------------------
# Organisation-key integrity
# ---------------------------------------------------------------------

print("\n[8] ORGANISATION MATCH-KEY INTEGRITY")

turnover_duplicate_keys = int(
    turnover["organisation_match_key"].duplicated().sum()
)

gdp_duplicate_keys = int(
    gdp["organisation_match_key"].duplicated().sum()
)

overlap = len(
    set(turnover["organisation_match_key"])
    & set(gdp["organisation_match_key"])
)

turnover_only = len(
    set(turnover["organisation_match_key"])
    - set(gdp["organisation_match_key"])
)

gdp_only = len(
    set(gdp["organisation_match_key"])
    - set(turnover["organisation_match_key"])
)

print(f"Turnover duplicate keys: {turnover_duplicate_keys}")
print(f"GDP duplicate keys:      {gdp_duplicate_keys}")
print(f"Matched keys:            {overlap}")
print(f"Turnover-only keys:      {turnover_only}")
print(f"GDP-only keys:           {gdp_only}")


# ---------------------------------------------------------------------
# Unexpected categories in controlled flags
# ---------------------------------------------------------------------

print("\n[9] CONTROLLED FLAG DOMAIN CHECK")

expected_employee_availability = {
    "COMPLETE",
    "MISSING",
}

expected_date_types = {
    "POINT_DATE",
    "REPORTING_PERIOD",
    "INVALID_SOURCE_DATE",
    "MISSING",
}

expected_date_quality = {
    "VALID_STANDARDISED_DATE",
    "REPORTING_PERIOD_RETAINED_RAW",
    "INVALID_SOURCE_DATE_RETAINED_RAW",
    "MISSING",
}

expected_gdp_activity_flags = {
    "SOURCE_VALUE_RETAINED",
    "SOURCE_ICMIF_STANDARDISED_TO_INSURANCE",
}

actual_employee_availability = set(
    turnover["employee_data_availability_flag"].dropna()
)

actual_date_types = set(
    turnover["employee_reference_period_raw_type"].dropna()
)

actual_date_quality = set(
    turnover["employee_reference_date_quality_flag"].dropna()
)

actual_gdp_activity_flags = set(
    gdp["economic_activity_quality_flag"].dropna()
)

unexpected_employee_availability = (
    actual_employee_availability
    - expected_employee_availability
)

unexpected_date_types = (
    actual_date_types
    - expected_date_types
)

unexpected_date_quality = (
    actual_date_quality
    - expected_date_quality
)

unexpected_gdp_activity_flags = (
    actual_gdp_activity_flags
    - expected_gdp_activity_flags
)

print(
    "Unexpected employee availability flags:",
    sorted(unexpected_employee_availability),
)

print(
    "Unexpected date types:",
    sorted(unexpected_date_types),
)

print(
    "Unexpected date quality flags:",
    sorted(unexpected_date_quality),
)

print(
    "Unexpected GDP activity flags:",
    sorted(unexpected_gdp_activity_flags),
)


# ---------------------------------------------------------------------
# Final QA checks
# ---------------------------------------------------------------------

checks = {
    "turnover_shape_300x26":
        turnover.shape == (300, 26),

    "gdp_shape_300x18":
        gdp.shape == (300, 18),

    "turnover_required_columns_present":
        len(missing_turnover_columns) == 0,

    "gdp_required_columns_present":
        len(missing_gdp_columns) == 0,

    "turnover_rank_integrity":
        (
            turnover_rank["missing_or_invalid"] == 0
            and turnover_rank["duplicates"] == 0
            and turnover_rank["exact_1_to_300"]
        ),

    "gdp_rank_integrity":
        (
            gdp_rank["missing_or_invalid"] == 0
            and gdp_rank["duplicates"] == 0
            and gdp_rank["exact_1_to_300"]
        ),

    "turnover_required_standardised_no_blanks":
        all(v == 0 for v in turnover_blank_counts.values()),

    "gdp_required_standardised_no_blanks":
        all(v == 0 for v in gdp_blank_counts.values()),

    "turnover_country_changes_79":
        int(turnover_country_changed) == 79,

    "gdp_country_changes_47":
        int(gdp_country_changed) == 47,

    "turnover_type_changes_1":
        int(turnover_type_changed) == 1,

    "gdp_type_changes_0":
        int(gdp_type_changed) == 0,

    "turnover_activity_changes_0":
        int(turnover_activity_changed) == 0,

    "gdp_activity_changes_2":
        int(gdp_activity_changed) == 2,

    "employee_complete_154":
        int(complete.sum()) == 154,

    "employee_missing_146":
        int(missing.sum()) == 146,

    "employee_partial_0":
        int(partial.sum()) == 0,

    "employee_complete_consistent":
        complete_with_missing_field == 0,

    "employee_missing_consistent":
        missing_with_present_field == 0,

    "point_dates_150":
        int(point_mask.sum()) == 150,

    "reporting_periods_3":
        int(period_mask.sum()) == 3,

    "invalid_dates_1":
        int(invalid_mask.sum()) == 1,

    "missing_dates_146":
        int(missing_date_mask.sum()) == 146,

    "point_dates_have_standardised_value":
        point_without_standardised_date == 0,

    "nonpoint_dates_not_invented":
        nonpoint_with_standardised_date == 0,

    "danish_crown_anomaly_preserved":
        danish_ok,

    "icmif_rows_correctly_flagged":
        icmif_ok,

    "turnover_key_collisions_0":
        turnover_duplicate_keys == 0,

    "gdp_key_collisions_0":
        gdp_duplicate_keys == 0,

    "organisation_overlap_261":
        overlap == 261,

    "turnover_only_39":
        turnover_only == 39,

    "gdp_only_39":
        gdp_only == 39,

    "employee_flag_domain_clean":
        len(unexpected_employee_availability) == 0,

    "date_type_domain_clean":
        len(unexpected_date_types) == 0,

    "date_quality_domain_clean":
        len(unexpected_date_quality) == 0,

    "gdp_activity_flag_domain_clean":
        len(unexpected_gdp_activity_flags) == 0,
}

print("\n[10] FINAL QA CHECKS")

failed = []

for name, passed in checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

    if not passed:
        failed.append(name)


print("\n" + "=" * 92)

if not failed:
    print("STEP 08C CORRECTED FINAL CLEANED DATASET QA: PASS")
else:
    print("STEP 08C CORRECTED FINAL CLEANED DATASET QA: REVIEW REQUIRED")
    print("Failed checks:")
    for item in failed:
        print(f"  - {item}")

print("=" * 92)

print("\nRead-only QA:")
print("- No raw dataset was modified.")
print("- No cleaned dataset was modified.")
print("- No missing value was imputed.")
print("- No new organisation match was created.")


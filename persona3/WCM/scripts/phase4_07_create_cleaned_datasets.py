import pandas as pd
import re
import unicodedata
from pathlib import Path
from datetime import datetime

print("=" * 90)
print("PHASE 4 - STEP 07")
print("CREATE AND VERIFY CLEANED WCM DATASETS")
print("=" * 90)

turnover_input = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

gdp_input = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv"
)

output_dir = Path("persona3/WCM/cleaned_data")
output_dir.mkdir(parents=True, exist_ok=True)

turnover_output = output_dir / "wcm_top300_turnover_cleaned.csv"
gdp_output = output_dir / "wcm_top300_turnover_gdp_per_capita_cleaned.csv"

turnover_raw = pd.read_csv(turnover_input)
gdp_raw = pd.read_csv(gdp_input)

turnover = turnover_raw.copy()
gdp = gdp_raw.copy()

print("\n[1] INPUT")
print(f"Turnover rows: {len(turnover)}")
print(f"GDP rows:      {len(gdp)}")


# ---------------------------------------------------------------------
# Organisation matching
# ---------------------------------------------------------------------

def basic_key(name):
    s = unicodedata.normalize("NFKC", str(name))
    s = s.casefold().strip()
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*-\s*", "-", s)
    s = re.sub(r"\s*/\s*", "/", s)
    return s


alias_groups = {
    "alias_gesco": {
        "turnover": "Gesco",
        "gdp": "GESCO SOCIETA' COOPERATIVA AGRICOLA IN BREVE GESCO S.C.A.",
    },
    "alias_sacmi": {
        "turnover": "SACMI",
        "gdp": (
            "SACMI COOPERATIVA MECCANICI IMOLA SOCIETA' "
            "COOPERATIVA IN BREVE SACMI IMOLA S.C."
        ),
    },
    "alias_kokumin": {
        "turnover": "Kokumin Kyosai Co-op - Zenrosai",
        "gdp": "Kokumin Kyosai Co-op (Zenrosai)",
    },
    "alias_sok": {
        "turnover": "SOK (S- Group)",
        "gdp": "SOK (S- Group)*",
    },
}

turnover_alias_map = {
    basic_key(v["turnover"]): k
    for k, v in alias_groups.items()
}

gdp_alias_map = {
    basic_key(v["gdp"]): k
    for k, v in alias_groups.items()
}


def turnover_match_key(name):
    key = basic_key(name)
    return turnover_alias_map.get(key, key)


def gdp_match_key(name):
    key = basic_key(name)
    return gdp_alias_map.get(key, key)


turnover["organisation_name_standardised"] = (
    turnover["organisation"].astype(str).str.strip()
)

gdp["organisation_name_standardised"] = (
    gdp["organisation"].astype(str).str.strip()
)

turnover["organisation_match_key"] = (
    turnover["organisation"].map(turnover_match_key)
)

gdp["organisation_match_key"] = (
    gdp["organisation"].map(gdp_match_key)
)


# ---------------------------------------------------------------------
# Country
# ---------------------------------------------------------------------

country_map = {
    "USA": "United States",
    "United States of America": "United States",
}

turnover["country_standardised"] = (
    turnover["country"].replace(country_map)
)

gdp["country_standardised"] = (
    gdp["country"].replace(country_map)
)


# ---------------------------------------------------------------------
# Economic activity
# ---------------------------------------------------------------------

turnover["economic_activity_standardised"] = (
    turnover["economic_activity"]
)

gdp["economic_activity_standardised"] = (
    gdp["economic_activity"]
)

gdp["economic_activity_quality_flag"] = "SOURCE_VALUE_RETAINED"

gdp_icmif_mask = gdp["economic_activity"] == "ICMIF"

gdp.loc[
    gdp_icmif_mask,
    "economic_activity_standardised"
] = "Insurance"

gdp.loc[
    gdp_icmif_mask,
    "economic_activity_quality_flag"
] = "SOURCE_ICMIF_STANDARDISED_TO_INSURANCE"


# ---------------------------------------------------------------------
# Organisation type
# ---------------------------------------------------------------------

type_map = {
    "Producer+Consumer/ User": "Producer+Consumer/User",
}

turnover["type_standardised"] = (
    turnover["type"].replace(type_map)
)

gdp["type_standardised"] = (
    gdp["type"].replace(type_map)
)


# ---------------------------------------------------------------------
# Employee fields - turnover dataset only
# ---------------------------------------------------------------------

turnover["employee_measure_type_standardised"] = (
    turnover["employee_measure_type"]
)

turnover["employee_data_source_standardised"] = (
    turnover["employee_data_source"]
)

turnover.loc[
    turnover["employee_data_source"] == "existing list",
    "employee_data_source_standardised"
] = "Existing list"


employee_fields = [
    "employees_2023",
    "employee_reference_date",
    "employee_measure_type",
    "employee_data_source",
]

all_missing = turnover[employee_fields].isna().all(axis=1)
all_present = turnover[employee_fields].notna().all(axis=1)

turnover["employee_data_availability_flag"] = "PARTIAL"

turnover.loc[
    all_missing,
    "employee_data_availability_flag"
] = "MISSING"

turnover.loc[
    all_present,
    "employee_data_availability_flag"
] = "COMPLETE"


def parse_employee_reference(value):

    if pd.isna(value):
        return pd.NA, "MISSING", "MISSING"

    raw = str(value).strip()

    if re.fullmatch(r"\d{4}[-/]\d{4}", raw):
        return (
            pd.NA,
            "REPORTING_PERIOD",
            "REPORTING_PERIOD_RETAINED_RAW",
        )

    for fmt in ("%d/%m/%y", "%d/%m/%Y"):
        try:
            parsed = datetime.strptime(raw, fmt)
            return (
                parsed.strftime("%Y-%m-%d"),
                "POINT_DATE",
                "VALID_STANDARDISED_DATE",
            )
        except ValueError:
            pass

    return (
        pd.NA,
        "INVALID_SOURCE_DATE",
        "INVALID_SOURCE_DATE_RETAINED_RAW",
    )


parsed_dates = turnover["employee_reference_date"].apply(
    parse_employee_reference
)

turnover["employee_reference_date_standardised"] = [
    x[0] for x in parsed_dates
]

turnover["employee_reference_period_raw_type"] = [
    x[1] for x in parsed_dates
]

turnover["employee_reference_date_quality_flag"] = [
    x[2] for x in parsed_dates
]


# ---------------------------------------------------------------------
# Source standardisation / quality flags
# ---------------------------------------------------------------------

turnover["source_quality_flag"] = "SOURCE_VALUE_RETAINED"

gdp["source_standardised"] = gdp["source"]
gdp["source_quality_flag"] = "SOURCE_VALUE_RETAINED"


# ---------------------------------------------------------------------
# Arrange added fields according to the Phase 4 schema
# ---------------------------------------------------------------------

turnover_added = [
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

gdp_added = [
    "organisation_name_standardised",
    "organisation_match_key",
    "country_standardised",
    "economic_activity_standardised",
    "economic_activity_quality_flag",
    "type_standardised",
    "source_standardised",
    "source_quality_flag",
]

turnover = turnover[
    list(turnover_raw.columns) + turnover_added
]

gdp = gdp[
    list(gdp_raw.columns) + gdp_added
]


# ---------------------------------------------------------------------
# Pre-write safety checks
# ---------------------------------------------------------------------

prewrite_checks = {
    "turnover_rows_300": len(turnover) == 300,
    "gdp_rows_300": len(gdp) == 300,
    "turnover_columns_26": len(turnover.columns) == 26,
    "gdp_columns_18": len(gdp.columns) == 18,
    "turnover_raw_columns_preserved": (
        list(turnover.columns[:len(turnover_raw.columns)])
        == list(turnover_raw.columns)
    ),
    "gdp_raw_columns_preserved": (
        list(gdp.columns[:len(gdp_raw.columns)])
        == list(gdp_raw.columns)
    ),
}

print("\n[2] PRE-WRITE CHECKS")

for name, passed in prewrite_checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

if not all(prewrite_checks.values()):
    print("\nPRE-WRITE VALIDATION FAILED.")
    print("No cleaned CSV was written.")
    raise SystemExit(1)


# ---------------------------------------------------------------------
# Write cleaned datasets
# ---------------------------------------------------------------------

turnover.to_csv(
    turnover_output,
    index=False,
    encoding="utf-8-sig",
)

gdp.to_csv(
    gdp_output,
    index=False,
    encoding="utf-8-sig",
)

print("\n[3] FILES WRITTEN")
print(turnover_output)
print(gdp_output)


# ---------------------------------------------------------------------
# Reload files from disk
# ---------------------------------------------------------------------

turnover_check = pd.read_csv(turnover_output)
gdp_check = pd.read_csv(gdp_output)

print("\n[4] RELOAD CHECK")
print(
    f"Turnover: {len(turnover_check)} rows x "
    f"{len(turnover_check.columns)} columns"
)
print(
    f"GDP:      {len(gdp_check)} rows x "
    f"{len(gdp_check.columns)} columns"
)


# ---------------------------------------------------------------------
# Verify raw columns survived unchanged after write/reload
# ---------------------------------------------------------------------

turnover_raw_preserved = (
    turnover_check[list(turnover_raw.columns)]
    .fillna("<NA>")
    .astype(str)
    .equals(
        turnover_raw[list(turnover_raw.columns)]
        .fillna("<NA>")
        .astype(str)
    )
)

gdp_raw_preserved = (
    gdp_check[list(gdp_raw.columns)]
    .fillna("<NA>")
    .astype(str)
    .equals(
        gdp_raw[list(gdp_raw.columns)]
        .fillna("<NA>")
        .astype(str)
    )
)


# ---------------------------------------------------------------------
# Final validation of saved files
# ---------------------------------------------------------------------

controlled_overlap = len(
    set(turnover_check["organisation_match_key"])
    & set(gdp_check["organisation_match_key"])
)

turnover_collisions = (
    turnover_check["organisation_match_key"]
    .value_counts()
    .loc[lambda x: x > 1]
)

gdp_collisions = (
    gdp_check["organisation_match_key"]
    .value_counts()
    .loc[lambda x: x > 1]
)

final_checks = {
    "turnover_rows_300":
        len(turnover_check) == 300,

    "gdp_rows_300":
        len(gdp_check) == 300,

    "turnover_columns_26":
        len(turnover_check.columns) == 26,

    "gdp_columns_18":
        len(gdp_check.columns) == 18,

    "turnover_raw_values_preserved":
        turnover_raw_preserved,

    "gdp_raw_values_preserved":
        gdp_raw_preserved,

    "turnover_us_79":
        (
            turnover_check["country_standardised"]
            == "United States"
        ).sum() == 79,

    "gdp_us_47":
        (
            gdp_check["country_standardised"]
            == "United States"
        ).sum() == 47,

    "gdp_icmif_flags_2":
        (
            gdp_check["economic_activity_quality_flag"]
            == "SOURCE_ICMIF_STANDARDISED_TO_INSURANCE"
        ).sum() == 2,

    "employee_complete_154":
        (
            turnover_check["employee_data_availability_flag"]
            == "COMPLETE"
        ).sum() == 154,

    "employee_missing_146":
        (
            turnover_check["employee_data_availability_flag"]
            == "MISSING"
        ).sum() == 146,

    "employee_partial_0":
        (
            turnover_check["employee_data_availability_flag"]
            == "PARTIAL"
        ).sum() == 0,

    "valid_point_dates_150":
        (
            turnover_check["employee_reference_period_raw_type"]
            == "POINT_DATE"
        ).sum() == 150,

    "reporting_periods_3":
        (
            turnover_check["employee_reference_period_raw_type"]
            == "REPORTING_PERIOD"
        ).sum() == 3,

    "invalid_source_dates_1":
        (
            turnover_check["employee_reference_period_raw_type"]
            == "INVALID_SOURCE_DATE"
        ).sum() == 1,

    "organisation_overlap_261":
        controlled_overlap == 261,

    "turnover_collision_0":
        len(turnover_collisions) == 0,

    "gdp_collision_0":
        len(gdp_collisions) == 0,
}

print("\n[5] FINAL SAVED-FILE CHECKS")

for name, passed in final_checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")


print("\n[6] KEY SAVED-DATA RESULTS")
print(f"Controlled organisation overlap: {controlled_overlap}")
print(f"Turnover collisions:             {len(turnover_collisions)}")
print(f"GDP collisions:                  {len(gdp_collisions)}")

print(
    "Employee availability:",
    turnover_check[
        "employee_data_availability_flag"
    ].value_counts().to_dict()
)

print(
    "GDP ICMIF flags:",
    (
        gdp_check["economic_activity_quality_flag"]
        == "SOURCE_ICMIF_STANDARDISED_TO_INSURANCE"
    ).sum()
)


print("\n" + "=" * 90)

if all(final_checks.values()):
    print("STEP 07 CLEANED DATASET CREATION: PASS")
else:
    print("STEP 07 CLEANED DATASET CREATION: REVIEW REQUIRED")

print("=" * 90)

print("\nRaw source CSV files were not modified.")
print("Cleaned values were added in separate columns.")
print("Missing employee data was not imputed.")
print("Source-level raw classifications were preserved.")
print("No fuzzy organisation match was automatically accepted.")

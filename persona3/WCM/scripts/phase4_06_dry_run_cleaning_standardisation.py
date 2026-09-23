import pandas as pd
import re
import unicodedata
from pathlib import Path
from datetime import datetime

print("=" * 88)
print("PHASE 4 - STEP 06")
print("DRY-RUN APPROVED CLEANING & STANDARDISATION RULES")
print("=" * 88)

turnover_path = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)
gdp_path = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv"
)

turnover = pd.read_csv(turnover_path)
gdp = pd.read_csv(gdp_path)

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
# Country standardisation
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
# Type standardisation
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
# Economic activity
# ---------------------------------------------------------------------

turnover["economic_activity_standardised"] = (
    turnover["economic_activity"]
)

gdp["economic_activity_standardised"] = (
    gdp["economic_activity"]
)

gdp["economic_activity_quality_flag"] = "SOURCE_VALUE_RETAINED"

gdp_icmif_mask = (
    gdp["economic_activity"] == "ICMIF"
)

gdp.loc[
    gdp_icmif_mask,
    "economic_activity_standardised"
] = "Insurance"

gdp.loc[
    gdp_icmif_mask,
    "economic_activity_quality_flag"
] = "SOURCE_ICMIF_STANDARDISED_TO_INSURANCE"


# ---------------------------------------------------------------------
# Employee source standardisation
# ---------------------------------------------------------------------

turnover["employee_data_source_standardised"] = (
    turnover["employee_data_source"]
)

turnover.loc[
    turnover["employee_data_source"] == "existing list",
    "employee_data_source_standardised"
] = "Existing list"


# ---------------------------------------------------------------------
# Employee measure type
# ---------------------------------------------------------------------

turnover["employee_measure_type_standardised"] = (
    turnover["employee_measure_type"]
)


# ---------------------------------------------------------------------
# Employee availability
# ---------------------------------------------------------------------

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


# ---------------------------------------------------------------------
# Employee reference date / period
# ---------------------------------------------------------------------

turnover["employee_reference_date_standardised"] = pd.NA
turnover["employee_reference_period_raw_type"] = pd.NA
turnover["employee_reference_date_quality_flag"] = pd.NA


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
# Source quality flags
# ---------------------------------------------------------------------

turnover["source_quality_flag"] = "SOURCE_VALUE_RETAINED"
gdp["source_standardised"] = gdp["source"]
gdp["source_quality_flag"] = "SOURCE_VALUE_RETAINED"


# ---------------------------------------------------------------------
# Validation summaries
# ---------------------------------------------------------------------

print("\n[2] COUNTRY STANDARDISATION")
print(
    "Turnover United States:",
    (turnover["country_standardised"] == "United States").sum()
)
print(
    "GDP United States:",
    (gdp["country_standardised"] == "United States").sum()
)

print("\n[3] TYPE STANDARDISATION")
print(
    "Turnover Producer+Consumer/User:",
    (turnover["type_standardised"] == "Producer+Consumer/User").sum()
)
print(
    "GDP Producer+Consumer/User:",
    (gdp["type_standardised"] == "Producer+Consumer/User").sum()
)

print("\n[4] GDP ICMIF STANDARDISATION")
print("Raw ICMIF:", gdp_icmif_mask.sum())
print(
    "Flagged ICMIF:",
    (
        gdp["economic_activity_quality_flag"]
        == "SOURCE_ICMIF_STANDARDISED_TO_INSURANCE"
    ).sum()
)

print("\n[5] EMPLOYEE SOURCE STANDARDISATION")
print(
    "Raw lowercase 'existing list':",
    (turnover["employee_data_source"] == "existing list").sum()
)
print(
    "Standardised 'Existing list':",
    (
        turnover["employee_data_source_standardised"]
        == "Existing list"
    ).sum()
)

print("\n[6] EMPLOYEE AVAILABILITY")
print(
    turnover["employee_data_availability_flag"]
    .value_counts(dropna=False)
    .to_string()
)

print("\n[7] EMPLOYEE REFERENCE DATE STATUS")
print(
    turnover["employee_reference_period_raw_type"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nQuality flags:")
print(
    turnover["employee_reference_date_quality_flag"]
    .value_counts(dropna=False)
    .to_string()
)

print("\n[8] ORGANISATION MATCHING")
controlled_overlap = len(
    set(turnover["organisation_match_key"])
    & set(gdp["organisation_match_key"])
)

turnover_collisions = (
    turnover["organisation_match_key"]
    .value_counts()
    .loc[lambda x: x > 1]
)

gdp_collisions = (
    gdp["organisation_match_key"]
    .value_counts()
    .loc[lambda x: x > 1]
)

print(f"Controlled overlap:  {controlled_overlap}")
print(f"Turnover collisions: {len(turnover_collisions)}")
print(f"GDP collisions:      {len(gdp_collisions)}")


# ---------------------------------------------------------------------
# Final expected-result checks
# ---------------------------------------------------------------------

checks = {
    "turnover_rows_300": len(turnover) == 300,
    "gdp_rows_300": len(gdp) == 300,

    "turnover_us_standardised_79": (
        (turnover["country_standardised"] == "United States").sum()
        == 79
    ),

    "gdp_us_standardised_47": (
        (gdp["country_standardised"] == "United States").sum()
        == 47
    ),

    "gdp_icmif_2": gdp_icmif_mask.sum() == 2,

    "gdp_icmif_flags_2": (
        (
            gdp["economic_activity_quality_flag"]
            == "SOURCE_ICMIF_STANDARDISED_TO_INSURANCE"
        ).sum()
        == 2
    ),

    "employee_complete_154": (
        (turnover["employee_data_availability_flag"] == "COMPLETE").sum()
        == 154
    ),

    "employee_missing_146": (
        (turnover["employee_data_availability_flag"] == "MISSING").sum()
        == 146
    ),

    "employee_partial_0": (
        (turnover["employee_data_availability_flag"] == "PARTIAL").sum()
        == 0
    ),

    "valid_point_dates_150": (
        (turnover["employee_reference_period_raw_type"] == "POINT_DATE").sum()
        == 150
    ),

    "reporting_periods_3": (
        (
            turnover["employee_reference_period_raw_type"]
            == "REPORTING_PERIOD"
        ).sum()
        == 3
    ),

    "invalid_source_dates_1": (
        (
            turnover["employee_reference_period_raw_type"]
            == "INVALID_SOURCE_DATE"
        ).sum()
        == 1
    ),

    "missing_reference_dates_146": (
        (
            turnover["employee_reference_period_raw_type"]
            == "MISSING"
        ).sum()
        == 146
    ),

    "organisation_overlap_261": controlled_overlap == 261,

    "turnover_collision_0": len(turnover_collisions) == 0,
    "gdp_collision_0": len(gdp_collisions) == 0,
}

print("\n[9] FINAL DRY-RUN CHECKS")

for name, passed in checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

print("\n" + "=" * 88)

if all(checks.values()):
    print("STEP 06 DRY-RUN RESULT: PASS")
else:
    print("STEP 06 DRY-RUN RESULT: REVIEW REQUIRED")

print("=" * 88)

print("\nNo raw CSV was modified.")
print("No cleaned CSV was written.")
print("No missing value was imputed.")
print("No fuzzy organisation match was accepted.")

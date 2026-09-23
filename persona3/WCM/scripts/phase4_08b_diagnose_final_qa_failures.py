import pandas as pd
from pathlib import Path

print("=" * 88)
print("PHASE 4 - STEP 08B")
print("DIAGNOSE FINAL QA FAILURES")
print("=" * 88)

turnover_raw_path = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

gdp_raw_path = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv"
)

turnover_clean_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_cleaned.csv"
)

gdp_clean_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv"
)

turnover_raw = pd.read_csv(turnover_raw_path)
gdp_raw = pd.read_csv(gdp_raw_path)

turnover = pd.read_csv(turnover_clean_path)
gdp = pd.read_csv(gdp_clean_path)


# ---------------------------------------------------------------------
# ISSUE 1: GDP type standardisation expectation
# ---------------------------------------------------------------------

print("\n[1] RAW TYPE VALUES CONTAINING 'Producer+Consumer'")

for label, df in [
    ("TURNOVER RAW", turnover_raw),
    ("GDP RAW", gdp_raw),
]:

    mask = (
        df["type"]
        .fillna("")
        .astype(str)
        .str.contains(
            "Producer.*Consumer",
            case=False,
            regex=True,
        )
    )

    result = df.loc[
        mask,
        ["rank_2023", "organisation", "type"]
    ]

    print(f"\n{label}")
    print(f"Rows found: {len(result)}")

    if len(result):
        print(result.to_string(index=False))


print("\n[2] TYPE RAW -> STANDARDISED CHANGES")

for label, df in [
    ("TURNOVER CLEANED", turnover),
    ("GDP CLEANED", gdp),
]:

    changed = df.loc[
        df["type"] != df["type_standardised"],
        [
            "rank_2023",
            "organisation",
            "type",
            "type_standardised",
        ],
    ]

    print(f"\n{label}")
    print(f"Changed rows: {len(changed)}")

    if len(changed):
        print(changed.to_string(index=False))


# ---------------------------------------------------------------------
# ISSUE 2: Danish Crown exact organisation name
# ---------------------------------------------------------------------

print("\n[3] SEARCH ORGANISATION NAMES FOR 'DANISH' OR 'CROWN'")

for label, df in [
    ("TURNOVER RAW", turnover_raw),
    ("TURNOVER CLEANED", turnover),
    ("GDP RAW", gdp_raw),
    ("GDP CLEANED", gdp),
]:

    names = df["organisation"].fillna("").astype(str)

    mask = (
        names.str.contains("danish", case=False, regex=False)
        | names.str.contains("crown", case=False, regex=False)
    )

    columns = [
        c for c in [
            "rank_2023",
            "organisation",
            "country",
            "economic_activity",
            "type",
            "employees_2023",
            "employee_reference_date",
            "employee_reference_date_standardised",
            "employee_reference_period_raw_type",
            "employee_reference_date_quality_flag",
            "source_pdf_page",
        ]
        if c in df.columns
    ]

    result = df.loc[mask, columns]

    print(f"\n{label}")
    print(f"Rows found: {len(result)}")

    if len(result):
        print(result.to_string(index=False))


# ---------------------------------------------------------------------
# Direct search for the known anomalous raw date
# ---------------------------------------------------------------------

print("\n[4] SEARCH FOR RAW DATE '31/9/2023'")

for label, df in [
    ("TURNOVER RAW", turnover_raw),
    ("TURNOVER CLEANED", turnover),
]:

    mask = (
        df["employee_reference_date"]
        .fillna("")
        .astype(str)
        .str.strip()
        == "31/9/2023"
    )

    columns = [
        c for c in [
            "rank_2023",
            "organisation",
            "country",
            "employees_2023",
            "employee_reference_date",
            "employee_reference_date_standardised",
            "employee_reference_period_raw_type",
            "employee_reference_date_quality_flag",
            "source_pdf_page",
        ]
        if c in df.columns
    ]

    result = df.loc[mask, columns]

    print(f"\n{label}")
    print(f"Rows found: {len(result)}")

    if len(result):
        print(result.to_string(index=False))


# ---------------------------------------------------------------------
# Verify the single invalid-date row independently of organisation name
# ---------------------------------------------------------------------

print("\n[5] INVALID SOURCE DATE ROWS IN CLEANED TURNOVER")

invalid = turnover.loc[
    turnover["employee_reference_period_raw_type"]
    == "INVALID_SOURCE_DATE",
    [
        "rank_2023",
        "organisation",
        "country",
        "employees_2023",
        "employee_reference_date",
        "employee_reference_date_standardised",
        "employee_reference_period_raw_type",
        "employee_reference_date_quality_flag",
        "source_pdf_page",
    ],
]

print(f"Invalid rows found: {len(invalid)}")

if len(invalid):
    print(invalid.to_string(index=False))


print("\n" + "=" * 88)
print("STEP 08B DIAGNOSTIC COMPLETE")
print("=" * 88)

print("\nRead-only diagnostic.")
print("No raw dataset was modified.")
print("No cleaned dataset was modified.")

from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03t_r19_geographic_workforce_pressure_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03t_r19_geographic_workforce_pressure_evidence.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


def find_columns(df, detector):
    return [
        col for col in df.columns
        if detector(normalise(col))
    ]


# ---------------------------------------------------------------------
# Dimension detectors
# ---------------------------------------------------------------------

def is_geography_field(n):
    return n in {
        "state",
        "state_territory",
        "state_or_territory",
        "territory",
    }


def is_occupation_field(n):
    return (
        "occupation" in n
        or "anzsco" in n
        or n in {
            "occupation_name",
            "occupation_code",
            "workforce_occupation",
            "job_role",
        }
    )


def is_industry_field(n):
    return (
        n in {
            "industry",
            "sector",
            "industry_sector",
            "sector_industry",
        }
        or n.endswith("_industry")
        or n.endswith("_sector")
    )


def is_employment_field(n):
    return (
        "employment" in n
        or n in {
            "employees",
            "employee_count",
            "workforce_count",
            "staff_count",
        }
    )


# ---------------------------------------------------------------------
# Workforce-pressure detectors
# ---------------------------------------------------------------------

def is_shortage_field(n):
    terms = [
        "shortage",
        "shortage_status",
        "shortage_severity",
        "labour_shortage",
        "labor_shortage",
        "skills_shortage",
        "skill_shortage",
    ]

    return any(term in n for term in terms)


def is_recruitment_difficulty_field(n):
    terms = [
        "recruitment_difficulty",
        "recruiting_difficulty",
        "hiring_difficulty",
        "difficulty_recruiting",
        "difficulty_hiring",
        "hard_to_fill",
        "recruitment_challenge",
        "hiring_challenge",
    ]

    return any(term in n for term in terms)


def is_vacancy_field(n):
    terms = [
        "vacancy",
        "vacancies",
        "vacant_position",
        "vacant_positions",
        "unfilled_position",
        "unfilled_positions",
        "job_opening",
        "job_openings",
    ]

    return any(term in n for term in terms)


def is_projection_field(n):
    future_terms = [
        "projected",
        "projection",
        "forecast",
        "forecasted",
        "future_demand",
        "future_employment",
        "employment_outlook",
        "workforce_demand",
        "demand_growth",
    ]

    return any(term in n for term in future_terms)


def is_retention_field(n):
    terms = [
        "employee_retention",
        "staff_retention",
        "workforce_retention",
        "retention_rate",
        "employee_turnover",
        "staff_turnover",
        "attrition",
        "attrition_rate",
    ]

    return any(term in n for term in terms)


def is_period_field(n):
    return (
        n in {
            "year",
            "period",
            "financial_year",
            "fy",
            "reporting_period",
        }
        or "period" in n
    )


# ---------------------------------------------------------------------
# Inspect all structured NME CSV datasets
# ---------------------------------------------------------------------

audit_rows = []
evidence_rows = []

csv_files = sorted(DATA_DIR.rglob("*.csv"))

print("=" * 112)
print("R19 — GEOGRAPHIC WORKFORCE PRESSURE INSPECTION")
print("=" * 112)

for path in csv_files:

    try:
        df = pd.read_csv(path)

    except Exception as exc:
        print(f"\nFAILED TO READ: {path}")
        print(f"ERROR: {exc}")
        continue

    geography_cols = find_columns(
        df,
        is_geography_field,
    )

    occupation_cols = find_columns(
        df,
        is_occupation_field,
    )

    industry_cols = find_columns(
        df,
        is_industry_field,
    )

    employment_cols = find_columns(
        df,
        is_employment_field,
    )

    shortage_cols = find_columns(
        df,
        is_shortage_field,
    )

    recruitment_cols = find_columns(
        df,
        is_recruitment_difficulty_field,
    )

    vacancy_cols = find_columns(
        df,
        is_vacancy_field,
    )

    projection_cols = find_columns(
        df,
        is_projection_field,
    )

    retention_cols = find_columns(
        df,
        is_retention_field,
    )

    period_cols = find_columns(
        df,
        is_period_field,
    )

    pressure_cols = list(dict.fromkeys(
        shortage_cols
        + recruitment_cols
        + vacancy_cols
        + projection_cols
        + retention_cols
    ))

    has_geography = len(geography_cols) > 0
    has_occupation = len(occupation_cols) > 0
    has_industry = len(industry_cols) > 0
    has_employment = len(employment_cols) > 0
    has_pressure = len(pressure_cols) > 0
    has_period = len(period_cols) > 0

    has_geo_employment = (
        has_geography
        and has_employment
    )

    has_geo_pressure = (
        has_geography
        and has_pressure
    )

    has_geo_occ_pressure = (
        has_geography
        and has_occupation
        and has_pressure
    )

    has_geo_industry_pressure = (
        has_geography
        and has_industry
        and has_pressure
    )

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),

        "Geography_Field_Count": len(geography_cols),
        "Geography_Fields": " | ".join(geography_cols),

        "Occupation_Field_Count": len(occupation_cols),
        "Occupation_Fields": " | ".join(occupation_cols),

        "Industry_Field_Count": len(industry_cols),
        "Industry_Fields": " | ".join(industry_cols),

        "Employment_Field_Count": len(employment_cols),
        "Employment_Fields": " | ".join(employment_cols),

        "Shortage_Field_Count": len(shortage_cols),
        "Shortage_Fields": " | ".join(shortage_cols),

        "Recruitment_Difficulty_Field_Count": len(recruitment_cols),
        "Recruitment_Difficulty_Fields": " | ".join(recruitment_cols),

        "Vacancy_Field_Count": len(vacancy_cols),
        "Vacancy_Fields": " | ".join(vacancy_cols),

        "Projection_Field_Count": len(projection_cols),
        "Projection_Fields": " | ".join(projection_cols),

        "Retention_Field_Count": len(retention_cols),
        "Retention_Fields": " | ".join(retention_cols),

        "Pressure_Field_Count": len(pressure_cols),
        "Pressure_Fields": " | ".join(pressure_cols),

        "Has_Geography": has_geography,
        "Has_Occupation": has_occupation,
        "Has_Industry": has_industry,
        "Has_Employment": has_employment,
        "Has_Workforce_Pressure": has_pressure,
        "Has_Period": has_period,

        "Has_Geography_Employment": has_geo_employment,
        "Has_Geography_Pressure": has_geo_pressure,
        "Has_Geography_Occupation_Pressure":
            has_geo_occ_pressure,
        "Has_Geography_Industry_Pressure":
            has_geo_industry_pressure,
    })

    # Print datasets that contain geography, employment,
    # occupation or workforce-pressure information.
    if (
        has_geography
        or has_employment
        or has_occupation
        or has_pressure
    ):

        print("\n" + "-" * 112)
        print(f"FILE: {path.as_posix()}")

        print(
            "  GEOGRAPHY FIELDS: "
            + (
                " | ".join(geography_cols)
                if geography_cols
                else "(none)"
            )
        )

        print(
            "  OCCUPATION FIELDS: "
            + (
                " | ".join(occupation_cols)
                if occupation_cols
                else "(none)"
            )
        )

        print(
            "  INDUSTRY FIELDS: "
            + (
                " | ".join(industry_cols)
                if industry_cols
                else "(none)"
            )
        )

        print(
            "  EMPLOYMENT FIELDS: "
            + (
                " | ".join(employment_cols)
                if employment_cols
                else "(none)"
            )
        )

        print(
            "  WORKFORCE PRESSURE FIELDS: "
            + (
                " | ".join(pressure_cols)
                if pressure_cols
                else "(none)"
            )
        )

        print(
            "  GEOGRAPHY × EMPLOYMENT: "
            + (
                "YES"
                if has_geo_employment
                else "NO"
            )
        )

        print(
            "  GEOGRAPHY × WORKFORCE PRESSURE: "
            + (
                "YES"
                if has_geo_pressure
                else "NO"
            )
        )

    # Save evidence for geography, employment and pressure fields.
    evidence_groups = [
        ("Geography", geography_cols),
        ("Occupation", occupation_cols),
        ("Industry", industry_cols),
        ("Employment context", employment_cols),
        ("Shortage pressure", shortage_cols),
        ("Recruitment difficulty", recruitment_cols),
        ("Vacancy pressure", vacancy_cols),
        ("Projected demand", projection_cols),
        ("Retention pressure", retention_cols),
    ]

    for evidence_type, columns in evidence_groups:

        for col in columns:

            values = (
                df[col]
                .dropna()
                .astype(str)
                .str.strip()
            )

            values = values[values != ""]
            unique_values = values.unique().tolist()

            evidence_rows.append({
                "Dataset": path.name,
                "Relative_Path":
                    path.relative_to(BASE).as_posix(),
                "Evidence_Type": evidence_type,
                "Field": col,
                "Non_Null_Values": len(values),
                "Distinct_Values": len(unique_values),
                "Sample_Values":
                    " | ".join(unique_values[:15]),
                "Has_Geography": has_geography,
                "Has_Occupation": has_occupation,
                "Has_Industry": has_industry,
                "Has_Employment": has_employment,
                "Has_Workforce_Pressure":
                    has_pressure,
                "Has_Geography_Employment":
                    has_geo_employment,
                "Has_Geography_Pressure":
                    has_geo_pressure,
            })


# ---------------------------------------------------------------------
# Save outputs
# ---------------------------------------------------------------------

audit_df = pd.DataFrame(audit_rows)

evidence_columns = [
    "Dataset",
    "Relative_Path",
    "Evidence_Type",
    "Field",
    "Non_Null_Values",
    "Distinct_Values",
    "Sample_Values",
    "Has_Geography",
    "Has_Occupation",
    "Has_Industry",
    "Has_Employment",
    "Has_Workforce_Pressure",
    "Has_Geography_Employment",
    "Has_Geography_Pressure",
]

evidence_df = pd.DataFrame(
    evidence_rows,
    columns=evidence_columns,
)

audit_df.to_csv(
    AUDIT_OUT,
    index=False,
    encoding="utf-8-sig",
)

evidence_df.to_csv(
    EVIDENCE_OUT,
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------

datasets_with_geography = int(
    audit_df["Has_Geography"].sum()
)

datasets_with_occupation = int(
    audit_df["Has_Occupation"].sum()
)

datasets_with_industry = int(
    audit_df["Has_Industry"].sum()
)

datasets_with_employment = int(
    audit_df["Has_Employment"].sum()
)

datasets_with_pressure = int(
    audit_df["Has_Workforce_Pressure"].sum()
)

datasets_with_geo_employment = int(
    audit_df["Has_Geography_Employment"].sum()
)

datasets_with_geo_pressure = int(
    audit_df["Has_Geography_Pressure"].sum()
)

datasets_with_geo_occ_pressure = int(
    audit_df[
        "Has_Geography_Occupation_Pressure"
    ].sum()
)

datasets_with_geo_industry_pressure = int(
    audit_df[
        "Has_Geography_Industry_Pressure"
    ].sum()
)

pressure_fields_total = int(
    audit_df["Pressure_Field_Count"].sum()
)


# ---------------------------------------------------------------------
# Australian geography coverage
# ---------------------------------------------------------------------

AU_STATES = {
    "ACT",
    "NSW",
    "NT",
    "QLD",
    "SA",
    "TAS",
    "VIC",
    "WA",
}

observed_states = set()

for _, row in evidence_df[
    evidence_df["Evidence_Type"] == "Geography"
].iterrows():

    samples = str(row["Sample_Values"]).split(" | ")

    for value in samples:
        value = value.strip().upper()

        if value in AU_STATES:
            observed_states.add(value)


# ---------------------------------------------------------------------
# Derivability
# ---------------------------------------------------------------------

geographic_context_exists = (
    datasets_with_geography > 0
)

geographic_workforce_context_exists = (
    datasets_with_geo_employment > 0
)

direct_geographic_pressure_exists = (
    datasets_with_geo_pressure > 0
)

# Employment size/change alone is not treated as workforce pressure.
# At least one explicit pressure measure must coexist with geography.
derivable_from_nme = (
    direct_geographic_pressure_exists
)


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("\n" + "=" * 112)
print("R19 GEOGRAPHIC WORKFORCE PRESSURE SEARCH SUMMARY")
print("=" * 112)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Datasets with Geography: "
    f"{datasets_with_geography}"
)

print(
    f"Australian States/Territories observed: "
    f"{len(observed_states)}/8"
)

print(
    "States/Territories: "
    + (
        ", ".join(sorted(observed_states))
        if observed_states
        else "(none)"
    )
)

print(
    f"Datasets with Occupation: "
    f"{datasets_with_occupation}"
)

print(
    f"Datasets with Industry/Sector: "
    f"{datasets_with_industry}"
)

print(
    f"Datasets with Employment: "
    f"{datasets_with_employment}"
)

print(
    f"Explicit workforce-pressure fields identified: "
    f"{pressure_fields_total}"
)

print(
    f"Datasets with explicit workforce pressure: "
    f"{datasets_with_pressure}"
)

print(
    f"Datasets with Geography + Employment: "
    f"{datasets_with_geo_employment}"
)

print(
    f"Datasets with Geography + Workforce Pressure: "
    f"{datasets_with_geo_pressure}"
)

print(
    "Datasets with Geography + Occupation + Workforce Pressure: "
    f"{datasets_with_geo_occ_pressure}"
)

print(
    "Datasets with Geography + Industry + Workforce Pressure: "
    f"{datasets_with_geo_industry_pressure}"
)


print("\n" + "=" * 112)
print("R19 DERIVABILITY CHECK")
print("=" * 112)

print(
    "Geographic context exists in NME: "
    + (
        "YES"
        if geographic_context_exists
        else "NO"
    )
)

print(
    "Geographic workforce context exists: "
    + (
        "YES"
        if geographic_workforce_context_exists
        else "NO"
    )
)

print(
    "Explicit geographic workforce pressure exists: "
    + (
        "YES"
        if direct_geographic_pressure_exists
        else "NO"
    )
)

print(
    "Geographic workforce pressure derivable from NME alone: "
    + (
        "YES"
        if derivable_from_nme
        else "NO"
    )
)


print("\n" + "=" * 112)
print("R19 REQUIRED-GRANULARITY CHECK")
print("=" * 112)

print(
    "State/Territory workforce context available: "
    + (
        "YES"
        if geographic_workforce_context_exists
        else "NO"
    )
)

print(
    "State/Territory workforce-pressure measure available: "
    + (
        "YES"
        if direct_geographic_pressure_exists
        else "NO"
    )
)

print(
    "Occupation × Geography workforce pressure available: "
    + (
        "YES"
        if datasets_with_geo_occ_pressure > 0
        else "NO"
    )
)

print(
    "Industry × Geography workforce pressure available: "
    + (
        "YES"
        if datasets_with_geo_industry_pressure > 0
        else "NO"
    )
)


print("\n" + "=" * 112)
print("R19 INSPECTION COMPLETE")
print("=" * 112)

print()
print("Full search audit saved to:")
print(AUDIT_OUT)

print()
print("Candidate evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- State/Territory coverage alone is geographic context, not workforce pressure.")
print("- Employment size or historical employment change alone is not treated as shortage pressure.")
print("- Workforce pressure requires explicit evidence such as shortage, recruitment difficulty, vacancies, projected demand or retention pressure.")
print("- Occupation is required for occupation-specific geographic workforce-pressure analysis.")
print("- Industry and State may coexist without providing workforce-pressure evidence.")
print("- External workforce-pressure data must not be silently inferred during this NME-only audit.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R19 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R19 classification.")

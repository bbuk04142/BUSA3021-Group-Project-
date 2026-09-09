from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03s_r18_cross_sector_occupation_coverage_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03s_r18_cross_sector_occupation_coverage_evidence.csv"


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


def is_occupation_field(n):
    return (
        "occupation" in n
        or "anzsco" in n
        or n in {
            "job_role",
            "workforce_occupation",
            "occupation_name",
            "occupation_code",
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


def is_state_field(n):
    return n in {
        "state",
        "state_territory",
        "state_or_territory",
    }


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

print("=" * 110)
print("R18 — CROSS-SECTOR OCCUPATION COVERAGE INSPECTION")
print("=" * 110)

for path in csv_files:

    try:
        df = pd.read_csv(path)

    except Exception as exc:
        print(f"\nFAILED TO READ: {path}")
        print(f"ERROR: {exc}")
        continue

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

    state_cols = find_columns(
        df,
        is_state_field,
    )

    period_cols = find_columns(
        df,
        is_period_field,
    )

    has_occupation = len(occupation_cols) > 0
    has_industry = len(industry_cols) > 0
    has_employment = len(employment_cols) > 0
    has_state = len(state_cols) > 0
    has_period = len(period_cols) > 0

    has_occ_industry = (
        has_occupation and has_industry
    )

    has_occ_industry_employment = (
        has_occupation
        and has_industry
        and has_employment
    )

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),

        "Occupation_Field_Count": len(occupation_cols),
        "Occupation_Fields": " | ".join(occupation_cols),

        "Industry_Field_Count": len(industry_cols),
        "Industry_Fields": " | ".join(industry_cols),

        "Employment_Field_Count": len(employment_cols),
        "Employment_Fields": " | ".join(employment_cols),

        "State_Field_Count": len(state_cols),
        "State_Fields": " | ".join(state_cols),

        "Period_Field_Count": len(period_cols),
        "Period_Fields": " | ".join(period_cols),

        "Has_Occupation": has_occupation,
        "Has_Industry": has_industry,
        "Has_Employment": has_employment,
        "Has_State": has_state,
        "Has_Period": has_period,

        "Has_Occupation_Industry": has_occ_industry,
        "Has_Occupation_Industry_Employment":
            has_occ_industry_employment,
    })

    # Print datasets containing either side of the required structure.
    if has_occupation or has_industry:

        print("\n" + "-" * 110)
        print(f"FILE: {path.as_posix()}")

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
            "  STATE FIELDS: "
            + (
                " | ".join(state_cols)
                if state_cols
                else "(none)"
            )
        )

        print(
            "  OCCUPATION × INDUSTRY: "
            + ("YES" if has_occ_industry else "NO")
        )

        print(
            "  OCCUPATION × INDUSTRY × EMPLOYMENT: "
            + (
                "YES"
                if has_occ_industry_employment
                else "NO"
            )
        )

    # Save field-level evidence.
    for col in occupation_cols:
        values = (
            df[col]
            .dropna()
            .astype(str)
            .str.strip()
        )
        values = values[values != ""]

        evidence_rows.append({
            "Dataset": path.name,
            "Relative_Path": path.relative_to(BASE).as_posix(),
            "Evidence_Type": "Occupation field",
            "Field": col,
            "Non_Null_Values": len(values),
            "Distinct_Values": values.nunique(),
            "Sample_Values": " | ".join(
                values.unique().tolist()[:15]
            ),
            "Has_Occupation": has_occupation,
            "Has_Industry": has_industry,
            "Has_Employment": has_employment,
            "Has_State": has_state,
            "Has_Occupation_Industry":
                has_occ_industry,
        })

    for col in industry_cols:
        values = (
            df[col]
            .dropna()
            .astype(str)
            .str.strip()
        )
        values = values[values != ""]

        evidence_rows.append({
            "Dataset": path.name,
            "Relative_Path": path.relative_to(BASE).as_posix(),
            "Evidence_Type": "Industry field",
            "Field": col,
            "Non_Null_Values": len(values),
            "Distinct_Values": values.nunique(),
            "Sample_Values": " | ".join(
                values.unique().tolist()[:15]
            ),
            "Has_Occupation": has_occupation,
            "Has_Industry": has_industry,
            "Has_Employment": has_employment,
            "Has_State": has_state,
            "Has_Occupation_Industry":
                has_occ_industry,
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
    "Has_Occupation",
    "Has_Industry",
    "Has_Employment",
    "Has_State",
    "Has_Occupation_Industry",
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
# Summary statistics
# ---------------------------------------------------------------------

datasets_with_occupation = int(
    audit_df["Has_Occupation"].sum()
)

datasets_with_industry = int(
    audit_df["Has_Industry"].sum()
)

datasets_with_employment = int(
    audit_df["Has_Employment"].sum()
)

datasets_with_occ_industry = int(
    audit_df["Has_Occupation_Industry"].sum()
)

datasets_with_occ_industry_employment = int(
    audit_df[
        "Has_Occupation_Industry_Employment"
    ].sum()
)

occupation_fields_total = int(
    audit_df["Occupation_Field_Count"].sum()
)

industry_fields_total = int(
    audit_df["Industry_Field_Count"].sum()
)


# ---------------------------------------------------------------------
# Derivability check
# ---------------------------------------------------------------------

direct_cross_sector_structure = (
    datasets_with_occ_industry > 0
)

occupation_spine_exists = (
    datasets_with_occupation > 0
)

industry_spine_exists = (
    datasets_with_industry > 0
)

# Cross-sector occupation coverage requires an occupation identifier
# connected to an industry/sector identifier. Industry data alone cannot
# generate occupation coverage without external occupation information.
derivable_from_nme = (
    direct_cross_sector_structure
)


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("\n" + "=" * 110)
print("R18 CROSS-SECTOR OCCUPATION COVERAGE SEARCH SUMMARY")
print("=" * 110)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Occupation fields identified: "
    f"{occupation_fields_total}"
)

print(
    f"Datasets with Occupation: "
    f"{datasets_with_occupation}"
)

print(
    f"Industry/Sector fields identified: "
    f"{industry_fields_total}"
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
    f"Datasets with Occupation + Industry/Sector: "
    f"{datasets_with_occ_industry}"
)

print(
    "Datasets with Occupation + Industry/Sector + Employment: "
    f"{datasets_with_occ_industry_employment}"
)


print("\n" + "=" * 110)
print("R18 DERIVABILITY CHECK")
print("=" * 110)

print(
    "Occupation spine exists in NME: "
    + ("YES" if occupation_spine_exists else "NO")
)

print(
    "Industry/Sector spine exists in NME: "
    + ("YES" if industry_spine_exists else "NO")
)

print(
    "Occupation × Industry/Sector structure exists: "
    + (
        "YES"
        if direct_cross_sector_structure
        else "NO"
    )
)

print(
    "Cross-sector occupation coverage derivable from NME alone: "
    + ("YES" if derivable_from_nme else "NO")
)


print("\n" + "=" * 110)
print("R18 REQUIRED-GRANULARITY CHECK")
print("=" * 110)

print(
    "Occupation-level coverage available: "
    + (
        "YES"
        if occupation_spine_exists
        else "NO"
    )
)

print(
    "Occupation × Industry coverage available: "
    + (
        "YES"
        if direct_cross_sector_structure
        else "NO"
    )
)

print(
    "Occupation × Industry × Employment available: "
    + (
        "YES"
        if datasets_with_occ_industry_employment > 0
        else "NO"
    )
)


print("\n" + "=" * 110)
print("R18 INSPECTION COMPLETE")
print("=" * 110)

print()
print("Full search audit saved to:")
print(AUDIT_OUT)

print()
print("Candidate evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- Industry/Sector coverage alone is not cross-sector occupation coverage.")
print("- Cross-sector occupation coverage requires an occupation identifier linked to industry/sector.")
print("- Industry-level employment does not reveal which occupations make up that employment.")
print("- Leadership roles such as CEO or Chair are not treated as a general workforce occupation spine.")
print("- If Occupation is absent, cross-sector occupation coverage cannot be derived from NME alone.")
print("- External occupation data must not be silently inferred or added during this NME-only audit.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R18 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R18 classification.")

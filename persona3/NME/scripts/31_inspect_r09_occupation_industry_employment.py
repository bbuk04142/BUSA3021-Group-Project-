from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03j_r09_occupation_industry_employment_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03j_r09_occupation_industry_employment_evidence.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


def is_occupation_field(column):
    """
    Detect genuine occupation-dimension candidates.

    Leadership-only roles such as CEO, Chair and Director are excluded.
    """
    c = normalise(column)

    direct_terms = [
        "occupation",
        "occupations",
        "anzsco",
        "occupation_code",
        "occupation_name",
        "job_title",
        "job_titles",
    ]

    return any(
        term in c
        for term in direct_terms
    )


def is_industry_field(column):
    c = normalise(column)

    return (
        c in {
            "industry",
            "sector",
            "industry_sector",
        }
        or c.endswith("_industry")
        or c.endswith("_sector")
    )


def is_employment_field(column):
    """
    Detect employment/headcount fields while excluding
    percentages and descriptive metadata.
    """
    c = normalise(column)

    include_terms = [
        "employment",
        "employees",
        "employee",
        "workforce",
    ]

    exclude_terms = [
        "change",
        "growth",
        "percent",
        "percentage",
        "pct",
        "share",
        "gender",
        "female",
        "male",
        "rank",
        "note",
        "source",
        "coverage",
        "type",
    ]

    return (
        any(term in c for term in include_terms)
        and not any(term in c for term in exclude_terms)
    )


# ---------------------------------------------------------------------
# Inspect all 22 structured NME CSV datasets
# ---------------------------------------------------------------------

audit_rows = []
evidence_rows = []

csv_files = sorted(DATA_DIR.rglob("*.csv"))

print("=" * 95)
print("R09 — OCCUPATION × INDUSTRY EMPLOYMENT INSPECTION")
print("=" * 95)

for path in csv_files:

    try:
        df = pd.read_csv(path)

    except Exception as exc:
        print(f"\nFAILED TO READ: {path}")
        print(f"ERROR: {exc}")
        continue

    occupation_fields = [
        col for col in df.columns
        if is_occupation_field(col)
    ]

    industry_fields = [
        col for col in df.columns
        if is_industry_field(col)
    ]

    employment_fields = [
        col for col in df.columns
        if is_employment_field(col)
    ]

    has_occupation = bool(occupation_fields)
    has_industry = bool(industry_fields)
    has_employment = bool(employment_fields)

    has_complete_combination = (
        has_occupation
        and has_industry
        and has_employment
    )

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),
        "Has_Occupation": has_occupation,
        "Occupation_Fields": " | ".join(occupation_fields),
        "Has_Industry": has_industry,
        "Industry_Fields": " | ".join(industry_fields),
        "Has_Employment": has_employment,
        "Employment_Fields": " | ".join(employment_fields),
        "Has_Occupation_Industry_Employment": has_complete_combination,
    })

    # Print any dataset containing at least one relevant component.
    if has_occupation or has_industry or has_employment:

        print("\n" + "-" * 95)
        print(f"FILE: {path.as_posix()}")

        print(
            "  OCCUPATION: "
            + (
                " | ".join(occupation_fields)
                if occupation_fields
                else "NONE"
            )
        )

        print(
            "  INDUSTRY: "
            + (
                " | ".join(industry_fields)
                if industry_fields
                else "NONE"
            )
        )

        print(
            "  EMPLOYMENT: "
            + (
                " | ".join(employment_fields)
                if employment_fields
                else "NONE"
            )
        )

        print(
            "  COMPLETE O×I×E COMBINATION: "
            + (
                "YES"
                if has_complete_combination
                else "NO"
            )
        )

        evidence_rows.append({
            "Dataset": path.name,
            "Relative_Path": path.relative_to(BASE).as_posix(),
            "Occupation_Fields": " | ".join(occupation_fields),
            "Industry_Fields": " | ".join(industry_fields),
            "Employment_Fields": " | ".join(employment_fields),
            "Has_Occupation": has_occupation,
            "Has_Industry": has_industry,
            "Has_Employment": has_employment,
            "Complete_Combination": has_complete_combination,
        })


# ---------------------------------------------------------------------
# Save evidence
# ---------------------------------------------------------------------

audit_df = pd.DataFrame(audit_rows)
evidence_df = pd.DataFrame(evidence_rows)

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
# Cross-dataset presence
# ---------------------------------------------------------------------

occupation_dataset_count = int(
    audit_df["Has_Occupation"].sum()
)

industry_dataset_count = int(
    audit_df["Has_Industry"].sum()
)

employment_dataset_count = int(
    audit_df["Has_Employment"].sum()
)

complete_dataset_count = int(
    audit_df[
        "Has_Occupation_Industry_Employment"
    ].sum()
)

industry_employment_count = int(
    (
        audit_df["Has_Industry"]
        & audit_df["Has_Employment"]
    ).sum()
)

occupation_industry_count = int(
    (
        audit_df["Has_Occupation"]
        & audit_df["Has_Industry"]
    ).sum()
)

occupation_employment_count = int(
    (
        audit_df["Has_Occupation"]
        & audit_df["Has_Employment"]
    ).sum()
)


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("\n" + "=" * 95)
print("R09 COMPONENT AVAILABILITY SUMMARY")
print("=" * 95)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Datasets with Occupation: "
    f"{occupation_dataset_count}"
)

print(
    f"Datasets with Industry: "
    f"{industry_dataset_count}"
)

print(
    f"Datasets with Employment: "
    f"{employment_dataset_count}"
)

print(
    f"Datasets with Industry + Employment: "
    f"{industry_employment_count}"
)

print(
    f"Datasets with Occupation + Industry: "
    f"{occupation_industry_count}"
)

print(
    f"Datasets with Occupation + Employment: "
    f"{occupation_employment_count}"
)

print(
    "Datasets with complete "
    "Occupation + Industry + Employment: "
    f"{complete_dataset_count}"
)


print("\n" + "=" * 95)
print("R09 REQUIRED GRANULARITY CHECK")
print("=" * 95)

print(
    "Occupation dimension exists anywhere: "
    + (
        "YES"
        if occupation_dataset_count > 0
        else "NO"
    )
)

print(
    "Industry employment exists without occupation: "
    + (
        "YES"
        if industry_employment_count > 0
        else "NO"
    )
)

print(
    "Occupation × Industry employment directly available: "
    + (
        "YES"
        if complete_dataset_count > 0
        else "NO"
    )
)


print("\n" + "=" * 95)
print("R09 INSPECTION COMPLETE")
print("=" * 95)

print()
print("Full dataset audit saved to:")
print(AUDIT_OUT)

print()
print("Relevant-component evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- Industry-level employment alone is not Occupation × Industry employment.")
print("- National employment alone is not occupation-level employment.")
print("- Leadership roles such as CEO, Chair and Director are not treated as the occupation dimension.")
print("- Occupation × Industry employment requires occupation, industry and employment to coexist at a compatible analytical grain.")
print("- Components found in separate datasets cannot be joined when the occupation key itself is absent.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R09 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R09 classification.")

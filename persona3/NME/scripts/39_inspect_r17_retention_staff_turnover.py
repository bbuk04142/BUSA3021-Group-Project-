from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03r_r17_retention_staff_turnover_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03r_r17_retention_staff_turnover_evidence.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


# Direct workforce retention / employee turnover measures.
DIRECT_RETENTION_TERMS = [
    "employee_retention",
    "staff_retention",
    "worker_retention",
    "workforce_retention",
    "retention_rate",
    "employee_retention_rate",
    "staff_retention_rate",
    "employee_turnover",
    "staff_turnover",
    "worker_turnover",
    "workforce_turnover",
    "employee_turnover_rate",
    "staff_turnover_rate",
    "attrition",
    "attrition_rate",
    "employee_attrition",
    "staff_attrition",
]

# Separation / resignation / exit measures may provide related evidence.
EXIT_RELATED_TERMS = [
    "resignation",
    "resignations",
    "employee_exit",
    "employee_exits",
    "staff_exit",
    "staff_exits",
    "worker_exit",
    "worker_exits",
    "separation_rate",
    "employee_separation",
    "staff_separation",
    "employee_departure",
    "staff_departure",
    "quit_rate",
    "quits",
]

# General workforce context is not retention.
WORKFORCE_CONTEXT_TERMS = [
    "employment",
    "employee",
    "employees",
    "workforce",
    "staff",
    "staffing",
]

# Financial turnover fields must be explicitly separated.
FINANCIAL_TURNOVER_TERMS = [
    "turnover_aud",
    "gross_turnover",
    "gross_turnover_aud",
    "combined_turnover",
    "combined_turnover_aud",
    "top100_turnover",
    "top100_turnover_aud",
    "turnover_change_pct",
    "turnover_change",
    "revenue",
    "gross_revenue",
]


def classify_field(column):
    c = normalise(column)

    # Workforce retention/turnover takes priority.
    if any(
        normalise(term) in c
        for term in DIRECT_RETENTION_TERMS
    ):
        return "Direct retention/staff-turnover candidate"

    # Related employee exit/separation measures.
    if any(
        normalise(term) in c
        for term in EXIT_RELATED_TERMS
    ):
        return "Employee-exit/separation-related candidate"

    # Explicitly exclude financial turnover/revenue.
    if any(
        normalise(term) in c
        for term in FINANCIAL_TURNOVER_TERMS
    ):
        return "Financial turnover/revenue - not staff turnover"

    # Catch remaining turnover fields conservatively.
    if "turnover" in c:
        return "Other turnover field - requires manual interpretation"

    # Workforce context does not establish retention.
    if any(
        normalise(term) in c
        for term in WORKFORCE_CONTEXT_TERMS
    ):
        return "Workforce context - not retention evidence"

    return None


def detect_dimensions(df):
    norms = {
        col: normalise(col)
        for col in df.columns
    }

    has_occupation = any(
        "occupation" in n or "anzsco" in n
        for n in norms.values()
    )

    has_industry = any(
        n in {
            "industry",
            "sector",
            "industry_sector",
        }
        or n.endswith("_industry")
        or n.endswith("_sector")
        for n in norms.values()
    )

    has_state = any(
        n in {
            "state",
            "state_territory",
            "state_or_territory",
        }
        for n in norms.values()
    )

    has_period = any(
        n in {
            "year",
            "period",
            "financial_year",
            "fy",
            "reporting_period",
        }
        or "period" in n
        for n in norms.values()
    )

    return (
        has_occupation,
        has_industry,
        has_state,
        has_period,
    )


# ---------------------------------------------------------------------
# Inspect all structured NME CSV datasets
# ---------------------------------------------------------------------

audit_rows = []
evidence_rows = []

csv_files = sorted(DATA_DIR.rglob("*.csv"))

print("=" * 105)
print("R17 — RETENTION / STAFF TURNOVER EVIDENCE INSPECTION")
print("=" * 105)

for path in csv_files:

    try:
        df = pd.read_csv(path)

    except Exception as exc:
        print(f"\nFAILED TO READ: {path}")
        print(f"ERROR: {exc}")
        continue

    (
        has_occupation,
        has_industry,
        has_state,
        has_period,
    ) = detect_dimensions(df)

    candidates = []

    for col in df.columns:

        classification = classify_field(col)

        if classification:
            candidates.append(
                (col, classification)
            )

    direct_fields = [
        col for col, cls in candidates
        if cls == "Direct retention/staff-turnover candidate"
    ]

    exit_fields = [
        col for col, cls in candidates
        if cls == "Employee-exit/separation-related candidate"
    ]

    financial_turnover_fields = [
        col for col, cls in candidates
        if cls == "Financial turnover/revenue - not staff turnover"
    ]

    other_turnover_fields = [
        col for col, cls in candidates
        if cls == "Other turnover field - requires manual interpretation"
    ]

    workforce_fields = [
        col for col, cls in candidates
        if cls == "Workforce context - not retention evidence"
    ]

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),

        "Direct_Retention_Field_Count": len(direct_fields),
        "Direct_Retention_Fields": " | ".join(direct_fields),

        "Employee_Exit_Field_Count": len(exit_fields),
        "Employee_Exit_Fields": " | ".join(exit_fields),

        "Financial_Turnover_Field_Count": len(financial_turnover_fields),
        "Financial_Turnover_Fields": " | ".join(financial_turnover_fields),

        "Other_Turnover_Field_Count": len(other_turnover_fields),
        "Other_Turnover_Fields": " | ".join(other_turnover_fields),

        "Workforce_Context_Field_Count": len(workforce_fields),
        "Workforce_Context_Fields": " | ".join(workforce_fields),

        "Has_Occupation": has_occupation,
        "Has_Industry": has_industry,
        "Has_State": has_state,
        "Has_Period": has_period,
    })

    if candidates:

        print("\n" + "-" * 105)
        print(f"FILE: {path.as_posix()}")

        for field, classification in candidates:

            values = (
                df[field]
                .dropna()
                .astype(str)
                .str.strip()
            )

            values = values[values != ""]
            unique_values = values.unique().tolist()

            print(f"\n  FIELD: {field}")
            print(f"  CLASSIFICATION: {classification}")
            print(f"  NON-NULL: {len(values)}")
            print(f"  DISTINCT: {len(unique_values)}")

            print(
                "  SAMPLE VALUES: "
                + (
                    " | ".join(unique_values[:15])
                    if unique_values
                    else "(none)"
                )
            )

            evidence_rows.append({
                "Dataset": path.name,
                "Relative_Path": path.relative_to(BASE).as_posix(),
                "Candidate_Field": field,
                "Candidate_Classification": classification,
                "Non_Null_Values": len(values),
                "Distinct_Values": len(unique_values),
                "Sample_Values": " | ".join(unique_values[:15]),
                "Has_Occupation": has_occupation,
                "Has_Industry": has_industry,
                "Has_State": has_state,
                "Has_Period": has_period,
            })


# ---------------------------------------------------------------------
# Save outputs
# ---------------------------------------------------------------------

audit_df = pd.DataFrame(audit_rows)

evidence_columns = [
    "Dataset",
    "Relative_Path",
    "Candidate_Field",
    "Candidate_Classification",
    "Non_Null_Values",
    "Distinct_Values",
    "Sample_Values",
    "Has_Occupation",
    "Has_Industry",
    "Has_State",
    "Has_Period",
]

evidence_df = pd.DataFrame(
    evidence_rows,
    columns=evidence_columns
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

direct_total = int(
    audit_df["Direct_Retention_Field_Count"].sum()
)

exit_total = int(
    audit_df["Employee_Exit_Field_Count"].sum()
)

financial_total = int(
    audit_df["Financial_Turnover_Field_Count"].sum()
)

other_turnover_total = int(
    audit_df["Other_Turnover_Field_Count"].sum()
)

workforce_total = int(
    audit_df["Workforce_Context_Field_Count"].sum()
)

datasets_with_direct = int(
    (
        audit_df["Direct_Retention_Field_Count"] > 0
    ).sum()
)

datasets_with_exit = int(
    (
        audit_df["Employee_Exit_Field_Count"] > 0
    ).sum()
)


# ---------------------------------------------------------------------
# Required-granularity checks
# ---------------------------------------------------------------------

if direct_total > 0:

    direct_evidence = evidence_df[
        evidence_df["Candidate_Classification"]
        == "Direct retention/staff-turnover candidate"
    ]

    occupation_direct = bool(
        direct_evidence["Has_Occupation"].any()
    )

    industry_direct = bool(
        direct_evidence["Has_Industry"].any()
    )

    state_direct = bool(
        direct_evidence["Has_State"].any()
    )

    occupation_industry_direct = bool(
        (
            direct_evidence["Has_Occupation"]
            & direct_evidence["Has_Industry"]
        ).any()
    )

    occupation_state_direct = bool(
        (
            direct_evidence["Has_Occupation"]
            & direct_evidence["Has_State"]
        ).any()
    )

else:

    occupation_direct = False
    industry_direct = False
    state_direct = False
    occupation_industry_direct = False
    occupation_state_direct = False


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("\n" + "=" * 105)
print("R17 RETENTION / STAFF TURNOVER SEARCH SUMMARY")
print("=" * 105)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Direct retention/staff-turnover candidate fields: "
    f"{direct_total}"
)

print(
    f"Datasets with direct retention/staff-turnover fields: "
    f"{datasets_with_direct}"
)

print(
    f"Employee exit/separation-related candidate fields: "
    f"{exit_total}"
)

print(
    f"Datasets with employee exit/separation fields: "
    f"{datasets_with_exit}"
)

print(
    f"Financial turnover/revenue fields explicitly excluded: "
    f"{financial_total}"
)

print(
    f"Other turnover fields requiring manual interpretation: "
    f"{other_turnover_total}"
)

print(
    f"Workforce-context fields excluded as direct evidence: "
    f"{workforce_total}"
)


print("\n" + "=" * 105)
print("R17 REQUIRED-GRANULARITY CHECK")
print("=" * 105)

print(
    "Direct retention/staff turnover available: "
    + ("YES" if direct_total > 0 else "NO")
)

print(
    "Occupation-level retention/staff turnover available: "
    + ("YES" if occupation_direct else "NO")
)

print(
    "Industry-level retention/staff turnover available: "
    + ("YES" if industry_direct else "NO")
)

print(
    "State-level retention/staff turnover available: "
    + ("YES" if state_direct else "NO")
)

print(
    "Occupation × Industry retention available: "
    + (
        "YES"
        if occupation_industry_direct
        else "NO"
    )
)

print(
    "Occupation × State retention available: "
    + (
        "YES"
        if occupation_state_direct
        else "NO"
    )
)


print("\n" + "=" * 105)
print("R17 INSPECTION COMPLETE")
print("=" * 105)

print()
print("Full search audit saved to:")
print(AUDIT_OUT)

print()
print("Candidate evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- Financial turnover means organisational revenue/activity and is not employee turnover.")
print("- Staff turnover refers to employees leaving or being replaced.")
print("- Employment growth or decline does not directly measure retention.")
print("- Employee exits, separations or resignations may provide related retention evidence but require interpretation.")
print("- Retention should ideally be measured through retention rate, employee turnover, attrition, exits or similar workforce measures.")
print("- Occupation, Industry and State granularity are assessed separately.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R17 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R17 classification.")

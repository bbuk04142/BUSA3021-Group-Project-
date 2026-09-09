from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03p_r15_training_qualification_gap_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03p_r15_training_qualification_gap_evidence.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


# Direct evidence of a training, qualification or skills gap.
DIRECT_GAP_TERMS = [
    "training_gap",
    "training_shortfall",
    "training_deficit",
    "qualification_gap",
    "qualification_shortfall",
    "qualification_deficit",
    "skills_gap",
    "skill_gap",
    "skills_mismatch",
    "skill_mismatch",
    "qualification_mismatch",
    "training_need",
    "training_needs",
    "qualification_need",
    "qualification_needs",
]

# Training / qualification information that could be relevant,
# but does not automatically demonstrate a gap.
TRAINING_QUALIFICATION_TERMS = [
    "training",
    "qualification",
    "qualifications",
    "credential",
    "credentials",
    "certification",
    "certificate",
    "apprenticeship",
    "apprentice",
    "traineeship",
    "trainee",
    "vocational",
    "education",
]

# Skills-related information that may require manual review.
SKILLS_RELATED_TERMS = [
    "skill",
    "skills",
    "competency",
    "competencies",
    "capability",
    "capabilities",
]

# General workforce context is not a training/qualification gap.
WORKFORCE_CONTEXT_TERMS = [
    "employment",
    "employee",
    "employees",
    "workforce",
    "staff",
    "staffing",
]


def classify_field(column):
    c = normalise(column)

    if any(
        normalise(term) in c
        for term in DIRECT_GAP_TERMS
    ):
        return "Direct training/qualification-gap candidate"

    if any(
        normalise(term) in c
        for term in TRAINING_QUALIFICATION_TERMS
    ):
        return "Training/qualification-related candidate"

    if any(
        normalise(term) in c
        for term in SKILLS_RELATED_TERMS
    ):
        return "Skills-related candidate"

    if any(
        normalise(term) in c
        for term in WORKFORCE_CONTEXT_TERMS
    ):
        return "Workforce context - not training/qualification gap"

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
print("R15 — TRAINING / QUALIFICATION GAP EVIDENCE INSPECTION")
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
        if cls == "Direct training/qualification-gap candidate"
    ]

    training_fields = [
        col for col, cls in candidates
        if cls == "Training/qualification-related candidate"
    ]

    skills_fields = [
        col for col, cls in candidates
        if cls == "Skills-related candidate"
    ]

    workforce_fields = [
        col for col, cls in candidates
        if cls == "Workforce context - not training/qualification gap"
    ]

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),

        "Direct_Gap_Field_Count": len(direct_fields),
        "Direct_Gap_Fields": " | ".join(direct_fields),

        "Training_Qualification_Field_Count": len(training_fields),
        "Training_Qualification_Fields": " | ".join(training_fields),

        "Skills_Field_Count": len(skills_fields),
        "Skills_Fields": " | ".join(skills_fields),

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
# Save audit outputs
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
    audit_df["Direct_Gap_Field_Count"].sum()
)

training_total = int(
    audit_df["Training_Qualification_Field_Count"].sum()
)

skills_total = int(
    audit_df["Skills_Field_Count"].sum()
)

workforce_total = int(
    audit_df["Workforce_Context_Field_Count"].sum()
)

datasets_with_direct = int(
    (
        audit_df["Direct_Gap_Field_Count"] > 0
    ).sum()
)

datasets_with_training = int(
    (
        audit_df["Training_Qualification_Field_Count"] > 0
    ).sum()
)

datasets_with_skills = int(
    (
        audit_df["Skills_Field_Count"] > 0
    ).sum()
)


# ---------------------------------------------------------------------
# Required-granularity checks
# ---------------------------------------------------------------------

if direct_total > 0:

    direct_evidence = evidence_df[
        evidence_df["Candidate_Classification"]
        == "Direct training/qualification-gap candidate"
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
print("R15 TRAINING / QUALIFICATION GAP SEARCH SUMMARY")
print("=" * 105)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Direct training/qualification-gap candidate fields: "
    f"{direct_total}"
)

print(
    f"Datasets with direct gap fields: "
    f"{datasets_with_direct}"
)

print(
    f"Training/qualification-related candidate fields: "
    f"{training_total}"
)

print(
    f"Datasets with training/qualification-related fields: "
    f"{datasets_with_training}"
)

print(
    f"Skills-related candidate fields: "
    f"{skills_total}"
)

print(
    f"Datasets with skills-related fields: "
    f"{datasets_with_skills}"
)

print(
    f"Workforce-context fields excluded as direct gap evidence: "
    f"{workforce_total}"
)


print("\n" + "=" * 105)
print("R15 REQUIRED-GRANULARITY CHECK")
print("=" * 105)

print(
    "Direct training/qualification gap available: "
    + ("YES" if direct_total > 0 else "NO")
)

print(
    "Occupation-level training/qualification gap available: "
    + ("YES" if occupation_direct else "NO")
)

print(
    "Industry-level training/qualification gap available: "
    + ("YES" if industry_direct else "NO")
)

print(
    "State-level training/qualification gap available: "
    + ("YES" if state_direct else "NO")
)

print(
    "Occupation × Industry gap available: "
    + (
        "YES"
        if occupation_industry_direct
        else "NO"
    )
)

print(
    "Occupation × State gap available: "
    + (
        "YES"
        if occupation_state_direct
        else "NO"
    )
)


print("\n" + "=" * 105)
print("R15 INSPECTION COMPLETE")
print("=" * 105)

print()
print("Full search audit saved to:")
print(AUDIT_OUT)

print()
print("Candidate evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- Training or education information alone does not automatically demonstrate a training gap.")
print("- A qualification field alone does not automatically demonstrate a qualification shortage or mismatch.")
print("- An industry labelled Education/Child Care is an industry classification, not evidence of a workforce training gap.")
print("- Employment size or employment change is not a training/qualification gap.")
print("- Skills information must indicate an actual gap, mismatch, shortage or unmet need to directly satisfy R15.")
print("- Occupation, Industry and State granularity are assessed separately.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R15 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R15 classification.")

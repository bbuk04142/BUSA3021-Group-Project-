from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03q_r16_suitability_gap_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03q_r16_suitability_gap_evidence.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


# Direct evidence of a suitability gap or mismatch.
DIRECT_SUITABILITY_GAP_TERMS = [
    "suitability_gap",
    "candidate_suitability_gap",
    "applicant_suitability_gap",
    "suitable_candidate_gap",
    "suitable_applicant_gap",
    "candidate_mismatch",
    "applicant_mismatch",
    "worker_mismatch",
    "job_match_gap",
    "job_mismatch",
    "suitability_shortage",
    "suitable_candidate_shortage",
    "suitable_applicant_shortage",
]

# Suitability-related information that may be relevant but does not
# automatically establish a gap.
SUITABILITY_RELATED_TERMS = [
    "suitability",
    "suitable_candidate",
    "suitable_candidates",
    "suitable_applicant",
    "suitable_applicants",
    "candidate_quality",
    "applicant_quality",
    "candidate_fit",
    "applicant_fit",
    "job_fit",
    "worker_fit",
]

# Match/mismatch concepts require manual inspection.
MATCH_RELATED_TERMS = [
    "skills_match",
    "skill_match",
    "skills_mismatch",
    "skill_mismatch",
    "qualification_match",
    "qualification_mismatch",
    "experience_match",
    "experience_mismatch",
]

# Recruitment information can be related but is not automatically
# evidence of suitability.
RECRUITMENT_CONTEXT_TERMS = [
    "recruitment",
    "recruiting",
    "hiring",
    "vacancy",
    "vacancies",
    "applicant",
    "applicants",
    "candidate",
    "candidates",
]

# General workforce information does not establish suitability.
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
        for term in DIRECT_SUITABILITY_GAP_TERMS
    ):
        return "Direct suitability-gap candidate"

    if any(
        normalise(term) in c
        for term in SUITABILITY_RELATED_TERMS
    ):
        return "Suitability-related candidate"

    if any(
        normalise(term) in c
        for term in MATCH_RELATED_TERMS
    ):
        return "Match/mismatch-related candidate"

    if any(
        normalise(term) in c
        for term in RECRUITMENT_CONTEXT_TERMS
    ):
        return "Recruitment context - not automatically suitability gap"

    if any(
        normalise(term) in c
        for term in WORKFORCE_CONTEXT_TERMS
    ):
        return "Workforce context - not suitability gap"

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
print("R16 — SUITABILITY GAP EVIDENCE INSPECTION")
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
        if cls == "Direct suitability-gap candidate"
    ]

    suitability_fields = [
        col for col, cls in candidates
        if cls == "Suitability-related candidate"
    ]

    match_fields = [
        col for col, cls in candidates
        if cls == "Match/mismatch-related candidate"
    ]

    recruitment_fields = [
        col for col, cls in candidates
        if cls == "Recruitment context - not automatically suitability gap"
    ]

    workforce_fields = [
        col for col, cls in candidates
        if cls == "Workforce context - not suitability gap"
    ]

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),

        "Direct_Suitability_Gap_Field_Count": len(direct_fields),
        "Direct_Suitability_Gap_Fields": " | ".join(direct_fields),

        "Suitability_Field_Count": len(suitability_fields),
        "Suitability_Fields": " | ".join(suitability_fields),

        "Match_Mismatch_Field_Count": len(match_fields),
        "Match_Mismatch_Fields": " | ".join(match_fields),

        "Recruitment_Context_Field_Count": len(recruitment_fields),
        "Recruitment_Context_Fields": " | ".join(recruitment_fields),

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
# Summary statistics
# ---------------------------------------------------------------------

direct_total = int(
    audit_df[
        "Direct_Suitability_Gap_Field_Count"
    ].sum()
)

suitability_total = int(
    audit_df["Suitability_Field_Count"].sum()
)

match_total = int(
    audit_df["Match_Mismatch_Field_Count"].sum()
)

recruitment_total = int(
    audit_df["Recruitment_Context_Field_Count"].sum()
)

workforce_total = int(
    audit_df["Workforce_Context_Field_Count"].sum()
)

datasets_with_direct = int(
    (
        audit_df[
            "Direct_Suitability_Gap_Field_Count"
        ] > 0
    ).sum()
)


# ---------------------------------------------------------------------
# Required-granularity checks
# ---------------------------------------------------------------------

if direct_total > 0:

    direct_evidence = evidence_df[
        evidence_df["Candidate_Classification"]
        == "Direct suitability-gap candidate"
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
print("R16 SUITABILITY GAP SEARCH SUMMARY")
print("=" * 105)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Direct suitability-gap candidate fields: "
    f"{direct_total}"
)

print(
    f"Datasets with direct suitability-gap fields: "
    f"{datasets_with_direct}"
)

print(
    f"Suitability-related candidate fields: "
    f"{suitability_total}"
)

print(
    f"Match/mismatch-related candidate fields: "
    f"{match_total}"
)

print(
    f"Recruitment-context fields: "
    f"{recruitment_total}"
)

print(
    f"Workforce-context fields excluded as direct evidence: "
    f"{workforce_total}"
)


print("\n" + "=" * 105)
print("R16 REQUIRED-GRANULARITY CHECK")
print("=" * 105)

print(
    "Direct suitability gap available: "
    + ("YES" if direct_total > 0 else "NO")
)

print(
    "Occupation-level suitability gap available: "
    + ("YES" if occupation_direct else "NO")
)

print(
    "Industry-level suitability gap available: "
    + ("YES" if industry_direct else "NO")
)

print(
    "State-level suitability gap available: "
    + ("YES" if state_direct else "NO")
)

print(
    "Occupation × Industry suitability gap available: "
    + (
        "YES"
        if occupation_industry_direct
        else "NO"
    )
)

print(
    "Occupation × State suitability gap available: "
    + (
        "YES"
        if occupation_state_direct
        else "NO"
    )
)


print("\n" + "=" * 105)
print("R16 INSPECTION COMPLETE")
print("=" * 105)

print()
print("Full search audit saved to:")
print(AUDIT_OUT)

print()
print("Candidate evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- Employment size or employment growth is not worker/candidate suitability.")
print("- Recruitment difficulty is related but is not automatically a suitability gap.")
print("- Applicant or candidate counts alone do not prove that applicants are unsuitable.")
print("- Skills or qualification information must indicate a match, mismatch or suitability problem to satisfy R16.")
print("- General organisational rankings are not workforce suitability measures.")
print("- Occupation, Industry and State granularity are assessed separately.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R16 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R16 classification.")

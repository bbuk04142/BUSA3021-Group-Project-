from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03o_r14_recruitment_difficulty_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03o_r14_recruitment_difficulty_evidence.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


# Strong evidence that directly represents recruitment difficulty.
DIRECT_RECRUITMENT_DIFFICULTY_TERMS = [
    "recruitment_difficulty",
    "recruiting_difficulty",
    "hiring_difficulty",
    "difficulty_recruiting",
    "difficulty_hiring",
    "recruitment_challenge",
    "recruitment_challenges",
    "hiring_challenge",
    "hiring_challenges",
    "hard_to_fill",
    "hard_to_fill_vacancies",
    "hard_to_fill_positions",
    "unfilled_vacancies",
    "unfilled_positions",
    "recruitment_rate",
    "recruitment_difficulty_rate",
]

# Recruitment/vacancy fields that may be relevant but are not
# automatically a direct measure of recruitment difficulty.
RECRUITMENT_RELATED_TERMS = [
    "recruitment",
    "recruiting",
    "recruiter",
    "hiring",
    "hire",
    "vacancy",
    "vacancies",
    "vacant",
    "job_opening",
    "job_openings",
    "position_opening",
    "position_openings",
]

# Workforce fields that may provide context but do not establish
# recruitment difficulty.
WORKFORCE_CONTEXT_TERMS = [
    "employment",
    "employee",
    "employees",
    "workforce",
    "staff",
    "staffing",
]

# Generic challenges must not be interpreted as recruitment difficulty
# unless the source explicitly says they concern recruitment.
GENERIC_CHALLENGE_TERMS = [
    "challenge",
    "challenges",
    "problem",
    "problems",
    "issue",
    "issues",
    "difficulty",
]


def classify_field(column):
    c = normalise(column)

    # Direct recruitment-difficulty evidence takes priority.
    if any(
        normalise(term) in c
        for term in DIRECT_RECRUITMENT_DIFFICULTY_TERMS
    ):
        return "Direct recruitment-difficulty candidate"

    # Broader recruitment/vacancy evidence.
    if any(
        normalise(term) in c
        for term in RECRUITMENT_RELATED_TERMS
    ):
        return "Recruitment/vacancy-related candidate"

    # Employment/workforce context is not recruitment difficulty.
    if any(
        normalise(term) in c
        for term in WORKFORCE_CONTEXT_TERMS
    ):
        return "Workforce context - not recruitment difficulty"

    # Generic organisational/data issues are not enough.
    if any(
        normalise(term) in c
        for term in GENERIC_CHALLENGE_TERMS
    ):
        return "Generic challenge/difficulty - not recruitment evidence"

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

print("=" * 100)
print("R14 — RECRUITMENT DIFFICULTY EVIDENCE INSPECTION")
print("=" * 100)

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
        if cls == "Direct recruitment-difficulty candidate"
    ]

    recruitment_fields = [
        col for col, cls in candidates
        if cls == "Recruitment/vacancy-related candidate"
    ]

    workforce_fields = [
        col for col, cls in candidates
        if cls == "Workforce context - not recruitment difficulty"
    ]

    generic_fields = [
        col for col, cls in candidates
        if cls == "Generic challenge/difficulty - not recruitment evidence"
    ]

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),

        "Direct_Recruitment_Difficulty_Field_Count": len(direct_fields),
        "Direct_Recruitment_Difficulty_Fields": " | ".join(direct_fields),

        "Recruitment_Vacancy_Field_Count": len(recruitment_fields),
        "Recruitment_Vacancy_Fields": " | ".join(recruitment_fields),

        "Workforce_Context_Field_Count": len(workforce_fields),
        "Workforce_Context_Fields": " | ".join(workforce_fields),

        "Generic_Challenge_Field_Count": len(generic_fields),
        "Generic_Challenge_Fields": " | ".join(generic_fields),

        "Has_Occupation": has_occupation,
        "Has_Industry": has_industry,
        "Has_State": has_state,
        "Has_Period": has_period,
    })

    if candidates:

        print("\n" + "-" * 100)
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
                    " | ".join(unique_values[:10])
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
                "Sample_Values": " | ".join(unique_values[:10]),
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
        "Direct_Recruitment_Difficulty_Field_Count"
    ].sum()
)

recruitment_total = int(
    audit_df[
        "Recruitment_Vacancy_Field_Count"
    ].sum()
)

workforce_total = int(
    audit_df[
        "Workforce_Context_Field_Count"
    ].sum()
)

generic_total = int(
    audit_df[
        "Generic_Challenge_Field_Count"
    ].sum()
)

datasets_with_direct = int(
    (
        audit_df[
            "Direct_Recruitment_Difficulty_Field_Count"
        ] > 0
    ).sum()
)

datasets_with_recruitment = int(
    (
        audit_df[
            "Recruitment_Vacancy_Field_Count"
        ] > 0
    ).sum()
)


# ---------------------------------------------------------------------
# Required-granularity checks
# ---------------------------------------------------------------------

if direct_total > 0:

    direct_evidence = evidence_df[
        evidence_df["Candidate_Classification"]
        == "Direct recruitment-difficulty candidate"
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

    occupation_state_direct = bool(
        (
            direct_evidence["Has_Occupation"]
            & direct_evidence["Has_State"]
        ).any()
    )

    occupation_industry_direct = bool(
        (
            direct_evidence["Has_Occupation"]
            & direct_evidence["Has_Industry"]
        ).any()
    )

else:

    occupation_direct = False
    industry_direct = False
    state_direct = False
    occupation_state_direct = False
    occupation_industry_direct = False


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("\n" + "=" * 100)
print("R14 RECRUITMENT DIFFICULTY SEARCH SUMMARY")
print("=" * 100)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Direct recruitment-difficulty candidate fields: "
    f"{direct_total}"
)

print(
    f"Datasets with direct recruitment-difficulty fields: "
    f"{datasets_with_direct}"
)

print(
    f"Recruitment/vacancy-related candidate fields: "
    f"{recruitment_total}"
)

print(
    f"Datasets with recruitment/vacancy-related fields: "
    f"{datasets_with_recruitment}"
)

print(
    f"Workforce-context fields excluded as direct evidence: "
    f"{workforce_total}"
)

print(
    f"Generic challenge/difficulty fields excluded: "
    f"{generic_total}"
)


print("\n" + "=" * 100)
print("R14 REQUIRED-GRANULARITY CHECK")
print("=" * 100)

print(
    "Direct recruitment difficulty available: "
    + ("YES" if direct_total > 0 else "NO")
)

print(
    "Occupation-level recruitment difficulty available: "
    + ("YES" if occupation_direct else "NO")
)

print(
    "Industry-level recruitment difficulty available: "
    + ("YES" if industry_direct else "NO")
)

print(
    "State-level recruitment difficulty available: "
    + ("YES" if state_direct else "NO")
)

print(
    "Occupation × State recruitment difficulty available: "
    + (
        "YES"
        if occupation_state_direct
        else "NO"
    )
)

print(
    "Occupation × Industry recruitment difficulty available: "
    + (
        "YES"
        if occupation_industry_direct
        else "NO"
    )
)


print("\n" + "=" * 100)
print("R14 INSPECTION COMPLETE")
print("=" * 100)

print()
print("Full search audit saved to:")
print(AUDIT_OUT)

print()
print("Candidate evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- Employment size or employment growth is not recruitment difficulty.")
print("- A vacancy count is recruitment-related but is not automatically a direct measure of recruitment difficulty.")
print("- A generic organisational challenge or data-quality issue is not recruitment difficulty.")
print("- Recruitment difficulty should be explicitly linked to hiring, recruiting, vacancies or hard-to-fill positions.")
print("- Occupation, Industry and State granularity are assessed separately.")
print("- Absence of an occupation key prevents occupation-level recruitment analysis.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R14 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R14 classification.")

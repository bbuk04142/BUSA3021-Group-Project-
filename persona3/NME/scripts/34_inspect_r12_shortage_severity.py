from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03m_r12_shortage_severity_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03m_r12_shortage_severity_evidence.csv"


# ---------------------------------------------------------------------
# Search definitions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


DIRECT_SEVERITY_TERMS = [
    "shortage_severity",
    "shortage_level",
    "shortage_intensity",
    "shortage_score",
    "shortage_index",
    "shortage_rank",
    "shortage_rating",
    "severity",
]

SHORTAGE_TERMS = [
    "shortage",
    "shortages",
    "skills_shortage",
    "skill_shortage",
    "labour_shortage",
    "labor_shortage",
    "workforce_shortage",
    "occupation_shortage",
]

PRESSURE_TERMS = [
    "workforce_pressure",
    "labour_pressure",
    "labor_pressure",
    "recruitment_difficulty",
    "hard_to_fill",
    "vacancy_rate",
    "vacancies",
    "recruitment",
]

GENERIC_RANKING_TERMS = [
    "rank",
    "ranking",
    "score",
    "rating",
    "index",
]


def classify_field(column):
    c = normalise(column)

    # Highest-priority direct severity candidates.
    if any(
        normalise(term) in c
        for term in DIRECT_SEVERITY_TERMS
    ):
        return "Direct shortage-severity candidate"

    # Shortage fields without explicit severity.
    if any(
        normalise(term) in c
        for term in SHORTAGE_TERMS
    ):
        return "Shortage-related field without explicit severity"

    # Other workforce pressure indicators.
    if any(
        normalise(term) in c
        for term in PRESSURE_TERMS
    ):
        return "Related workforce-pressure candidate"

    # Generic rankings must not automatically be interpreted as severity.
    if any(
        normalise(term) in c
        for term in GENERIC_RANKING_TERMS
    ):
        return "Generic rank/score/index - not shortage severity"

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
print("R12 — SHORTAGE SEVERITY EVIDENCE INSPECTION")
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
        if cls == "Direct shortage-severity candidate"
    ]

    shortage_fields = [
        col for col, cls in candidates
        if cls == "Shortage-related field without explicit severity"
    ]

    pressure_fields = [
        col for col, cls in candidates
        if cls == "Related workforce-pressure candidate"
    ]

    generic_ranking_fields = [
        col for col, cls in candidates
        if cls == "Generic rank/score/index - not shortage severity"
    ]

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),

        "Direct_Severity_Field_Count": len(direct_fields),
        "Direct_Severity_Fields": " | ".join(direct_fields),

        "Shortage_Field_Count": len(shortage_fields),
        "Shortage_Fields": " | ".join(shortage_fields),

        "Workforce_Pressure_Field_Count": len(pressure_fields),
        "Workforce_Pressure_Fields": " | ".join(pressure_fields),

        "Generic_Ranking_Field_Count": len(generic_ranking_fields),
        "Generic_Ranking_Fields": " | ".join(generic_ranking_fields),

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
    audit_df["Direct_Severity_Field_Count"].sum()
)

shortage_total = int(
    audit_df["Shortage_Field_Count"].sum()
)

pressure_total = int(
    audit_df["Workforce_Pressure_Field_Count"].sum()
)

generic_ranking_total = int(
    audit_df["Generic_Ranking_Field_Count"].sum()
)

datasets_with_direct = int(
    (
        audit_df["Direct_Severity_Field_Count"] > 0
    ).sum()
)


# ---------------------------------------------------------------------
# Required-granularity checks
# ---------------------------------------------------------------------

if direct_total > 0:

    direct_evidence = evidence_df[
        evidence_df["Candidate_Classification"]
        == "Direct shortage-severity candidate"
    ]

    occupation_severity = bool(
        direct_evidence["Has_Occupation"].any()
    )

    industry_severity = bool(
        direct_evidence["Has_Industry"].any()
    )

    state_severity = bool(
        direct_evidence["Has_State"].any()
    )

    occupation_state_severity = bool(
        (
            direct_evidence["Has_Occupation"]
            & direct_evidence["Has_State"]
        ).any()
    )

else:

    occupation_severity = False
    industry_severity = False
    state_severity = False
    occupation_state_severity = False


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("\n" + "=" * 100)
print("R12 SHORTAGE SEVERITY SEARCH SUMMARY")
print("=" * 100)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Direct shortage-severity candidate fields: "
    f"{direct_total}"
)

print(
    f"Datasets with direct shortage-severity fields: "
    f"{datasets_with_direct}"
)

print(
    f"Shortage-related fields without explicit severity: "
    f"{shortage_total}"
)

print(
    f"Related workforce-pressure fields: "
    f"{pressure_total}"
)

print(
    f"Generic rank/score/index fields excluded: "
    f"{generic_ranking_total}"
)


print("\n" + "=" * 100)
print("R12 REQUIRED-GRANULARITY CHECK")
print("=" * 100)

print(
    "Direct shortage severity available: "
    + ("YES" if direct_total > 0 else "NO")
)

print(
    "Occupation-level shortage severity available: "
    + ("YES" if occupation_severity else "NO")
)

print(
    "Industry-level shortage severity available: "
    + ("YES" if industry_severity else "NO")
)

print(
    "State-level shortage severity available: "
    + ("YES" if state_severity else "NO")
)

print(
    "Occupation × State shortage severity available: "
    + (
        "YES"
        if occupation_state_severity
        else "NO"
    )
)


print("\n" + "=" * 100)
print("R12 INSPECTION COMPLETE")
print("=" * 100)

print()
print("Full search audit saved to:")
print(AUDIT_OUT)

print()
print("Candidate evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- Shortage status and shortage severity are different requirements.")
print("- A simple shortage yes/no field would not automatically provide severity.")
print("- Generic financial or organisational rankings are not workforce-shortage severity.")
print("- Employment size is not shortage severity.")
print("- A workforce-pressure indicator must not be treated as severity unless its meaning supports that interpretation.")
print("- Occupation, Industry and State granularity are assessed separately.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R12 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R12 classification.")

from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03l_r11_shortage_status_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03l_r11_shortage_status_evidence.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


DIRECT_SHORTAGE_TERMS = [
    "shortage",
    "shortages",
    "shortage_status",
    "skills_shortage",
    "skill_shortage",
    "labour_shortage",
    "labor_shortage",
    "workforce_shortage",
    "occupation_shortage",
]

BROAD_PRESSURE_TERMS = [
    "recruitment",
    "recruiting",
    "vacancy",
    "vacancies",
    "hard_to_fill",
    "difficulty",
    "workforce_pressure",
    "labour_pressure",
    "labor_pressure",
    "staffing",
    "skills_gap",
    "skill_gap",
]

GENERIC_CHALLENGE_TERMS = [
    "challenge",
    "challenges",
    "problem",
    "problems",
    "issue",
    "issues",
    "response",
]


def classify_field(column):
    c = normalise(column)

    if any(
        normalise(term) in c
        for term in DIRECT_SHORTAGE_TERMS
    ):
        return "Direct shortage-status candidate"

    if any(
        normalise(term) in c
        for term in BROAD_PRESSURE_TERMS
    ):
        return "Related workforce-pressure candidate"

    if any(
        normalise(term) in c
        for term in GENERIC_CHALLENGE_TERMS
    ):
        return "Generic challenge/problem field - not shortage evidence"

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

print("=" * 95)
print("R11 — SHORTAGE STATUS EVIDENCE INSPECTION")
print("=" * 95)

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
        if cls == "Direct shortage-status candidate"
    ]

    related_fields = [
        col for col, cls in candidates
        if cls == "Related workforce-pressure candidate"
    ]

    generic_fields = [
        col for col, cls in candidates
        if cls == (
            "Generic challenge/problem field - "
            "not shortage evidence"
        )
    ]

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),
        "Direct_Shortage_Field_Count": len(direct_fields),
        "Direct_Shortage_Fields": " | ".join(direct_fields),
        "Related_Workforce_Pressure_Field_Count": len(related_fields),
        "Related_Workforce_Pressure_Fields": " | ".join(related_fields),
        "Generic_Challenge_Field_Count": len(generic_fields),
        "Generic_Challenge_Fields": " | ".join(generic_fields),
        "Has_Occupation": has_occupation,
        "Has_Industry": has_industry,
        "Has_State": has_state,
        "Has_Period": has_period,
    })

    if candidates:

        print("\n" + "-" * 95)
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
# Save evidence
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
    audit_df["Direct_Shortage_Field_Count"].sum()
)

related_total = int(
    audit_df[
        "Related_Workforce_Pressure_Field_Count"
    ].sum()
)

generic_total = int(
    audit_df["Generic_Challenge_Field_Count"].sum()
)

datasets_with_direct = int(
    (
        audit_df["Direct_Shortage_Field_Count"] > 0
    ).sum()
)

datasets_with_related = int(
    (
        audit_df[
            "Related_Workforce_Pressure_Field_Count"
        ] > 0
    ).sum()
)


print("\n" + "=" * 95)
print("R11 SHORTAGE STATUS SEARCH SUMMARY")
print("=" * 95)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Direct shortage-status candidate fields: "
    f"{direct_total}"
)

print(
    f"Datasets with direct shortage-status fields: "
    f"{datasets_with_direct}"
)

print(
    f"Related workforce-pressure candidate fields: "
    f"{related_total}"
)

print(
    f"Datasets with related workforce-pressure fields: "
    f"{datasets_with_related}"
)

print(
    f"Generic challenge/problem fields: "
    f"{generic_total}"
)


# ---------------------------------------------------------------------
# Required-granularity checks
# ---------------------------------------------------------------------

print("\n" + "=" * 95)
print("R11 REQUIRED-GRANULARITY CHECK")
print("=" * 95)

if direct_total == 0:

    print("Direct workforce shortage status available: NO")
    print("Occupation-level shortage status available: NO")
    print("Industry-level shortage status available: NO")
    print("State-level shortage status available: NO")
    print("Occupation × State shortage status available: NO")

else:

    direct_evidence = evidence_df[
        evidence_df["Candidate_Classification"]
        == "Direct shortage-status candidate"
    ]

    print("Direct workforce shortage status available: YES")

    print(
        "Occupation-level shortage status available: "
        + (
            "YES"
            if direct_evidence["Has_Occupation"].any()
            else "NO"
        )
    )

    print(
        "Industry-level shortage status available: "
        + (
            "YES"
            if direct_evidence["Has_Industry"].any()
            else "NO"
        )
    )

    print(
        "State-level shortage status available: "
        + (
            "YES"
            if direct_evidence["Has_State"].any()
            else "NO"
        )
    )

    print(
        "Occupation × State shortage status available: "
        + (
            "YES"
            if (
                direct_evidence["Has_Occupation"]
                & direct_evidence["Has_State"]
            ).any()
            else "NO"
        )
    )


print("\n" + "=" * 95)
print("R11 INSPECTION COMPLETE")
print("=" * 95)

print()
print("Full search audit saved to:")
print(AUDIT_OUT)

print()
print("Candidate evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- A generic organisational challenge is not automatically a workforce shortage.")
print("- Recruitment difficulty or vacancies are related indicators but are not automatically equivalent to shortage status.")
print("- Employment headcount is not shortage status.")
print("- Industry or State context alone does not provide shortage status.")
print("- Leadership-role data is not occupation-shortage data.")
print("- Shortage status should ideally identify whether an occupation/workforce segment is in shortage at a usable geographic or industry grain.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R11 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R11 classification.")

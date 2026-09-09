from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

EVIDENCE_OUT = OUT_DIR / "03i_r08_occupation_evidence.csv"
SEARCH_OUT = OUT_DIR / "03i_r08_occupation_search_audit.csv"


# ---------------------------------------------------------------------
# Search definitions
# ---------------------------------------------------------------------

DIRECT_OCCUPATION_TERMS = [
    "occupation",
    "occupations",
    "anzsco",
    "job_title",
    "job_titles",
    "occupation_code",
    "occupation_name",
]

BROADER_WORKFORCE_ROLE_TERMS = [
    "job",
    "jobs",
    "role",
    "roles",
    "profession",
    "professions",
    "worker",
    "workers",
]

LEADERSHIP_TERMS = [
    "ceo",
    "chair",
    "director",
    "leadership",
]


def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


def classify_column(column):
    c = normalise(column)

    # Direct occupation evidence
    for term in DIRECT_OCCUPATION_TERMS:
        t = normalise(term)

        if (
            c == t
            or c.startswith(t + "_")
            or c.endswith("_" + t)
            or ("occupation" in c)
            or ("anzsco" in c)
        ):
            return "Direct occupation candidate"

    # Leadership roles must not be treated as workforce occupation data
    for term in LEADERSHIP_TERMS:
        t = normalise(term)

        if t in c:
            return "Leadership role only - not general occupation data"

    # Broader candidate
    for term in BROADER_WORKFORCE_ROLE_TERMS:
        t = normalise(term)

        if (
            c == t
            or c.startswith(t + "_")
            or c.endswith("_" + t)
        ):
            return "Broader workforce-role candidate"

    return None


def detect_dimensions(df):
    norms = {
        col: normalise(col)
        for col in df.columns
    }

    has_state = any(
        n in {
            "state",
            "state_territory",
            "state_or_territory",
        }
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

    has_organisation = any(
        n in {
            "name",
            "organisation",
            "organization",
            "organisation_name",
            "organization_name",
            "cooperative",
            "cme",
        }
        or "organisation_name" in n
        or "organization_name" in n
        for n in norms.values()
    )

    return has_state, has_industry, has_organisation


# ---------------------------------------------------------------------
# Inspect every structured NME CSV
# ---------------------------------------------------------------------

search_rows = []
evidence_rows = []

csv_files = sorted(DATA_DIR.rglob("*.csv"))

print("=" * 90)
print("R08 — OCCUPATION EVIDENCE INSPECTION")
print("=" * 90)

for path in csv_files:

    try:
        df = pd.read_csv(path)
    except Exception as exc:
        print(f"\nFAILED TO READ: {path}")
        print(f"ERROR: {exc}")
        continue

    has_state, has_industry, has_organisation = detect_dimensions(df)

    candidate_columns = []

    for col in df.columns:
        classification = classify_column(col)

        if classification:
            candidate_columns.append(
                (col, classification)
            )

    direct_candidates = [
        x for x in candidate_columns
        if x[1] == "Direct occupation candidate"
    ]

    broader_candidates = [
        x for x in candidate_columns
        if x[1] == "Broader workforce-role candidate"
    ]

    leadership_candidates = [
        x for x in candidate_columns
        if x[1] == (
            "Leadership role only - "
            "not general occupation data"
        )
    ]

    search_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),
        "Direct_Occupation_Candidate_Count": len(direct_candidates),
        "Broader_Role_Candidate_Count": len(broader_candidates),
        "Leadership_Only_Candidate_Count": len(leadership_candidates),
        "Direct_Occupation_Columns": " | ".join(
            x[0] for x in direct_candidates
        ),
        "Broader_Role_Columns": " | ".join(
            x[0] for x in broader_candidates
        ),
        "Leadership_Only_Columns": " | ".join(
            x[0] for x in leadership_candidates
        ),
        "Has_State": has_state,
        "Has_Industry": has_industry,
        "Has_Organisation": has_organisation,
    })

    if candidate_columns:
        print("\n" + "-" * 90)
        print(f"FILE: {path.as_posix()}")

        for col, classification in candidate_columns:

            non_null = int(df[col].notna().sum())

            values = (
                df[col]
                .dropna()
                .astype(str)
                .str.strip()
            )

            values = values[values != ""]
            unique_values = values.unique().tolist()

            sample_values = unique_values[:10]

            print(f"\n  COLUMN: {col}")
            print(f"  CLASSIFICATION: {classification}")
            print(f"  NON-NULL: {non_null}")
            print(
                "  SAMPLE VALUES: "
                + (
                    " | ".join(sample_values)
                    if sample_values
                    else "(none)"
                )
            )

            evidence_rows.append({
                "Dataset": path.name,
                "Relative_Path": path.relative_to(BASE).as_posix(),
                "Candidate_Field": col,
                "Candidate_Classification": classification,
                "Non_Null_Values": non_null,
                "Distinct_Values": len(unique_values),
                "Sample_Values": " | ".join(sample_values),
                "Has_State": has_state,
                "Has_Industry": has_industry,
                "Has_Organisation": has_organisation,
            })


# ---------------------------------------------------------------------
# Save audit evidence
# ---------------------------------------------------------------------

search_df = pd.DataFrame(search_rows)
evidence_df = pd.DataFrame(evidence_rows)

search_df.to_csv(
    SEARCH_OUT,
    index=False,
    encoding="utf-8-sig",
)

evidence_df.to_csv(
    EVIDENCE_OUT,
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------------------
# Summaries
# ---------------------------------------------------------------------

direct_total = int(
    search_df["Direct_Occupation_Candidate_Count"].sum()
) if not search_df.empty else 0

broader_total = int(
    search_df["Broader_Role_Candidate_Count"].sum()
) if not search_df.empty else 0

leadership_total = int(
    search_df["Leadership_Only_Candidate_Count"].sum()
) if not search_df.empty else 0


print("\n" + "=" * 90)
print("R08 OCCUPATION SEARCH SUMMARY")
print("=" * 90)

print(f"Structured CSV datasets searched: {len(search_df)}")
print(
    f"Direct occupation candidate fields: "
    f"{direct_total}"
)
print(
    f"Broader workforce-role candidate fields: "
    f"{broader_total}"
)
print(
    f"Leadership-only candidate fields: "
    f"{leadership_total}"
)


print("\n" + "=" * 90)
print("R08 DIRECT OCCUPATION EVIDENCE")
print("=" * 90)

if direct_total == 0:
    print("NO DIRECT OCCUPATION FIELD FOUND")
else:
    direct_evidence = evidence_df[
        evidence_df["Candidate_Classification"]
        == "Direct occupation candidate"
    ]

    for _, row in direct_evidence.iterrows():
        print(
            f"{row['Dataset']} | "
            f"{row['Candidate_Field']} | "
            f"non-null={row['Non_Null_Values']} | "
            f"distinct={row['Distinct_Values']}"
        )


print("\n" + "=" * 90)
print("R08 REQUIRED-GRANULARITY CHECK")
print("=" * 90)

if direct_total == 0:
    print("Occupation dimension available: NO")
    print("Occupation × Industry available: NO")
    print("Occupation × State/Territory available: NO")
    print("ANZSCO occupation code available: NO")
else:
    direct_evidence = evidence_df[
        evidence_df["Candidate_Classification"]
        == "Direct occupation candidate"
    ]

    print("Occupation dimension available: YES")

    print(
        "Occupation × Industry available: "
        + (
            "YES"
            if direct_evidence["Has_Industry"].any()
            else "NO"
        )
    )

    print(
        "Occupation × State/Territory available: "
        + (
            "YES"
            if direct_evidence["Has_State"].any()
            else "NO"
        )
    )

    anzsco_found = any(
        "anzsco" in normalise(x)
        for x in direct_evidence["Candidate_Field"]
    )

    print(
        "ANZSCO occupation code available: "
        + ("YES" if anzsco_found else "NO")
    )


print("\n" + "=" * 90)
print("R08 INSPECTION COMPLETE")
print("=" * 90)

print()
print("Search audit saved to:")
print(SEARCH_OUT)

print()
print("Candidate evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- All structured NME CSV datasets were searched.")
print("- Leadership fields such as CEO, Chair and Director are not treated as general occupation data.")
print("- Employment headcount is not treated as occupation data.")
print("- Organisation industry labels are not treated as occupation data.")
print("- Absence of an occupation field means occupation-level workforce analysis cannot be produced directly from NME.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R08 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R08 classification.")

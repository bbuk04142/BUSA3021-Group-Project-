from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03n_r13_projected_workforce_demand_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03n_r13_projected_workforce_demand_evidence.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


# Strong evidence of future workforce projections.
DIRECT_PROJECTION_TERMS = [
    "projected_employment",
    "employment_projection",
    "employment_projections",
    "workforce_projection",
    "workforce_projections",
    "projected_workforce",
    "projected_demand",
    "workforce_demand",
    "future_demand",
    "future_employment",
    "employment_forecast",
    "employment_forecasts",
    "workforce_forecast",
    "workforce_forecasts",
    "demand_forecast",
    "forecast_employment",
    "forecast_workforce",
]

# Broader future-looking terms that need manual inspection.
FUTURE_OUTLOOK_TERMS = [
    "projection",
    "projected",
    "forecast",
    "forecasted",
    "outlook",
    "future",
    "expected_growth",
    "expected_demand",
    "anticipated_growth",
    "anticipated_demand",
]

# Historical employment/trend fields must not be mistaken for projections.
HISTORICAL_EMPLOYMENT_TERMS = [
    "employment",
    "employee",
    "employees",
    "workforce",
]

HISTORICAL_CHANGE_TERMS = [
    "change",
    "growth",
    "trend",
    "five_year",
    "historical",
]


def classify_field(column):
    c = normalise(column)

    # Direct future workforce-demand evidence.
    if any(
        normalise(term) in c
        for term in DIRECT_PROJECTION_TERMS
    ):
        return "Direct projected-workforce-demand candidate"

    # Broader future/projection field requiring inspection.
    if any(
        normalise(term) in c
        for term in FUTURE_OUTLOOK_TERMS
    ):
        return "Future/projection-related candidate"

    # Historical employment fields are useful context,
    # but they are not future projections.
    if any(
        term in c
        for term in HISTORICAL_EMPLOYMENT_TERMS
    ):
        return "Employment field - not automatically a projection"

    # Historical growth/change fields are also not projections.
    if any(
        term in c
        for term in HISTORICAL_CHANGE_TERMS
    ):
        return "Historical change/trend field - not future projection"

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
        or n == "year"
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
print("R13 — PROJECTED WORKFORCE DEMAND EVIDENCE INSPECTION")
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
        if cls == "Direct projected-workforce-demand candidate"
    ]

    future_fields = [
        col for col, cls in candidates
        if cls == "Future/projection-related candidate"
    ]

    employment_context_fields = [
        col for col, cls in candidates
        if cls == "Employment field - not automatically a projection"
    ]

    historical_fields = [
        col for col, cls in candidates
        if cls == "Historical change/trend field - not future projection"
    ]

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),

        "Direct_Projection_Field_Count": len(direct_fields),
        "Direct_Projection_Fields": " | ".join(direct_fields),

        "Future_Related_Field_Count": len(future_fields),
        "Future_Related_Fields": " | ".join(future_fields),

        "Employment_Context_Field_Count": len(employment_context_fields),
        "Employment_Context_Fields": " | ".join(employment_context_fields),

        "Historical_Trend_Field_Count": len(historical_fields),
        "Historical_Trend_Fields": " | ".join(historical_fields),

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
    audit_df["Direct_Projection_Field_Count"].sum()
)

future_total = int(
    audit_df["Future_Related_Field_Count"].sum()
)

employment_context_total = int(
    audit_df["Employment_Context_Field_Count"].sum()
)

historical_total = int(
    audit_df["Historical_Trend_Field_Count"].sum()
)

datasets_with_direct = int(
    (
        audit_df["Direct_Projection_Field_Count"] > 0
    ).sum()
)


# ---------------------------------------------------------------------
# Granularity checks
# ---------------------------------------------------------------------

if direct_total > 0:

    direct_evidence = evidence_df[
        evidence_df["Candidate_Classification"]
        == "Direct projected-workforce-demand candidate"
    ]

    occupation_projection = bool(
        direct_evidence["Has_Occupation"].any()
    )

    industry_projection = bool(
        direct_evidence["Has_Industry"].any()
    )

    state_projection = bool(
        direct_evidence["Has_State"].any()
    )

    occupation_state_projection = bool(
        (
            direct_evidence["Has_Occupation"]
            & direct_evidence["Has_State"]
        ).any()
    )

    occupation_industry_projection = bool(
        (
            direct_evidence["Has_Occupation"]
            & direct_evidence["Has_Industry"]
        ).any()
    )

else:

    occupation_projection = False
    industry_projection = False
    state_projection = False
    occupation_state_projection = False
    occupation_industry_projection = False


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("\n" + "=" * 100)
print("R13 PROJECTED WORKFORCE DEMAND SEARCH SUMMARY")
print("=" * 100)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Direct projected-workforce-demand candidate fields: "
    f"{direct_total}"
)

print(
    f"Datasets with direct projection fields: "
    f"{datasets_with_direct}"
)

print(
    f"Other future/projection-related fields: "
    f"{future_total}"
)

print(
    f"Employment context fields excluded as direct projections: "
    f"{employment_context_total}"
)

print(
    f"Historical change/trend fields excluded as future projections: "
    f"{historical_total}"
)


print("\n" + "=" * 100)
print("R13 REQUIRED-GRANULARITY CHECK")
print("=" * 100)

print(
    "Projected workforce demand directly available: "
    + ("YES" if direct_total > 0 else "NO")
)

print(
    "Occupation-level workforce projection available: "
    + ("YES" if occupation_projection else "NO")
)

print(
    "Industry-level workforce projection available: "
    + ("YES" if industry_projection else "NO")
)

print(
    "State-level workforce projection available: "
    + ("YES" if state_projection else "NO")
)

print(
    "Occupation × State workforce projection available: "
    + (
        "YES"
        if occupation_state_projection
        else "NO"
    )
)

print(
    "Occupation × Industry workforce projection available: "
    + (
        "YES"
        if occupation_industry_projection
        else "NO"
    )
)


print("\n" + "=" * 100)
print("R13 INSPECTION COMPLETE")
print("=" * 100)

print()
print("Full search audit saved to:")
print(AUDIT_OUT)

print()
print("Candidate evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- Historical employment observations are not future workforce projections.")
print("- A five-year historical employment series must not be extrapolated and labelled as source-provided projected demand.")
print("- General organisational growth is not automatically workforce-demand growth.")
print("- Employment headcount is current/historical workforce size, not projected demand.")
print("- Future workforce demand should be supported by an explicit projection, forecast or future-demand measure.")
print("- Occupation, Industry and State projection granularity are assessed separately.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R13 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R13 classification.")

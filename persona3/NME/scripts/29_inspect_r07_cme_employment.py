from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

EVIDENCE_OUT = OUT_DIR / "03h_r07_cme_employment_evidence.csv"
COVERAGE_OUT = OUT_DIR / "03h_r07_cme_employment_coverage.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(r"[^a-z0-9]+", "_", str(text).lower()).strip("_")


def is_employment_field(column):
    """
    Identify fields that directly represent employment/headcount measures.

    Excludes percentages, gender shares, changes, ranks, notes,
    source metadata and unrelated employee descriptors.
    """
    c = normalise(column)

    include_terms = [
        "employment",
        "employees",
        "employee",
        "workforce",
    ]

    if not any(term in c for term in include_terms):
        return False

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

    if any(term in c for term in exclude_terms):
        return False

    return True


def detect_dimension_columns(df):
    dims = []

    col_norm = {col: normalise(col) for col in df.columns}

    organisation_cols = [
        col for col, n in col_norm.items()
        if n in {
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
    ]

    state_cols = [
        col for col, n in col_norm.items()
        if n in {
            "state",
            "state_territory",
            "state_or_territory",
        }
    ]

    industry_cols = [
        col for col, n in col_norm.items()
        if n in {
            "industry",
            "sector",
            "industry_sector",
        }
        or n.endswith("_industry")
        or n.endswith("_sector")
    ]

    time_cols = [
        col for col, n in col_norm.items()
        if n in {
            "year",
            "period",
            "financial_year",
            "fy",
            "reporting_period",
        }
        or "period" in n
        or n == "year"
    ]

    if organisation_cols:
        dims.append("Organisation")
    if state_cols:
        dims.append("State")
    if industry_cols:
        dims.append("Industry")
    if time_cols:
        dims.append("Period")

    return (
        dims,
        organisation_cols,
        state_cols,
        industry_cols,
        time_cols,
    )


def classify_employment_measure(column):
    """
    Keep direct employment separate from broader employment-impact measures.
    """
    c = normalise(column)

    if "direct" in c:
        return "Direct employment"

    if "additional" in c and (
        "employment" in c
        or "employee" in c
        or "workforce" in c
    ):
        return "Additional supported employment"

    if "total" in c and (
        "employment" in c
        or "employee" in c
        or "workforce" in c
    ):
        return "Total employment / impact measure"

    if "top100" in c or "top_100" in c:
        return "Top 100 employment"

    return "Employment measure - inspect context"


def infer_scope(filename, column, df):
    """
    Conservative scope classification.
    """
    filename_n = normalise(filename)
    column_n = normalise(column)

    if "superannuation_top10" in filename_n:
        scope = "Superannuation Top 10"

    elif "top100" in filename_n or "top_100" in filename_n:
        scope = "Top 100"

    elif "top100" in column_n or "top_100" in column_n:
        scope = "Top 100"

    else:
        scope = "Not explicit from filename/field"

    coverage_cols = [
        c for c in df.columns
        if normalise(c) in {"coverage", "scope"}
    ]

    explicit_values = []

    for c in coverage_cols:
        vals = (
            df[c]
            .dropna()
            .astype(str)
            .str.strip()
        )

        vals = vals[vals != ""].unique().tolist()
        explicit_values.extend(vals)

    if explicit_values:
        scope += (
            "; explicit coverage: "
            + " | ".join(sorted(set(explicit_values)))
        )

    return scope


def numeric_summary(series):
    numeric = pd.to_numeric(series, errors="coerce")
    valid = numeric.dropna()

    if valid.empty:
        return {
            "Non_Null_Values": int(series.notna().sum()),
            "Numeric_Values": 0,
            "Min_Value": pd.NA,
            "Max_Value": pd.NA,
            "Sum_Value": pd.NA,
        }

    return {
        "Non_Null_Values": int(series.notna().sum()),
        "Numeric_Values": int(valid.shape[0]),
        "Min_Value": valid.min(),
        "Max_Value": valid.max(),
        "Sum_Value": valid.sum(),
    }


# ---------------------------------------------------------------------
# Inspect structured NME CSV files
# ---------------------------------------------------------------------

evidence_rows = []
coverage_rows = []

csv_files = sorted(DATA_DIR.rglob("*.csv"))

print("=" * 90)
print("R07 — CME EMPLOYMENT EVIDENCE INSPECTION")
print("=" * 90)

for path in csv_files:

    try:
        df = pd.read_csv(path)
    except Exception as exc:
        print(f"\nFAILED TO READ: {path}")
        print(f"ERROR: {exc}")
        continue

    employment_fields = [
        col for col in df.columns
        if is_employment_field(col)
    ]

    if not employment_fields:
        continue

    (
        dims,
        organisation_cols,
        state_cols,
        industry_cols,
        time_cols,
    ) = detect_dimension_columns(df)

    granularity = (
        " × ".join(dims)
        if dims
        else "National / dataset-level"
    )

    print("\n" + "-" * 90)
    print(f"FILE: {path.as_posix()}")
    print(f"DETECTED GRANULARITY: {granularity}")

    for field in employment_fields:

        summary = numeric_summary(df[field])
        measure_type = classify_employment_measure(field)
        scope = infer_scope(path.name, field, df)

        print(f"\n  FIELD: {field}")
        print(f"  MEASURE TYPE: {measure_type}")
        print(f"  SCOPE: {scope}")
        print(
            f"  NON-NULL VALUES: "
            f"{summary['Non_Null_Values']}"
        )
        print(
            f"  NUMERIC VALUES: "
            f"{summary['Numeric_Values']}"
        )

        if summary["Numeric_Values"] > 0:
            print(
                f"  MIN / MAX: "
                f"{summary['Min_Value']} / "
                f"{summary['Max_Value']}"
            )
            print(f"  SUM: {summary['Sum_Value']}")

        evidence_rows.append({
            "Dataset": path.name,
            "Relative_Path": path.relative_to(BASE).as_posix(),
            "Employment_Field": field,
            "Measure_Type": measure_type,
            "Granularity": granularity,
            "Scope": scope,
            "Rows": len(df),
            "Non_Null_Values": summary["Non_Null_Values"],
            "Numeric_Values": summary["Numeric_Values"],
            "Min_Value": summary["Min_Value"],
            "Max_Value": summary["Max_Value"],
            "Sum_Value": summary["Sum_Value"],
            "Has_Organisation": bool(organisation_cols),
            "Has_State": bool(state_cols),
            "Has_Industry": bool(industry_cols),
            "Has_Period": bool(time_cols),
        })

    # -----------------------------------------------------------------
    # State coverage
    # -----------------------------------------------------------------

    if state_cols:
        state_col = state_cols[0]

        states = (
            df[state_col]
            .dropna()
            .astype(str)
            .str.strip()
        )

        states = states[states != ""]
        unique_states = sorted(states.unique().tolist())

        coverage_rows.append({
            "Dataset": path.name,
            "Dimension": "State",
            "Dimension_Field": state_col,
            "Distinct_Values": len(unique_states),
            "Values": " | ".join(unique_states),
            "Granularity": granularity,
        })

    # -----------------------------------------------------------------
    # Industry coverage
    # -----------------------------------------------------------------

    if industry_cols:
        industry_col = industry_cols[0]

        industries = (
            df[industry_col]
            .dropna()
            .astype(str)
            .str.strip()
        )

        industries = industries[industries != ""]

        unique_industries = sorted(
            industries.unique().tolist()
        )

        coverage_rows.append({
            "Dataset": path.name,
            "Dimension": "Industry",
            "Dimension_Field": industry_col,
            "Distinct_Values": len(unique_industries),
            "Values": " | ".join(unique_industries),
            "Granularity": granularity,
        })


# ---------------------------------------------------------------------
# Save evidence
# ---------------------------------------------------------------------

evidence_df = pd.DataFrame(evidence_rows)
coverage_df = pd.DataFrame(coverage_rows)

evidence_df.to_csv(
    EVIDENCE_OUT,
    index=False,
    encoding="utf-8-sig",
)

coverage_df.to_csv(
    COVERAGE_OUT,
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------------------
# Explicit granularity checks
# ---------------------------------------------------------------------

has_national = False
has_state = False
has_industry = False
has_state_industry = False
has_organisation = False

if not evidence_df.empty:

    has_national = bool(
        (
            ~evidence_df["Has_State"]
            & ~evidence_df["Has_Industry"]
            & ~evidence_df["Has_Organisation"]
        ).any()
    )

    has_state = bool(
        evidence_df["Has_State"].any()
    )

    has_industry = bool(
        evidence_df["Has_Industry"].any()
    )

    has_state_industry = bool(
        (
            evidence_df["Has_State"]
            & evidence_df["Has_Industry"]
        ).any()
    )

    has_organisation = bool(
        evidence_df["Has_Organisation"].any()
    )


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("\n" + "=" * 90)
print("R07 CME EMPLOYMENT EVIDENCE SUMMARY")
print("=" * 90)

if evidence_df.empty:
    print("No direct employment fields found.")

else:
    for _, row in evidence_df.iterrows():
        print(
            f"{row['Dataset']} | "
            f"{row['Employment_Field']} | "
            f"{row['Measure_Type']} | "
            f"{row['Granularity']} | "
            f"{row['Scope']} | "
            f"non-null={row['Non_Null_Values']}"
        )


print("\n" + "=" * 90)
print("R07 DIMENSION COVERAGE SUMMARY")
print("=" * 90)

if coverage_df.empty:
    print(
        "No State or Industry coverage dimensions "
        "found in employment datasets."
    )

else:
    for _, row in coverage_df.iterrows():
        print(
            f"{row['Dataset']} | "
            f"{row['Dimension']} | "
            f"distinct={row['Distinct_Values']} | "
            f"{row['Values']}"
        )


print("\n" + "=" * 90)
print("R07 GRANULARITY PRESENCE CHECK")
print("=" * 90)

print(f"National / dataset-level employment: {'YES' if has_national else 'NO'}")
print(f"State-level employment: {'YES' if has_state else 'NO'}")
print(f"Industry-level employment: {'YES' if has_industry else 'NO'}")
print(
    "State × Industry employment in same dataset: "
    f"{'YES' if has_state_industry else 'NO'}"
)
print(
    f"Organisation-level employment: "
    f"{'YES' if has_organisation else 'NO'}"
)


print("\n" + "=" * 90)
print("R07 INSPECTION COMPLETE")
print("=" * 90)

print(
    "Datasets inspected with employment evidence: "
    f"{evidence_df['Dataset'].nunique() if not evidence_df.empty else 0}"
)

print(
    f"Direct employment-related fields found: "
    f"{len(evidence_df)}"
)

print()
print("Evidence saved to:")
print(EVIDENCE_OUT)

print()
print("Coverage evidence saved to:")
print(COVERAGE_OUT)

print()
print("IMPORTANT:")
print("- Direct employment must be distinguished from broader employment-impact measures.")
print("- National, State and Industry employment availability must be assessed separately.")
print("- State-level plus Industry-level data does NOT imply State × Industry employment.")
print("- Five-year sector employment may be affected by changing reporting participation.")
print("- Employment headcount does not provide occupation-level workforce structure.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R07 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R07 classification.")

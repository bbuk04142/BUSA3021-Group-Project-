from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

EVIDENCE_OUT = OUT_DIR / "03e_r04_turnover_revenue_evidence.csv"
COVERAGE_OUT = OUT_DIR / "03e_r04_turnover_revenue_coverage.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(r"[^a-z0-9]+", "_", str(text).lower()).strip("_")


def is_turnover_revenue_field(column):
    """
    Identify fields that directly represent turnover or revenue values.

    Excludes fields that only represent change/growth/rank unless the field
    itself is a turnover/revenue amount.
    """
    c = normalise(column)

    include_terms = [
        "turnover",
        "revenue",
    ]

    if not any(term in c for term in include_terms):
        return False

    exclude_terms = [
        "change",
        "growth",
        "rank",
        "note",
        "source",
        "coverage",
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
        if n in {"state", "state_territory", "state_or_territory"}
    ]

    industry_cols = [
        col for col, n in col_norm.items()
        if n in {"industry", "sector", "industry_sector"}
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
    ]

    if organisation_cols:
        dims.append("Organisation")
    if state_cols:
        dims.append("State")
    if industry_cols:
        dims.append("Industry")
    if time_cols:
        dims.append("Period")

    return dims, organisation_cols, state_cols, industry_cols, time_cols


def infer_scope(filename, column, df):
    """
    Conservative scope classification based only on explicit dataset/field
    naming and coverage columns.
    """
    text = normalise(filename + "_" + column)

    if "top100" in text or "top_100" in text:
        scope = "Top 100"
    elif "superannuation_top10" in text or "top10" in text or "top_10" in text:
        scope = "Superannuation Top 10"
    else:
        scope = "Not explicit from filename/field"

    coverage_cols = [
        c for c in df.columns
        if normalise(c) in {"coverage", "scope"}
    ]

    explicit_coverage = ""
    if coverage_cols:
        values = []
        for c in coverage_cols:
            vals = (
                df[c]
                .dropna()
                .astype(str)
                .str.strip()
                .replace("", pd.NA)
                .dropna()
                .unique()
                .tolist()
            )
            values.extend(vals)

        if values:
            explicit_coverage = " | ".join(sorted(set(values)))

    if explicit_coverage:
        scope = f"{scope}; explicit coverage: {explicit_coverage}"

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
# Inspect all structured NME CSV files
# ---------------------------------------------------------------------

evidence_rows = []
coverage_rows = []

csv_files = sorted(DATA_DIR.rglob("*.csv"))

print("=" * 90)
print("R04 — TURNOVER / REVENUE EVIDENCE INSPECTION")
print("=" * 90)

for path in csv_files:
    try:
        df = pd.read_csv(path)
    except Exception as exc:
        print(f"\nFAILED TO READ: {path}")
        print(f"ERROR: {exc}")
        continue

    turnover_fields = [
        col for col in df.columns
        if is_turnover_revenue_field(col)
    ]

    if not turnover_fields:
        continue

    (
        dims,
        organisation_cols,
        state_cols,
        industry_cols,
        time_cols,
    ) = detect_dimension_columns(df)

    granularity = " × ".join(dims) if dims else "Dataset-level / unclear"

    print("\n" + "-" * 90)
    print(f"FILE: {path.as_posix()}")
    print(f"DETECTED GRANULARITY: {granularity}")

    for field in turnover_fields:
        summary = numeric_summary(df[field])
        scope = infer_scope(path.name, field, df)

        print(f"\n  FIELD: {field}")
        print(f"  SCOPE: {scope}")
        print(f"  NON-NULL VALUES: {summary['Non_Null_Values']}")
        print(f"  NUMERIC VALUES: {summary['Numeric_Values']}")

        if summary["Numeric_Values"] > 0:
            print(f"  MIN / MAX: {summary['Min_Value']} / {summary['Max_Value']}")
            print(f"  SUM: {summary['Sum_Value']}")

        evidence_rows.append({
            "Dataset": path.name,
            "Relative_Path": path.relative_to(BASE).as_posix(),
            "Turnover_Revenue_Field": field,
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
    # Coverage evidence for State and Industry where present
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

    if industry_cols:
        industry_col = industry_cols[0]
        industries = (
            df[industry_col]
            .dropna()
            .astype(str)
            .str.strip()
        )
        industries = industries[industries != ""]
        unique_industries = sorted(industries.unique().tolist())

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

evidence_df.to_csv(EVIDENCE_OUT, index=False, encoding="utf-8-sig")
coverage_df.to_csv(COVERAGE_OUT, index=False, encoding="utf-8-sig")


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("\n" + "=" * 90)
print("R04 TURNOVER / REVENUE EVIDENCE SUMMARY")
print("=" * 90)

if evidence_df.empty:
    print("No direct turnover/revenue fields found.")
else:
    for _, row in evidence_df.iterrows():
        print(
            f"{row['Dataset']} | "
            f"{row['Turnover_Revenue_Field']} | "
            f"{row['Granularity']} | "
            f"{row['Scope']} | "
            f"non-null={row['Non_Null_Values']}"
        )

print("\n" + "=" * 90)
print("R04 DIMENSION COVERAGE SUMMARY")
print("=" * 90)

if coverage_df.empty:
    print("No State or Industry coverage dimensions found in turnover/revenue datasets.")
else:
    for _, row in coverage_df.iterrows():
        print(
            f"{row['Dataset']} | "
            f"{row['Dimension']} | "
            f"distinct={row['Distinct_Values']} | "
            f"{row['Values']}"
        )

print("\n" + "=" * 90)
print("R04 INSPECTION COMPLETE")
print("=" * 90)
print(f"Datasets inspected with turnover/revenue evidence: {evidence_df['Dataset'].nunique() if not evidence_df.empty else 0}")
print(f"Direct turnover/revenue fields found: {len(evidence_df)}")
print()
print("Evidence saved to:")
print(EVIDENCE_OUT)
print()
print("Coverage evidence saved to:")
print(COVERAGE_OUT)
print()
print("IMPORTANT:")
print("- Turnover/revenue measures from total CME, Top 100 and other scopes are kept conceptually separate.")
print("- State-level or Industry-level availability does not automatically imply full State × Industry coverage.")
print("- A State × Industry turnover table may represent Top 100 organisations only.")
print("- No final R04 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R04 classification.")

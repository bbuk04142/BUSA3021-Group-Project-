from pathlib import Path
import pandas as pd
import re

# ---------------------------------------------------------
# NME Persona 3 Feasibility Audit
# Step 3B-R03: Inspect CME Organisation Count evidence
#
# Requirement:
# R03 - CME Organisation Count
#
# Purpose:
# - Find all structured NME fields that directly represent
#   organisation counts
# - Separate direct count measures from organisation-level
#   row listings that could only produce derived counts
# - Inspect National / State / Industry granularity
#
# IMPORTANT:
# - Existing structured NME data is READ ONLY
# - No automatic feasibility judgement is made here
# ---------------------------------------------------------

DATA_DIR = Path("persona3/NME/data")
OUTPUT_DIR = Path("persona3/NME/feasibility")

DIRECT_EVIDENCE_FILE = (
    OUTPUT_DIR / "03d_r03_organisation_count_direct_evidence.csv"
)

DERIVED_EVIDENCE_FILE = (
    OUTPUT_DIR / "03d_r03_organisation_count_derived_evidence.csv"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

csv_files = sorted(DATA_DIR.rglob("*.csv"))

direct_rows = []
derived_rows = []

# ---------------------------------------------------------
# Helper functions
# ---------------------------------------------------------

def normalise(text):
    return re.sub(r"[^a-z0-9]+", "_", str(text).strip().lower()).strip("_")


def looks_like_direct_count(col_name):
    c = normalise(col_name)

    direct_patterns = [
        "count",
        "total_organisations",
        "total_organizations",
        "total_cme_count",
        "number_of_organisations",
        "number_of_organizations",
        "number_of_cmes",
        "organisation_count",
        "organization_count",
        "cme_count",
        "top100_count",
        "top_100_count",
    ]

    return any(pattern in c for pattern in direct_patterns)


def find_org_name_column(columns):
    candidates = []

    for col in columns:
        c = normalise(col)

        if c in {
            "name",
            "organisation",
            "organization",
            "organisation_name",
            "organization_name",
            "cooperative",
            "cme",
            "cme_name",
        }:
            candidates.append(col)

    return candidates[0] if candidates else None


print("=" * 90)
print("R03 — CME ORGANISATION COUNT EVIDENCE INSPECTION")
print("=" * 90)
print()

for file_path in csv_files:

    df = pd.read_csv(file_path)

    relative_path = file_path.as_posix()

    lower_map = {
        normalise(col): col
        for col in df.columns
    }

    state_col = next(
        (
            col for col in df.columns
            if normalise(col) in {
                "state",
                "state_territory",
            }
        ),
        None
    )

    industry_col = next(
        (
            col for col in df.columns
            if normalise(col) in {
                "industry",
                "sector",
            }
        ),
        None
    )

    org_name_col = find_org_name_column(df.columns)

    # -----------------------------------------------------
    # Direct count fields
    # -----------------------------------------------------

    direct_count_cols = [
        col for col in df.columns
        if looks_like_direct_count(col)
    ]

    if direct_count_cols:

        print("-" * 90)
        print(f"FILE: {relative_path}")
        print("DIRECT ORGANISATION COUNT FIELD(S):")

        for col in direct_count_cols:

            series = pd.to_numeric(
                df[col],
                errors="coerce"
            )

            non_null = series.dropna()

            if state_col and industry_col:
                granularity = "State × Industry"
            elif state_col:
                granularity = "State"
            elif industry_col:
                granularity = "Industry"
            else:
                granularity = "National / Other"

            direct_rows.append({
                "Requirement_ID": "R03",
                "Requirement": "CME Organisation Count",
                "Dataset_File": file_path.name,
                "Relative_Path": relative_path,
                "Count_Field": col,
                "Granularity": granularity,
                "Dataset_Rows": len(df),
                "Non_Null_Count_Values": int(non_null.shape[0]),
                "Min_Count": (
                    float(non_null.min())
                    if not non_null.empty
                    else None
                ),
                "Max_Count": (
                    float(non_null.max())
                    if not non_null.empty
                    else None
                ),
                "Sum_of_Count_Field": (
                    float(non_null.sum())
                    if not non_null.empty
                    else None
                ),
                "State_Field": state_col or "",
                "Industry_Field": industry_col or "",
            })

            print(f"  FIELD: {col}")
            print(f"  GRANULARITY: {granularity}")
            print(
                f"  NON-NULL COUNT VALUES: "
                f"{len(non_null)}"
            )

            if not non_null.empty:
                print(
                    f"  MIN / MAX: "
                    f"{non_null.min()} / {non_null.max()}"
                )
                print(
                    f"  SUM: {non_null.sum()}"
                )

            print()

    # -----------------------------------------------------
    # Organisation-level listings that can support
    # derived counts
    # -----------------------------------------------------

    if org_name_col:

        names = (
            df[org_name_col]
            .dropna()
            .astype(str)
            .str.strip()
        )

        if not names.empty:

            if state_col and industry_col:
                granularity = "Organisation × State × Industry"
            elif state_col:
                granularity = "Organisation × State"
            elif industry_col:
                granularity = "Organisation × Industry"
            else:
                granularity = "Organisation"

            derived_rows.append({
                "Requirement_ID": "R03",
                "Requirement": "CME Organisation Count",
                "Dataset_File": file_path.name,
                "Relative_Path": relative_path,
                "Organisation_Field": org_name_col,
                "Listing_Granularity": granularity,
                "Dataset_Rows": len(df),
                "Non_Null_Organisation_Rows": int(len(names)),
                "Unique_Organisation_Count": int(names.nunique()),
                "Has_State": "Yes" if state_col else "No",
                "Has_Industry": "Yes" if industry_col else "No",
            })


direct_df = pd.DataFrame(direct_rows)
derived_df = pd.DataFrame(derived_rows)

if direct_df.empty and derived_df.empty:
    raise ValueError(
        "No direct organisation count fields or organisation-level listings were found."
    )


direct_df.to_csv(
    DIRECT_EVIDENCE_FILE,
    index=False,
    encoding="utf-8-sig",
)

derived_df.to_csv(
    DERIVED_EVIDENCE_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------
# Summary
# ---------------------------------------------------------

print("=" * 90)
print("DIRECT ORGANISATION COUNT SUMMARY")
print("=" * 90)

if direct_df.empty:
    print("No direct organisation count fields found.")
else:
    for _, row in direct_df.iterrows():
        print(
            f"{row['Dataset_File']} | "
            f"{row['Count_Field']} | "
            f"{row['Granularity']} | "
            f"non-null={row['Non_Null_Count_Values']}"
        )

print()

print("=" * 90)
print("DERIVABLE ORGANISATION COUNT SUMMARY")
print("=" * 90)

if derived_df.empty:
    print("No organisation-level listings found.")
else:
    for _, row in derived_df.iterrows():
        print(
            f"{row['Dataset_File']} | "
            f"{row['Listing_Granularity']} | "
            f"unique organisations="
            f"{row['Unique_Organisation_Count']}"
        )

print()

print("=" * 90)
print("R03 INSPECTION COMPLETE")
print("=" * 90)

print(
    f"Datasets with direct organisation count fields: "
    f"{direct_df['Dataset_File'].nunique() if not direct_df.empty else 0}"
)

print(
    f"Direct organisation count fields found: "
    f"{len(direct_df)}"
)

print(
    f"Datasets with organisation-level listings: "
    f"{derived_df['Dataset_File'].nunique() if not derived_df.empty else 0}"
)

print()

print("Direct evidence saved to:")
print(DIRECT_EVIDENCE_FILE)

print()

print("Derived-count evidence saved to:")
print(DERIVED_EVIDENCE_FILE)

print()

print("IMPORTANT:")
print(
    "- Direct count measures are kept separate from counts "
    "that could only be derived from organisation listings."
)
print(
    "- A count field at State or Industry level does not "
    "automatically imply full National × State × Industry coverage."
)
print(
    "- Top 100 counts must not be confused with total CME counts."
)
print(
    "- No final R03 feasibility judgement has been assigned automatically."
)
print(
    "- Send this output back for manual review and R03 classification."
)

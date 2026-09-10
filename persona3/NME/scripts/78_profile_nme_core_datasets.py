from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 8C
# Detailed Schema Inspection of Core INCLUDE Datasets
#
# Purpose:
# Inspect the actual structure, data types, missingness and
# sample values of the seven core NME datasets selected in
# Step 8B.
#
# IMPORTANT:
# - No source data are modified
# - No joins are performed
# - No reshaping is performed
# - No Master CSV is created yet
# ============================================================

ROOT = Path("persona3/NME")

SELECTION_FILE = (
    ROOT
    / "curation"
    / "08b_nme_dataset_selection_register.csv"
)

OUTPUT_FILE = (
    ROOT
    / "curation"
    / "08c_nme_core_dataset_schema_profile.csv"
)

# ------------------------------------------------------------
# 1. Load Step 8B selection register
# ------------------------------------------------------------

if not SELECTION_FILE.exists():
    print(
        f"ERROR: Missing Step 8B selection register: "
        f"{SELECTION_FILE}"
    )
    sys.exit(1)

selection = pd.read_csv(
    SELECTION_FILE,
    keep_default_na=False
)

include_rows = selection[
    selection["Final_Curation_Decision"]
    == "INCLUDE"
].copy()

# ------------------------------------------------------------
# 2. Validation of expected core selection
# ------------------------------------------------------------

expected_datasets = {
    "nme_employment_2025.csv",
    "nme_industry_overview_2024_25.csv",
    "nme_industry_state_turnover_2024_25.csv",
    "nme_top100_industry_count_2024_25.csv",
    "nme_top100_industry_revenue_2024_25.csv",
    "nme_state_overview_2024_25.csv",
    "nme_state_top100_summary_2024_25.csv",
}

actual_datasets = set(
    include_rows["Dataset_File"]
)

include_count_pass = len(include_rows) == 7
include_identity_pass = actual_datasets == expected_datasets

# ------------------------------------------------------------
# 3. Inspect every column of every INCLUDE dataset
# ------------------------------------------------------------

profile_records = []
all_files_found = True
all_files_readable = True

for _, meta in include_rows.iterrows():

    dataset_file = meta["Dataset_File"]
    relative_path = Path(meta["Relative_Path"])
    file_path = ROOT / relative_path

    if not file_path.exists():
        all_files_found = False
        print(f"ERROR: Missing file: {file_path}")
        continue

    try:
        df = pd.read_csv(
            file_path,
            keep_default_na=False
        )

    except Exception as exc:
        all_files_readable = False
        print(
            f"ERROR reading {dataset_file}: {exc}"
        )
        continue

    # --------------------------------------------------------
    # Console dataset-level inspection
    # --------------------------------------------------------

    print()
    print("=" * 150)
    print(f"DATASET: {dataset_file}")
    print("=" * 150)

    print(f"Path:   {relative_path}")
    print(f"Rows:   {len(df)}")
    print(f"Cols:   {len(df.columns)}")
    print(f"Grain:  {meta['Analytical_Grain']}")
    print(f"Scope:  {meta['Dataset_Scope']}")
    print(
        f"Questions: "
        f"{meta['Relevant_Questions']}"
    )

    print()
    print("COLUMNS:")
    for col in df.columns:
        print(f"  - {col}")

    print()
    print("FIRST 5 ROWS:")
    print(
        df.head(5)
        .to_string(index=False)
    )

    # --------------------------------------------------------
    # Column-level profiling
    # --------------------------------------------------------

    for column in df.columns:

        series = df[column]

        # Treat empty strings as missing for profiling only.
        string_series = (
            series.astype(str)
            .str.strip()
        )

        empty_mask = (
            string_series.eq("")
            |
            string_series.str.lower().isin(
                ["nan", "none", "null"]
            )
        )

        populated = series[~empty_mask]

        populated_count = int(
            (~empty_mask).sum()
        )

        missing_count = int(
            empty_mask.sum()
        )

        unique_count = int(
            populated.astype(str)
            .nunique()
        )

        # Numeric convertibility test.
        numeric_candidate = pd.to_numeric(
            populated.astype(str)
            .str.replace(",", "", regex=False)
            .str.replace("$", "", regex=False),
            errors="coerce"
        )

        if len(populated) == 0:
            numeric_ratio = 0.0
        else:
            numeric_ratio = float(
                numeric_candidate.notna().mean()
            )

        if numeric_ratio >= 0.95:
            inferred_type = "NUMERIC"
        elif unique_count <= max(20, int(len(df) * 0.25)):
            inferred_type = "CATEGORICAL / DIMENSION"
        else:
            inferred_type = "TEXT / IDENTIFIER"

        # Sample unique values.
        sample_values = (
            populated.astype(str)
            .drop_duplicates()
            .head(8)
            .tolist()
        )

        profile_records.append({
            "Dataset_File":
                dataset_file,

            "Relative_Path":
                str(relative_path),

            "Analytical_Grain":
                meta["Analytical_Grain"],

            "Dataset_Scope":
                meta["Dataset_Scope"],

            "Relevant_Questions":
                meta["Relevant_Questions"],

            "Dataset_Rows":
                len(df),

            "Dataset_Columns":
                len(df.columns),

            "Column_Name":
                column,

            "Pandas_Dtype":
                str(series.dtype),

            "Inferred_Analytical_Type":
                inferred_type,

            "Populated_Count":
                populated_count,

            "Missing_Count":
                missing_count,

            "Missing_Percent":
                round(
                    (
                        missing_count
                        / len(df)
                        * 100
                    )
                    if len(df) > 0
                    else 0,
                    2
                ),

            "Unique_Count":
                unique_count,

            "Numeric_Convertibility_Percent":
                round(
                    numeric_ratio * 100,
                    2
                ),

            "Sample_Values":
                " | ".join(sample_values)
        })

# ------------------------------------------------------------
# 4. Create schema profile
# ------------------------------------------------------------

profile = pd.DataFrame(
    profile_records
)

# ------------------------------------------------------------
# 5. Validation
# ------------------------------------------------------------

profile_dataset_count_pass = (
    profile["Dataset_File"].nunique()
    == 7
    if len(profile) > 0
    else False
)

all_columns_profiled_pass = True

for _, meta in include_rows.iterrows():

    dataset_file = meta["Dataset_File"]
    relative_path = Path(meta["Relative_Path"])
    file_path = ROOT / relative_path

    if not file_path.exists():
        all_columns_profiled_pass = False
        continue

    try:
        df = pd.read_csv(
            file_path,
            keep_default_na=False
        )
    except Exception:
        all_columns_profiled_pass = False
        continue

    profiled_columns = set(
        profile.loc[
            profile["Dataset_File"]
            == dataset_file,
            "Column_Name"
        ]
    )

    if profiled_columns != set(df.columns):
        all_columns_profiled_pass = False

no_empty_column_names_pass = (
    profile["Column_Name"]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
    if len(profile) > 0
    else False
)

metadata_preserved_pass = (
    profile[
        [
            "Analytical_Grain",
            "Dataset_Scope",
            "Relevant_Questions"
        ]
    ]
    .astype(str)
    .apply(
        lambda col:
        col.str.strip().ne("").all()
    )
    .all()
    if len(profile) > 0
    else False
)

overall_pass = all([
    include_count_pass,
    include_identity_pass,
    all_files_found,
    all_files_readable,
    profile_dataset_count_pass,
    all_columns_profiled_pass,
    no_empty_column_names_pass,
    metadata_preserved_pass,
])

# ------------------------------------------------------------
# 6. Save schema profile
# ------------------------------------------------------------

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

profile.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ------------------------------------------------------------
# 7. Final console validation
# ------------------------------------------------------------

print()
print("=" * 150)
print("STEP 8C — VALIDATION")
print("=" * 150)

checks = [
    (
        "Exactly seven INCLUDE datasets selected",
        include_count_pass
    ),
    (
        "Expected seven core dataset identities preserved",
        include_identity_pass
    ),
    (
        "All seven source files found",
        all_files_found
    ),
    (
        "All seven source files readable",
        all_files_readable
    ),
    (
        "All seven datasets represented in schema profile",
        profile_dataset_count_pass
    ),
    (
        "Every source column profiled",
        all_columns_profiled_pass
    ),
    (
        "No empty column names",
        no_empty_column_names_pass
    ),
    (
        "Step 8B grain/scope/question metadata preserved",
        metadata_preserved_pass
    ),
]

for label, passed in checks:
    print(
        f"{label}: "
        f"{'PASS' if passed else 'FAIL'}"
    )

print()
print(
    f"Schema profile rows: "
    f"{len(profile)}"
)

print()
print(
    "STEP 8C VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Use the actual column/value profiles to decide "
    "which fields should enter the curated analytical layer "
    "and how they should map into the common Master schema."
)

if not overall_pass:
    sys.exit(1)


from pathlib import Path
import pandas as pd

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"
OUT_DIR.mkdir(parents=True, exist_ok=True)

OUT_FILE = OUT_DIR / "04a_nme_join_key_inventory.csv"

# Exact candidate join-key columns only.
# Measures such as Organisation_Count, Total_Organisations,
# Organisation_Change, Sector_Employment and State_Rank are not
# treated as State / Industry / Organisation keys.
EXACT_KEY_COLUMNS = {
    "State": {
        "State",
        "State_Name",
    },
    "Industry": {
        "Industry",
        "Sector",
    },
    "Organisation": {
        "Organisation",
        "Organization",
        "Organisation_Name",
        "Organization_Name",
    },
    "Period": {
        "Year",
        "Period",
        "Financial_Year",
        "Reporting_Year",
    },
    "Rank": {
        "Rank",
        "National_Rank",
        "State_Rank",
        "Industry_Rank",
    },
}

rows = []
csv_files = sorted(DATA_DIR.rglob("*.csv"))

for file_path in csv_files:
    df = pd.read_csv(file_path)

    relative_path = file_path.relative_to(BASE).as_posix()

    for column in df.columns:
        column_text = str(column).strip()

        matched_dimension = None

        for dimension, allowed_columns in EXACT_KEY_COLUMNS.items():
            if column_text in allowed_columns:
                matched_dimension = dimension
                break

        if matched_dimension is None:
            continue

        series = df[column]

        non_null = series.dropna()
        non_null_count = int(non_null.shape[0])
        unique_non_null = int(non_null.astype(str).nunique())

        duplicate_non_null_count = max(
            non_null_count - unique_non_null,
            0
        )

        uniqueness_ratio = (
            unique_non_null / non_null_count
            if non_null_count > 0
            else None
        )

        sample_values = (
            non_null.astype(str)
            .drop_duplicates()
            .head(10)
            .tolist()
        )

        rows.append({
            "Dataset": file_path.name,
            "Relative_Path": relative_path,
            "Rows": len(df),
            "Candidate_Dimension": matched_dimension,
            "Column": column_text,
            "Non_Null_Count": non_null_count,
            "Unique_Non_Null": unique_non_null,
            "Duplicate_Non_Null_Count": duplicate_non_null_count,
            "Uniqueness_Ratio": (
                round(uniqueness_ratio, 4)
                if uniqueness_ratio is not None
                else None
            ),
            "Sample_Values": " | ".join(sample_values),
        })

result = pd.DataFrame(rows)

required_columns = [
    "Dataset",
    "Relative_Path",
    "Rows",
    "Candidate_Dimension",
    "Column",
    "Non_Null_Count",
    "Unique_Non_Null",
    "Duplicate_Non_Null_Count",
    "Uniqueness_Ratio",
    "Sample_Values",
]

if result.empty:
    result = pd.DataFrame(columns=required_columns)
else:
    result = result.sort_values(
        by=["Candidate_Dimension", "Dataset", "Column"]
    ).reset_index(drop=True)

result.to_csv(
    OUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("=" * 110)
print("STEP 4A — NME JOIN KEY INVENTORY (EXACT KEY AUDIT)")
print("=" * 110)
print()

print(f"NME CSV datasets scanned: {len(csv_files)}")
print(f"Candidate join-key fields found: {len(result)}")
print()

if not result.empty:
    print("Candidate dimensions:")
    print(
        result["Candidate_Dimension"]
        .value_counts()
        .sort_index()
        .to_string()
    )

    print()
    print("-" * 110)
    print("DATASETS BY CANDIDATE DIMENSION")
    print("-" * 110)

    for dimension in sorted(
        result["Candidate_Dimension"].unique()
    ):
        subset = result[
            result["Candidate_Dimension"] == dimension
        ]

        print()
        print(f"[{dimension}]")

        for dataset in sorted(subset["Dataset"].unique()):
            dataset_rows = subset[
                subset["Dataset"] == dataset
            ]

            cols = (
                dataset_rows["Column"]
                .drop_duplicates()
                .tolist()
            )

            print(f"  {dataset}")
            print(f"    Columns: {', '.join(cols)}")

print()
print("-" * 110)
print("FALSE-POSITIVE EXCLUSION CHECK")
print("-" * 110)

excluded_columns = {
    "Sector_Employment",
    "Organisation_Change",
    "Total_Organisations",
    "Organisation_Count",
}

detected_columns = set(result["Column"].tolist())

false_positive_hits = sorted(
    excluded_columns.intersection(detected_columns)
)

false_positive_pass = len(false_positive_hits) == 0

print(
    "Known non-key measures excluded: "
    + ("PASS" if false_positive_pass else "FAIL")
)

if false_positive_hits:
    print(
        "Incorrectly detected columns: "
        + ", ".join(false_positive_hits)
    )

print()
print("-" * 110)
print("VALIDATION")
print("-" * 110)

dataset_count_pass = len(csv_files) == 22
output_exists_pass = OUT_FILE.exists()
schema_pass = set(required_columns).issubset(
    set(result.columns)
)

print(
    f"Expected 22 NME CSV datasets: "
    f"{'PASS' if dataset_count_pass else 'FAIL'} "
    f"({len(csv_files)}/22)"
)

print(
    "Output file created: "
    + ("PASS" if output_exists_pass else "FAIL")
)

print(
    "Output schema valid: "
    + ("PASS" if schema_pass else "FAIL")
)

print(
    "False-positive exclusion: "
    + ("PASS" if false_positive_pass else "FAIL")
)

overall_pass = (
    dataset_count_pass
    and output_exists_pass
    and schema_pass
    and false_positive_pass
)

print()
print(
    "STEP 4A VALIDATION: "
    + ("PASS" if overall_pass else "FAIL")
)

print()
print(f"Output: {OUT_FILE.as_posix()}")
print()
print("No source datasets were modified.")
print("Nothing has been staged, committed or pushed.")
print("=" * 110)

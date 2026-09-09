from pathlib import Path
import pandas as pd

# ---------------------------------------------------------
# NME Persona 3 Feasibility Audit
# Step 3A: Inspect detailed structure of all NME CSV datasets
#
# Purpose:
# - Read all structured NME CSV files
# - Inspect actual columns, data types, nulls and sample values
# - Produce a detailed schema inspection file
#
# IMPORTANT:
# - Existing NME data files are READ ONLY
# - No feasibility judgement is made in this step
# ---------------------------------------------------------

DATA_DIR = Path("persona3/NME/data")
OUTPUT_DIR = Path("persona3/NME/feasibility")
OUTPUT_FILE = OUTPUT_DIR / "03a_nme_detailed_schema_inspection.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

csv_files = sorted(DATA_DIR.rglob("*.csv"))

if not csv_files:
    raise FileNotFoundError(
        f"No CSV files found under {DATA_DIR}"
    )

inspection_rows = []

print("=" * 90)
print("NME DETAILED SCHEMA INSPECTION — STEP 3A")
print("=" * 90)
print(f"CSV files found: {len(csv_files)}")
print()

for file_path in csv_files:
    df = pd.read_csv(file_path)

    relative_path = file_path.as_posix()
    data_area = file_path.relative_to(DATA_DIR).parts[0]

    print("-" * 90)
    print(f"FILE: {relative_path}")
    print(f"ROWS: {len(df)}")
    print(f"COLUMNS: {len(df.columns)}")
    print()

    for column in df.columns:
        series = df[column]

        non_null = int(series.notna().sum())
        null_count = int(series.isna().sum())
        unique_count = int(series.nunique(dropna=True))

        sample_values = (
            series.dropna()
            .astype(str)
            .drop_duplicates()
            .head(5)
            .tolist()
        )

        sample_text = " | ".join(sample_values)

        inspection_rows.append(
            {
                "Dataset_File": file_path.name,
                "Relative_Path": relative_path,
                "Data_Area": data_area,
                "Dataset_Rows": len(df),
                "Column_Name": column,
                "Data_Type": str(series.dtype),
                "Non_Null_Count": non_null,
                "Null_Count": null_count,
                "Null_Percent": round(
                    (null_count / len(df) * 100), 2
                ) if len(df) > 0 else 0,
                "Unique_Count": unique_count,
                "Sample_Values": sample_text,
            }
        )

        print(f"COLUMN: {column}")
        print(f"  dtype: {series.dtype}")
        print(f"  non-null: {non_null}")
        print(f"  null: {null_count}")
        print(f"  unique: {unique_count}")
        print(f"  samples: {sample_text}")
        print()

inspection_df = pd.DataFrame(inspection_rows)

expected_columns = [
    "Dataset_File",
    "Relative_Path",
    "Data_Area",
    "Dataset_Rows",
    "Column_Name",
    "Data_Type",
    "Non_Null_Count",
    "Null_Count",
    "Null_Percent",
    "Unique_Count",
    "Sample_Values",
]

if list(inspection_df.columns) != expected_columns:
    raise ValueError("Unexpected inspection output schema.")

if inspection_df.empty:
    raise ValueError("Inspection output is empty.")

if inspection_df["Dataset_File"].nunique() != len(csv_files):
    raise ValueError(
        "Not all CSV files were represented in the inspection output."
    )

inspection_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("=" * 90)
print("STEP 3A COMPLETE")
print("=" * 90)
print(f"Datasets inspected: {inspection_df['Dataset_File'].nunique()}")
print(f"Total columns inspected: {len(inspection_df)}")
print()
print("Inspection saved to:")
print(OUTPUT_FILE)
print()
print("Validation:")
print("  All CSV files inspected: PASS")
print("  Detailed column inspection created: PASS")
print("  Existing NME data modified: NO")
print()
print("NEXT:")
print("Send this terminal output for review before Step 3B.")

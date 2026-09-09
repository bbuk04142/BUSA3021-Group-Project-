from pathlib import Path
import pandas as pd

# ---------------------------------------------------------
# NME Persona 3 Feasibility Audit
# Step 3B-R01: Inspect CME Industry / Sector evidence
#
# Requirement:
# R01 - CME Industry / Sector
#
# Purpose:
# - Find every structured NME CSV containing an Industry or Sector field
# - Inspect the actual category values used
# - Identify differences in classification/naming across datasets
#
# IMPORTANT:
# - Existing structured data is READ ONLY
# - No automatic FULL/PARTIAL/MISSING judgement is made here
# ---------------------------------------------------------

DATA_DIR = Path("persona3/NME/data")
OUTPUT_DIR = Path("persona3/NME/feasibility")
OUTPUT_FILE = OUTPUT_DIR / "03b_r01_industry_sector_evidence.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

csv_files = sorted(DATA_DIR.rglob("*.csv"))

evidence_rows = []

print("=" * 90)
print("R01 — CME INDUSTRY / SECTOR EVIDENCE INSPECTION")
print("=" * 90)
print()

for file_path in csv_files:
    df = pd.read_csv(file_path)

    matching_columns = [
        col for col in df.columns
        if str(col).strip().lower() in {"industry", "sector"}
    ]

    if not matching_columns:
        continue

    for column in matching_columns:
        values = (
            df[column]
            .dropna()
            .astype(str)
            .str.strip()
        )

        unique_values = sorted(values.drop_duplicates().tolist())

        relative_path = file_path.as_posix()

        evidence_rows.append({
            "Requirement_ID": "R01",
            "Requirement": "CME Industry / Sector",
            "Dataset_File": file_path.name,
            "Relative_Path": relative_path,
            "Industry_Field": column,
            "Dataset_Rows": len(df),
            "Non_Null_Industry_Values": int(values.shape[0]),
            "Unique_Industry_Count": len(unique_values),
            "Unique_Industry_Values": " | ".join(unique_values),
        })

        print("-" * 90)
        print(f"FILE: {relative_path}")
        print(f"FIELD: {column}")
        print(f"ROWS: {len(df)}")
        print(f"NON-NULL: {len(values)}")
        print(f"UNIQUE INDUSTRY VALUES: {len(unique_values)}")
        print()

        for value in unique_values:
            count = int((values == value).sum())
            print(f"  {value}: {count}")

        print()


evidence_df = pd.DataFrame(evidence_rows)

if evidence_df.empty:
    raise ValueError(
        "No Industry or Sector fields were found in the structured NME CSV files."
    )

evidence_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)


# ---------------------------------------------------------
# Build a cross-dataset category comparison
# ---------------------------------------------------------

all_category_rows = []

for _, row in evidence_df.iterrows():
    categories = row["Unique_Industry_Values"].split(" | ")

    for category in categories:
        all_category_rows.append({
            "Category": category,
            "Dataset_File": row["Dataset_File"],
        })

category_df = pd.DataFrame(all_category_rows)

category_summary = (
    category_df.groupby("Category")
    .agg(
        Dataset_Count=("Dataset_File", "nunique"),
        Datasets=("Dataset_File", lambda x: " | ".join(sorted(set(x))))
    )
    .reset_index()
    .sort_values(
        ["Dataset_Count", "Category"],
        ascending=[False, True]
    )
)

print("=" * 90)
print("CROSS-DATASET INDUSTRY CATEGORY COMPARISON")
print("=" * 90)

for _, row in category_summary.iterrows():
    print(
        f"{row['Category']} "
        f"-> appears in {row['Dataset_Count']} dataset(s)"
    )

print()

print("=" * 90)
print("R01 INSPECTION COMPLETE")
print("=" * 90)
print(f"Datasets containing Industry/Sector: {len(evidence_df)}")
print(f"Distinct category labels across those datasets: {category_df['Category'].nunique()}")
print()
print("Evidence saved to:")
print(OUTPUT_FILE)
print()
print("IMPORTANT:")
print("- Industry/Sector presence has now been evidenced from actual NME CSV files.")
print("- Category naming consistency still requires review.")
print("- No final R01 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R01 classification.")

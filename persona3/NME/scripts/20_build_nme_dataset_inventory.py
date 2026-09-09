from pathlib import Path
import pandas as pd

# ---------------------------------------------------------
# NME Persona 3 Feasibility Audit
# Step 1: Build an inventory of all structured NME CSV files
# ---------------------------------------------------------

DATA_DIR = Path("persona3/NME/data")
OUTPUT_DIR = Path("persona3/NME/feasibility")
OUTPUT_FILE = OUTPUT_DIR / "01_nme_dataset_inventory.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def infer_data_area(file_path: Path) -> str:
    """Return the first folder below data/ as the data area."""
    relative = file_path.relative_to(DATA_DIR)

    if len(relative.parts) > 1:
        return relative.parts[0]

    return "root"


def infer_unit_of_analysis(df: pd.DataFrame, file_path: Path) -> str:
    """
    Infer a broad unit of analysis from actual column names.
    This is descriptive only and does not change source data.
    """
    cols = {str(c).strip().lower() for c in df.columns}
    filename = file_path.stem.lower()

    has_rank = "rank" in cols
    has_name = "name" in cols or "organisation" in cols or "organization" in cols
    has_state = "state" in cols or "state_territory" in cols
    has_industry = "industry" in cols or "sector" in cols
    has_year = "year" in cols
    has_source_page = "source_page" in cols

    if has_rank and has_name:
        return "Organisation / ranked organisation"

    if has_name and has_state and has_industry:
        return "Organisation × State × Industry"

    if has_name and has_state:
        return "Organisation × State"

    if has_state and has_industry:
        return "State × Industry"

    if has_industry and has_year:
        return "Industry × Year"

    if has_state and has_year:
        return "State × Year"

    if has_industry:
        return "Industry"

    if has_state:
        return "State / Territory"

    if has_year:
        return "Year / time series"

    if "gender" in filename:
        return "Workforce / gender category"

    if "employment" in filename:
        return "Employment measure"

    if "data_quality" in filename or "quality_notes" in filename:
        return "Data quality note"

    if has_source_page:
        return "Source-derived record"

    return "Other / requires review"


def detect_key_candidates(df: pd.DataFrame) -> str:
    """
    Identify possible join/key fields based only on columns that actually exist.
    """
    candidate_names = [
        "Rank",
        "Name",
        "Organisation",
        "Organization",
        "State",
        "State_Territory",
        "Industry",
        "Sector",
        "Year",
        "Source_Page",
    ]

    actual = []

    lower_lookup = {str(c).lower(): str(c) for c in df.columns}

    for candidate in candidate_names:
        key = candidate.lower()

        if key in lower_lookup:
            actual.append(lower_lookup[key])

    return " | ".join(actual)


def detect_dimension_flags(df: pd.DataFrame) -> dict:
    """Record whether important Persona 3 dimensions are actually present."""
    cols = {str(c).strip().lower() for c in df.columns}

    def contains_any(words):
        for col in cols:
            for word in words:
                if word in col:
                    return True
        return False

    return {
        "Has_Organisation": contains_any(
            ["name", "organisation", "organization"]
        ),
        "Has_State": contains_any(
            ["state", "territory"]
        ),
        "Has_Industry": contains_any(
            ["industry", "sector"]
        ),
        "Has_Employment": contains_any(
            ["employment", "employee"]
        ),
        "Has_Turnover_Revenue": contains_any(
            ["turnover", "revenue"]
        ),
        "Has_Assets": contains_any(
            ["asset"]
        ),
        "Has_Membership": contains_any(
            ["member"]
        ),
        "Has_Year": contains_any(
            ["year"]
        ),
        "Has_Source_Page": contains_any(
            ["source_page"]
        ),
    }


csv_files = sorted(DATA_DIR.rglob("*.csv"))

if not csv_files:
    raise FileNotFoundError(
        f"No CSV files were found under: {DATA_DIR}"
    )

inventory_rows = []

print("=" * 80)
print("NME DATASET INVENTORY — STEP 1")
print("=" * 80)
print(f"Scanning: {DATA_DIR}")
print(f"CSV files found: {len(csv_files)}")
print()

for file_path in csv_files:
    df = pd.read_csv(file_path)

    flags = detect_dimension_flags(df)

    relative_path = file_path.as_posix()

    inventory_rows.append(
        {
            "Dataset_File": file_path.name,
            "Relative_Path": relative_path,
            "Data_Area": infer_data_area(file_path),
            "Rows": len(df),
            "Columns_Count": len(df.columns),
            "Columns": " | ".join(map(str, df.columns)),
            "Unit_of_Analysis_Initial": infer_unit_of_analysis(
                df, file_path
            ),
            "Potential_Key_Fields": detect_key_candidates(df),
            **flags,
        }
    )

    print(f"[OK] {relative_path}")
    print(f"     Rows: {len(df)}")
    print(f"     Columns: {len(df.columns)}")
    print(f"     Unit: {inventory_rows[-1]['Unit_of_Analysis_Initial']}")
    print()


inventory_df = pd.DataFrame(inventory_rows)

inventory_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("=" * 80)
print("STEP 1 COMPLETE")
print("=" * 80)
print(f"Datasets inventoried: {len(inventory_df)}")
print(f"Inventory saved to:")
print(OUTPUT_FILE)
print()

print("Data areas:")
for area, count in inventory_df["Data_Area"].value_counts().sort_index().items():
    print(f"  {area}: {count} CSV file(s)")

print()
print("IMPORTANT:")
print("- Existing files under persona3/NME/data were READ ONLY.")
print("- No existing structured data files were modified.")
print("- Availability/feasibility conclusions have NOT been made yet.")
print("- This inventory will be reviewed before Step 2.")

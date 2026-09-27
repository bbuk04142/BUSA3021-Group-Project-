from pathlib import Path
import csv

# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
source_dir = persona_dir / "NME" / "analysis_package" / "core_sources"

filenames = (
    "nme_industry_overview_2024_25.csv",
    "nme_state_overview_2024_25.csv",
    "nme_top100_industry_count_2024_25.csv",
)

for filename in filenames:
    path = source_dir / filename
    if not path.is_file():
        raise FileNotFoundError(f"Source file not found: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames
        rows = list(reader)

    print(f"\n{'=' * 80}")
    print(f"FILE: {filename}")
    print(f"ROWS: {len(rows)}")
    print(f"COLUMNS: {columns}")

    for number, row in enumerate(rows, start=1):
        print(f"\nSOURCE ROW {number}")
        for column in columns:
            print(f"  {column}: {row[column]}")

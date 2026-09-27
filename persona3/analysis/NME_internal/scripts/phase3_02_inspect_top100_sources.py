from pathlib import Path
import csv

# Phase 3, Step 02: inspect the underlying Top 100 source tables.
# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
source_dir = persona_dir / "NME" / "analysis_package" / "core_sources"

filenames = (
    "nme_industry_state_turnover_2024_25.csv",
    "nme_top100_industry_count_2024_25.csv",
    "nme_top100_industry_revenue_2024_25.csv",
    "nme_state_top100_summary_2024_25.csv",
)

for filename in filenames:
    path = source_dir / filename

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames
        rows = list(reader)

    if not columns:
        raise ValueError(f"No header: {filename}")

    print(f"\n{'=' * 80}")
    print(f"FILE: {filename}")
    print(f"ROWS: {len(rows)}")
    print(f"COLUMNS: {', '.join(columns)}")

    print("NON-BLANK COUNTS BY COLUMN:")
    for column in columns:
        count = sum(bool(row[column].strip()) for row in rows)
        print(f"  {column}: {count}/{len(rows)}")

    print("\nSOURCE ROWS:")
    for number, row in enumerate(rows, start=1):
        values = " | ".join(
            f"{column}={row[column] or '[blank]'}" for column in columns
        )
        print(f"  {number:>2}. {values}")

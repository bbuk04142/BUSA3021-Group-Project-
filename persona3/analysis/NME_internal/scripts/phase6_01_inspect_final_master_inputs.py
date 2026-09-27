from collections import Counter
from pathlib import Path
import csv

# Phase 6, Step 01: inspect inputs for the two-file team delivery.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"

inputs = (
    ("phase2_industry_cme_context.csv", 5),
    ("phase2_state_cme_context.csv", 8),
    ("phase3_top100_industry_counts.csv", 14),
    ("phase3_top100_state_counts.csv", 8),
    ("phase3_top100_state_industry_turnover.csv", 28),
)

all_ids = []
numeric_values = 0

for filename, expected_rows in inputs:
    path = output_dir / filename

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames or []
        rows = list(reader)

    if len(rows) != expected_rows:
        raise ValueError(
            f"{filename}: expected {expected_rows} rows, "
            f"found {len(rows)}"
        )

    ids = []
    for row in rows:
        if "Master_Record_IDs" in row:
            row_ids = row["Master_Record_IDs"].split(";")
            if len(row_ids) != 4:
                raise ValueError(f"Expected four IDs in {filename}")
        elif "Master_Record_ID" in row:
            row_ids = [row["Master_Record_ID"]]
        else:
            raise ValueError(f"No Master Record ID column: {filename}")

        if any(not record_id.strip() for record_id in row_ids):
            raise ValueError(f"Blank Master Record ID: {filename}")

        ids.extend(row_ids)

    all_ids.extend(ids)
    numeric_values += len(ids)

    scopes = Counter(row["Scope"] for row in rows)
    periods = Counter(row["Period"] for row in rows)

    print(f"\nFILE: {filename}")
    print(f"  Input rows: {len(rows)}")
    print(f"  Numeric observations: {len(ids)}")
    print(f"  Columns: {', '.join(columns)}")
    print(f"  Scopes: {dict(scopes)}")
    print(f"  Periods: {dict(periods)}")

duplicates = [
    record_id for record_id, count in Counter(all_ids).items()
    if count > 1
]

print("\nFINAL MASTER DESIGN CHECK:")
print(f"  Input files: {len(inputs)}")
print(f"  Numeric observations: {numeric_values}")
print(f"  Unique Master Record IDs: {len(set(all_ids))}")
print(f"  Duplicate Master Record IDs: {duplicates}")

if numeric_values != 102 or duplicates:
    raise ValueError("Final Master input coverage is not safe")

print("RESULT: PASS - 102 distinct numeric observations")
print("No final-delivery files were created.")

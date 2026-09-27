from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
master_path = (
    persona_dir / "WCM" / "analysis_package" / "data"
    / "wcm_persona3_analysis_master.csv"
)

if not master_path.is_file():
    raise FileNotFoundError(f"WCM Master not found: {master_path}")

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    columns = reader.fieldnames
    rows = list(reader)

if not columns:
    raise ValueError("WCM Master has no header row.")

print(f"MASTER: {master_path}")
print(f"ROWS: {len(rows)}")
print(f"COLUMNS: {len(columns)}")

print("\nCOLUMN NAMES AND NON-BLANK COUNTS:")
for column in columns:
    non_blank = sum(bool((row[column] or "").strip()) for row in rows)
    print(f"  {column}: {non_blank}/{len(rows)}")

print("\nFIRST TWO ROWS:")
for index, row in enumerate(rows[:2], start=1):
    print(f"\nROW {index}")
    for column in columns:
        value = (row[column] or "").strip()
        print(f"  {column}: {value if value else '[blank]'}")

print("\nLOW-CARDINALITY COLUMN VALUES (up to 12 distinct non-blank values):")
for column in columns:
    counts = Counter(
        (row[column] or "").strip()
        for row in rows
        if (row[column] or "").strip()
    )
    if 1 <= len(counts) <= 12:
        print(f"  {column}: {dict(sorted(counts.items()))}")

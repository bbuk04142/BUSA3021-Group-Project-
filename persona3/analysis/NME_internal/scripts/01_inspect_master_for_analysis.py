from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
master_path = (
    persona_dir
    / "NME"
    / "analysis_package"
    / "NME_Persona3_Internal_Analysis_Master.csv"
)

if not master_path.is_file():
    raise FileNotFoundError(f"Master file not found: {master_path}")

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    columns = reader.fieldnames
    rows = list(reader)

if not columns:
    raise ValueError("The Master has no header row.")

required = {"Metric", "Record_Level", "Scope", "Period"}
missing = required - set(columns)
if missing:
    raise ValueError(f"Required columns are missing: {sorted(missing)}")

print(f"MASTER: {master_path}")
print(f"ROWS: {len(rows)}")

print("\nCOLUMNS:")
for column in columns:
    print(f"  {column}")

print("\nMETRIC | RECORD LEVEL | SCOPE | PERIOD:")
combinations = Counter(
    (
        row["Metric"].strip(),
        row["Record_Level"].strip(),
        row["Scope"].strip(),
        row["Period"].strip(),
    )
    for row in rows
)

for (metric, level, scope, period), count in sorted(combinations.items()):
    print(
        f"{count:>3} | Metric={metric} | Level={level} "
        f"| Scope={scope} | Period={period}"
    )

print(f"\nNUMBER OF DISTINCT COMBINATIONS: {len(combinations)}")

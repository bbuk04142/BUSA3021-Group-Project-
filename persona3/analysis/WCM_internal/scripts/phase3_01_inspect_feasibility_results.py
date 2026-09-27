from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
feasibility_dir = persona_dir / "WCM" / "feasibility_results"

filenames = (
    "wcm_persona3_question_feasibility_summary.csv",
    "wcm_persona3_requirement_feasibility.csv",
)

for filename in filenames:
    path = feasibility_dir / filename
    if not path.is_file():
        raise FileNotFoundError(f"Feasibility file not found: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames
        rows = list(reader)

    if not columns:
        raise ValueError(f"No header row: {path}")

    print("\n" + "=" * 72)
    print(f"FILE: {filename}")
    print(f"ROWS: {len(rows)}")
    print(f"COLUMNS: {columns}")

    for index, row in enumerate(rows, start=1):
        print(f"\nROW {index}")
        for column in columns:
            value = (row[column] or "").strip()
            print(f"  {column}: {value if value else '[blank]'}")

print("\nExisting feasibility files were read only.")

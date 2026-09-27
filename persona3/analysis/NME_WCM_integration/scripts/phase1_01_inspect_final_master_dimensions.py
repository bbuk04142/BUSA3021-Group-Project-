from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
analysis_root = Path(__file__).resolve().parents[2]
nme_path = (
    analysis_root / "NME_internal" / "final_delivery"
    / "NME_Persona3_Analysis_Master.csv"
)
wcm_path = (
    analysis_root / "WCM_internal" / "final_delivery"
    / "WCM_Persona3_Analysis_Master.csv"
)

def load(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames
        rows = list(reader)
    if not columns or not rows:
        raise ValueError(f"Missing columns or rows: {path}")
    return columns, rows

nme_columns, nme = load(nme_path)
wcm_columns, wcm = load(wcm_path)

if len(nme) != 102 or len(wcm) != 83:
    raise ValueError(
        f"Unexpected final Master sizes: NME={len(nme)}, WCM={len(wcm)}"
    )

for label, rows, columns, dimensions in (
    (
        "NME", nme, nme_columns,
        ("Record_Level", "Metric", "Unit", "Period", "Scope", "Coverage"),
    ),
    (
        "WCM", wcm, wcm_columns,
        (
            "Record_Level", "Metric", "Unit", "Measure_Period",
            "Ranking_Coverage", "Population_Scope",
        ),
    ),
):
    print("\n" + "=" * 72)
    print(f"{label} FINAL MASTER: {len(rows)} rows")
    print(f"COLUMNS: {len(columns)}")

    for field in dimensions:
        if field not in columns:
            raise ValueError(f"{label}: missing required column {field}")
        counts = Counter(row[field].strip() for row in rows)
        print(f"\n{field} ({len(counts)} distinct):")
        for value, count in sorted(counts.items()):
            print(f"  {value or '[blank]'}: {count}")

    question_field = "Relevant_Questions"
    if question_field in columns:
        print("\nRelevant_Questions values:")
        for value, count in sorted(Counter(
            row[question_field].strip() for row in rows
        ).items()):
            print(f"  {value or '[blank]'}: {count}")

print("\nDIAGNOSTIC ONLY: no Master rows were merged or modified.")

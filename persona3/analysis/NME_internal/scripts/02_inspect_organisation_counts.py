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

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

metrics = ("Total_CME_Organisations", "Top100_Organisation_Count")

for metric in metrics:
    selected = [row for row in rows if row["Metric"].strip() == metric]
    print(f"\n{'=' * 80}")
    print(f"METRIC: {metric} | ROWS: {len(selected)}")

    for level in ("Industry", "State"):
        level_rows = [
            row for row in selected
            if row["Record_Level"].strip() == level
        ]
        print(f"\nRECORD LEVEL: {level} | ROWS: {len(level_rows)}")

        for row in level_rows:
            print(
                f"ID={row['Record_ID']} | "
                f"Industry={row['Industry'] or '[blank]'} | "
                f"State={row['State'] or '[blank]'} | "
                f"Value={row['Value']} {row['Unit']} | "
                f"Period={row['Period']} | Scope={row['Scope']}"
            )
            print(
                f"  Coverage={row['Coverage']} | "
                f"Source={row['Source_Dataset']} row {row['Source_Row']}"
            )
            if row["Interpretation_Note"].strip():
                print(f"  Note={row['Interpretation_Note']}")

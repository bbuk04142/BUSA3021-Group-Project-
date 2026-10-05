import csv
from collections import defaultdict
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
path = (
    repo / "persona3/analysis/WCM_internal/final_delivery"
    / "WCM_Persona3_Analysis_Master.csv"
)

with path.open(encoding="utf-8-sig", newline="") as handle:
    rows = list(csv.DictReader(handle))

australian = [
    row for row in rows
    if row["Record_Level"] == "Organisation"
    and row["Country"] == "Australia"
]
by_name = defaultdict(list)
for row in australian:
    by_name[row["Organisation_Name"]].append(row)

print(f"WCM MASTER RECORDS: {len(rows)}")
print(f"AUSTRALIAN ORGANISATION RECORDS: {len(australian)}")
print(f"DISTINCT AUSTRALIAN ORGANISATIONS: {len(by_name)}")

for name, records in sorted(by_name.items()):
    print(f"\nORGANISATION: {name}")
    print(f"  WCM activity: {sorted({r['WCM_Economic_Activity'] for r in records})}")
    for row in records:
        print(
            f"  {row['Analysis_Record_ID']} | {row['Metric']}="
            f"{row['Value']} | unit={row['Unit']} | "
            f"period={row['Measure_Period']} | "
            f"employee_type={row['Employee_Measure_Type'] or '<none>'} | "
            f"PDF_page={row['Source_PDF_Page']}"
        )

print(
    "\nBOUNDARY: These are selected Australian organisations in WCM rankings, "
    "not an Australian CME sector population or occupation-shortage dataset."
)

import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
analysis = base.parent
workbook_path = base / "raw_classmate_provided" / "NME_Persona3_Internal_Analysis.xlsx"
master_path = analysis / "NME_internal" / "final_delivery" / "NME_Persona3_Analysis_Master.csv"

fields = ["Record_Level", "State", "State_Name", "Industry",
          "Metric", "Value", "Unit", "Period", "Scope", "Coverage"]

def normalise(field, value):
    if value is None:
        return ""
    if field == "Value":
        try:
            return str(Decimal(str(value).replace(",", "")).normalize())
        except InvalidOperation:
            pass
    return " ".join(str(value).split())

def read_sheet(wb, sheet_name):
    rows = wb[sheet_name].iter_rows(values_only=True)
    header = [str(v) if v is not None else "" for v in next(rows)]
    records = []
    for row in rows:
        item = dict(zip(header, row))
        if item.get("Record_ID") is not None:
            records.append(item)
    return records

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    master = list(csv.DictReader(file))

wb = load_workbook(workbook_path, read_only=True, data_only=False)
try:
    sheets = {
        "Master Audit": read_sheet(wb, "Master Audit"),
        "Clean Data": read_sheet(wb, "Clean Data"),
    }
finally:
    wb.close()

master_by_id = {r["Record_ID"]: r for r in master}
print(f"Your NME analysis master: {len(master)} rows, {len(master_by_id)} unique IDs")

for name, records in sheets.items():
    counts = Counter(str(r["Record_ID"]) for r in records)
    by_id = {str(r["Record_ID"]): r for r in records}
    shared = sorted(set(master_by_id) & set(by_id))
    only_master = sorted(set(master_by_id) - set(by_id))
    only_workbook = sorted(set(by_id) - set(master_by_id))
    differences = []

    for record_id in shared:
        for field in fields:
            left = normalise(field, master_by_id[record_id].get(field))
            right = normalise(field, by_id[record_id].get(field))
            if left != right:
                differences.append((record_id, field, left, right))

    print(f"\n{name}: {len(records)} rows, {len(by_id)} unique IDs")
    print(f"Duplicate IDs: {[key for key, count in counts.items() if count > 1]}")
    print(f"Shared IDs: {len(shared)}")
    print(f"Only in your analysis master: {len(only_master)}; examples: {only_master[:15]}")
    print(f"Only in workbook sheet: {len(only_workbook)}; examples: {only_workbook[:15]}")
    print(f"Field differences on shared IDs: {len(differences)}")
    for record_id, field, left, right in differences[:20]:
        print(f"  {record_id} | {field} | master={left!r} | workbook={right!r}")

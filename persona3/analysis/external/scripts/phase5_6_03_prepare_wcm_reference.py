import csv
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
source_path = (
    repo / "persona3/analysis/WCM_internal/final_delivery"
    / "WCM_Persona3_Analysis_Master.csv"
)
delivery = repo / "persona3/analysis/integrated/final_delivery"
destination = delivery / "Persona3_WCM_Organisation_Context.csv"

with source_path.open(encoding="utf-8-sig", newline="") as handle:
    reader = csv.DictReader(handle)
    original_columns = reader.fieldnames
    source_rows = list(reader)

selected = [
    row for row in source_rows
    if row["Record_Level"] == "Organisation"
    and row["Country"] == "Australia"
]

ids = [row["Analysis_Record_ID"] for row in selected]
names = {row["Organisation_Name"] for row in selected}
if len(selected) != 13 or len(names) != 3 or len(set(ids)) != 13:
    raise ValueError("Expected 13 unique WCM observations for three Australian organisations")

added_columns = ["Delivery_Source_Master", "Persona3_Context_Use"]
result = []
for source_row in selected:
    row = dict(source_row)
    row["Delivery_Source_Master"] = source_path.relative_to(repo).as_posix()
    row["Persona3_Context_Use"] = (
        "Selected Australian WCM-ranked organisation example for Q1/Q3 context. "
        "Retain its original period, unit and ranking coverage. "
        "Do not infer occupation shortages, combine USD values with NME AUD totals, "
        "or count the organisation as additional to NME without overlap verification."
    )
    result.append(row)

delivery.mkdir(parents=True, exist_ok=True)
with destination.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=original_columns + added_columns)
    writer.writeheader()
    writer.writerows(result)

with destination.open(encoding="utf-8-sig", newline="") as handle:
    written = list(csv.DictReader(handle))

source_by_id = {row["Analysis_Record_ID"]: row for row in selected}
if len(written) != 13 or {r["Analysis_Record_ID"] for r in written} != set(ids):
    raise ValueError("Written WCM record coverage differs from source")

checked = 0
for row in written:
    original = source_by_id[row["Analysis_Record_ID"]]
    for column in original_columns:
        if row[column] != original[column]:
            raise ValueError(f"Source value changed: {row['Analysis_Record_ID']} | {column}")
        checked += 1

print(f"DELIVERY FOLDER: {delivery}")
print(f"OUTPUT: {destination.name}")
print(f"OBSERVATIONS: {len(written)}")
print(f"ORGANISATIONS: {len(names)}")
print(f"ORIGINAL SOURCE CELLS VERIFIED: {checked}")
print("SOURCE VALUE MISMATCHES: 0")
print("PACKAGE STATUS: IN_PREPARATION")

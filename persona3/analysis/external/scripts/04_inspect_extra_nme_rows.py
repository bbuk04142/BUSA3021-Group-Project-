import csv
from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
master_path = base.parent / "NME_internal" / "final_delivery" / "NME_Persona3_Analysis_Master.csv"
workbook_path = base / "raw_classmate_provided" / "NME_Persona3_Internal_Analysis.xlsx"

with master_path.open(encoding="utf-8-sig", newline="") as file:
    master_ids = {row["Record_ID"] for row in csv.DictReader(file)}

wb = load_workbook(workbook_path, read_only=True, data_only=False)
try:
    rows = wb["Clean Data"].iter_rows(values_only=True)
    headers = [str(value) if value is not None else "" for value in next(rows)]
    print("CLEAN DATA COLUMNS:", " | ".join(headers))

    extra = []
    for row in rows:
        record = dict(zip(headers, row))
        record_id = record.get("Record_ID")
        if record_id and str(record_id) not in master_ids:
            extra.append(record)

    print(f"\nROWS ONLY IN CLASSMATE CLEAN DATA: {len(extra)}")
    for record in extra:
        print(
            f"{record.get('Record_ID')} | "
            f"level={record.get('Record_Level')} | "
            f"state={record.get('State')} | "
            f"industry={record.get('Industry')} | "
            f"metric={record.get('Metric')} | "
            f"value={record.get('Value')} | "
            f"period={record.get('Period')} | "
            f"scope={record.get('Scope')} | "
            f"source={record.get('Source_Dataset')} | "
            f"page={record.get('Source_Page')}"
        )
finally:
    wb.close()

from pathlib import Path
from openpyxl import load_workbook
import re

external = Path(__file__).resolve().parents[1]
official = external / "raw_official_spotcheck" / "2025_OSD_downloadable_Tables_and_Figures.xlsx"
classmate = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"

def is_target(value):
    if value is None:
        return False
    text = str(value).strip()
    if re.search(r"(?<!\d)7211(?!\d)", text):
        return True
    normalised = re.sub(r"[^a-z]", "", text.lower())
    return "agriculturalforestryandhorticulturalplantoperators" in normalised

def preview(row, limit=9):
    parts = []
    for index, value in enumerate(row, 1):
        if value is not None and str(value).strip():
            parts.append(f"C{index}={str(value)[:140]!r}")
    return " | ".join(parts[:limit])

print("OFFICIAL OSD: SEARCH ALL SHEETS FOR CODE 7211 OR OCCUPATION TITLE")
wb = load_workbook(official, read_only=True, data_only=True)
try:
    total = 0
    for ws in wb.worksheets:
        matches = 0
        for row_number, row in enumerate(ws.iter_rows(values_only=True), 1):
            if any(is_target(value) for value in row):
                matches += 1
                total += 1
                if matches <= 5:
                    print(f"  {ws.title} R{row_number}: {preview(row)}")
        if matches:
            print(f"  {ws.title}: {matches} matching row(s)")
    print(f"TOTAL MATCHING ROWS: {total}")
finally:
    wb.close()

print("\nCLASSMATE Q2: CODE 7211")
wb = load_workbook(classmate, read_only=True, data_only=True)
try:
    ws = wb["Q2_Occupations"]
    rows = ws.iter_rows(values_only=True)
    headers = next(rows)
    for row in rows:
        record = dict(zip(headers, row))
        if str(record.get("ANZSCO_v13_Unit_Group", "")).strip() == "7211":
            for field in (
                "Occupation_v13", "National_In_Shortage", "National_Ratings",
                "Drivers", "Driver_Status", "Crosswalk_Type",
                "Crosswalk_Confidence", "Evidence_Status"
            ):
                print(f"  {field}: {record.get(field)!r}")
finally:
    wb.close()

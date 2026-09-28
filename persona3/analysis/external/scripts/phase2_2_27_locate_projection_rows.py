import sys
sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace")

from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
official = external / "raw_official_spotcheck" / "employment_projections_-_may_2025_to_may_2035.xlsx"
classmate = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"

targets = (
    "truck drivers",
    "motor mechanics",
    "technical sales representatives",
)

def show(row, limit=16):
    cells = [
        f"C{index}={str(value)[:90]!r}"
        for index, value in enumerate(row, start=1)
        if value is not None and str(value).strip()
    ]
    return " | ".join(cells[:limit])

print(f"OFFICIAL FILE: {official.name} | bytes={official.stat().st_size}")
wb = load_workbook(official, read_only=True, data_only=True)
try:
    print("SHEETS: " + " | ".join(wb.sheetnames))
    for ws in wb.worksheets:
        found = []
        for row_number, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if any(
                target in str(value).lower()
                for value in row
                if value is not None
                for target in targets
            ):
                found.append((row_number, row))
        if found:
            print(f"\nOFFICIAL SHEET: {ws.title} | matching rows: {len(found)}")
            for row_number, row in found[:9]:
                print(f"  R{row_number}: {show(row)}")
finally:
    wb.close()

print("\nCLASSMATE SHEET: Q2_Occupations")
wb = load_workbook(classmate, read_only=True, data_only=True)
try:
    ws = wb["Q2_Occupations"]
    for row_number, row in enumerate(ws.iter_rows(values_only=True), start=1):
        if row_number <= 5 and any(value is not None for value in row):
            print(f"  HEADER R{row_number}: {show(row)}")
        if any(
            str(value).strip().removesuffix(".0") in {"7331", "3212", "2254"}
            for value in row[:4]
            if value is not None
        ):
            print(f"  TARGET R{row_number}: {show(row, limit=22)}")
finally:
    wb.close()

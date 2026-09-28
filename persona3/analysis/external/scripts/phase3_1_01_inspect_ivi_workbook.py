import sys
sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace")

from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
source = external / "raw_official_gapfill" / (
    "internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx"
)

def preview(row, limit=14):
    cells = [
        f"C{index}={str(value)[:95]!r}"
        for index, value in enumerate(row, start=1)
        if value is not None and str(value).strip()
    ]
    return " | ".join(cells[:limit])

print(f"FILE: {source.name} | bytes={source.stat().st_size}")
wb = load_workbook(source, read_only=True, data_only=True)
try:
    print("SHEETS: " + " | ".join(wb.sheetnames))
    for ws in wb.worksheets:
        print(f"\nSHEET: {ws.title}")
        print(f"REPORTED SIZE: rows={ws.max_row} | columns={ws.max_column}")
        for row_number, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if row_number > 8:
                break
            if any(value is not None for value in row):
                print(f"  R{row_number}: {preview(row)}")
finally:
    wb.close()

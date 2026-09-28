import sys
sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace")

from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
source = external / "raw_official_spotcheck" / "ANZSCO_2022_correspondence_tables.xlsx"

wb = load_workbook(source, read_only=True, data_only=True)
try:
    for ws in wb.worksheets:
        print(f"\nSHEET: {ws.title}")
        for row_number, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if row_number > 12:
                break
            cells = [
                f"C{index}={str(value)[:160]!r}"
                for index, value in enumerate(row, start=1)
                if value is not None and str(value).strip()
            ]
            if cells:
                print(f"  R{row_number}: {' | '.join(cells[:8])}")
finally:
    wb.close()

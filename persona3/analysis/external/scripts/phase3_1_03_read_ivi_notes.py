import sys
import textwrap
sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace")

from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
source = external / "raw_official_gapfill" / (
    "internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx"
)

wb = load_workbook(source, read_only=True, data_only=True)
try:
    ws = wb["Notes"]
    for row_number, row in enumerate(ws.iter_rows(values_only=True), start=1):
        for column_number, value in enumerate(row, start=1):
            if value is None or not str(value).strip():
                continue
            print(f"NOTES R{row_number} C{column_number}")
            for line in str(value).splitlines():
                for segment in textwrap.wrap(
                    line, width=110, break_long_words=False,
                    replace_whitespace=False
                ):
                    print(f"  {segment}")
finally:
    wb.close()

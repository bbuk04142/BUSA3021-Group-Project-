import sys
sys.stdout.reconfigure(encoding='ascii', errors='backslashreplace')
from pathlib import Path
from openpyxl import load_workbook
import re

external = Path(__file__).resolve().parents[1]
source = external / "raw_official_spotcheck" / "ANZSCO_2022_correspondence_tables.xlsx"

print(f"SOURCE: {source.name} | bytes={source.stat().st_size}")
wb = load_workbook(source, read_only=True, data_only=True)

targets = re.compile(r"(?<!\d)(2254|2341)(?!\d)", re.IGNORECASE)
titles = ("technical sales representative", "agricultural, fisheries and forestry scientist")

try:
    for ws in wb.worksheets:
        print(f"\nSHEET: {ws.title}")
        shown = 0
        matches = 0

        for row_number, row in enumerate(ws.iter_rows(values_only=True), start=1):
            cells = [
                f"C{index}={str(value)[:110]!r}"
                for index, value in enumerate(row, start=1)
                if value is not None and str(value).strip()
            ]
            if not cells:
                continue

            joined = " ".join(str(value) for value in row if value is not None).lower()
            if targets.search(joined) or any(title in joined for title in titles):
                matches += 1
                if shown < 12:
                    print(f"  R{row_number}: {' | '.join(cells[:12])}")
                    shown += 1

        print(f"  Matching rows: {matches}; displayed: {shown}")
finally:
    wb.close()

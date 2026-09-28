import sys
sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace")

from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
source = external / "raw_official_spotcheck" / "ANZSCO_2021_correspondence.xlsx"

def relevant(value):
    if value is None:
        return False
    text = str(value).strip().removesuffix(".0")
    return text.isdigit() and len(text) == 6 and text[:4] in {"2254", "2341"}

print(f"FILE: {source.name} | bytes={source.stat().st_size}")
wb = load_workbook(source, read_only=True, data_only=True)

try:
    for ws in wb.worksheets:
        print(f"\nSHEET: {ws.title}")

        header_rows = []
        matches = []

        for row_number, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if row_number <= 7:
                cells = [
                    f"C{index}={str(value)[:140]!r}"
                    for index, value in enumerate(row, start=1)
                    if value is not None and str(value).strip()
                ]
                if cells:
                    header_rows.append(f"  R{row_number}: {' | '.join(cells[:7])}")

            if row_number <= 7:
                continue

            code_columns = [
                (index, str(value).strip().removesuffix(".0"))
                for index, value in enumerate(row, start=1)
                if relevant(value)
            ]
            if code_columns:
                cells = [
                    f"C{index}={str(value)[:100]!r}"
                    for index, value in enumerate(row, start=1)
                    if value is not None and str(value).strip()
                ]
                matches.append(f"  R{row_number}: {' | '.join(cells[:9])}")

        for line in header_rows:
            print(line)
        print(f"  RELATED ROWS: {len(matches)}")
        for line in matches[:30]:
            print(line)
        if len(matches) > 30:
            print(f"  ADDITIONAL ROWS NOT DISPLAYED: {len(matches) - 30}")
finally:
    wb.close()

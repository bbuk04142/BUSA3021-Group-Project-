import sys
sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace")

from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
source = external / "raw_official_spotcheck" / "ANZSCO_2022_correspondence_tables.xlsx"

def code(value):
    if value is None:
        return ""
    return str(value).strip().removesuffix(".0")

wb = load_workbook(source, read_only=True, data_only=True)
try:
    ws = wb["Table 2"]
    print("SOURCE: Table 2 - ANZSCO 2022 Australian Update to 2021 Australian Update")
    print("SELECTED 4-DIGIT PREFIXES: 2254, 2341")
    print("C1/C2: 2022 code/title; C3/C5: 2021 code/title")
    print()

    source_code = ""
    source_title = ""
    matches = []

    for row_number, row in enumerate(ws.iter_rows(values_only=True), start=1):
        if row_number < 7:
            continue

        values = list(row[:5]) + [None] * max(0, 5 - len(row[:5]))
        if code(values[0]).isdigit() and len(code(values[0])) == 6:
            source_code = code(values[0])
            source_title = str(values[1] or "").strip()

        target_code = code(values[2])
        if not (source_code.isdigit() and target_code.isdigit()):
            continue

        if source_code[:4] in {"2254", "2341"} or target_code[:4] in {"2254", "2341"}:
            matches.append((
                row_number, source_code, source_title,
                target_code, str(values[4] or "").strip()
            ))

    print(f"MATCHING LINKS: {len(matches)}")
    for row_number, before, before_title, after, after_title in matches[:60]:
        print(f"R{row_number}: 2022 {before} {before_title!r} -> 2021 {after} {after_title!r}")

    if len(matches) > 60:
        print(f"REMAINING LINKS NOT DISPLAYED: {len(matches) - 60}")
finally:
    wb.close()

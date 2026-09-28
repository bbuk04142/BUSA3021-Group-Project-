from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
path = (
    base / "raw_official_spotcheck" /
    "2025_OSD_downloadable_Tables_and_Figures.xlsx"
)

codes = {"7331", "3212", "7211", "3911", "4511"}
names = (
    "truck drivers",
    "motor mechanics",
    "agricultural, forestry and horticultural plant operators",
    "hairdressers",
    "beauty therapists",
)

def compact(row):
    return " | ".join(
        f"C{index}={str(value).replace(chr(10), ' ')[:100]}"
        for index, value in enumerate(row, start=1)
        if value is not None
    )[:750]

workbook = load_workbook(path, read_only=True, data_only=True)
try:
    for worksheet in workbook.worksheets:
        if not worksheet.title.startswith("Table "):
            continue

        first_rows = []
        matches = []
        for row_number, row in enumerate(
            worksheet.iter_rows(values_only=True), start=1
        ):
            if not any(value is not None for value in row):
                continue

            if len(first_rows) < 3:
                first_rows.append((row_number, row))

            text = " | ".join(
                str(value).lower()
                for value in row if value is not None
            )
            exact_code = any(
                str(value).strip().removesuffix(".0") in codes
                for value in row if value is not None
            )
            named = any(name in text for name in names)
            if exact_code or named:
                matches.append((row_number, row))

        print(f"\nSHEET: {worksheet.title} | target rows: {len(matches)}")
        for row_number, row in first_rows:
            print(f"  HEADER R{row_number}: {compact(row)}")
        for row_number, row in matches[:8]:
            print(f"  TARGET R{row_number}: {compact(row)}")
        if len(matches) > 8:
            print(f"  Additional target rows omitted: {len(matches) - 8}")
finally:
    workbook.close()

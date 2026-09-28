from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
official = external / "raw_official_gapfill" / "WPP_1.xlsx"
classmate = (
    external / "raw_classmate_provided"
    / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
)

def display(value, limit=70):
    return repr(str(value)[:limit]) if value is not None else "None"

print("OFFICIAL ABS: NSW W12")
book = load_workbook(official, read_only=True, data_only=True)
try:
    sheet = book["W12"]
    for row_number in (7, 8, 9, 10, 11, 12, 17, 20, 25, 30):
        values = [
            f"C{column}={display(sheet.cell(row_number, column).value)}"
            for column in range(1, 14)
            if sheet.cell(row_number, column).value is not None
        ]
        print(f"  R{row_number}: " + " | ".join(values))
finally:
    book.close()

print("\nCLASSMATE: WPP Raw")
book = load_workbook(classmate, read_only=True, data_only=True)
try:
    sheet = book["WPP Raw"]
    print(f"REPORTED SIZE: rows={sheet.max_row} | columns={sheet.max_column}")

    for row_number, row in enumerate(
        sheet.iter_rows(min_row=1, max_row=9, max_col=18, values_only=True),
        start=1,
    ):
        cells = [
            f"C{column}={display(value)}"
            for column, value in enumerate(row, start=1)
            if value is not None
        ]
        if cells:
            print(f"  HEADER R{row_number}: " + " | ".join(cells))

    print("FIRST FIVE ROWS CONTAINING NSW:")
    found = 0
    for row_number, row in enumerate(
        sheet.iter_rows(min_row=10, max_col=18, values_only=True),
        start=10,
    ):
        if any(
            value is not None
            and str(value).strip().lower() in {"nsw", "new south wales"}
            for value in row[:8]
        ):
            cells = [
                f"C{column}={display(value)}"
                for column, value in enumerate(row, start=1)
                if value is not None
            ]
            print(f"  DATA R{row_number}: " + " | ".join(cells))
            found += 1
            if found == 5:
                break
    print(f"NSW EXAMPLE ROWS FOUND: {found}")
finally:
    book.close()

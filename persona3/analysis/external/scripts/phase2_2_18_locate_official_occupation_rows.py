from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1] / "raw_official_spotcheck"
files = [
    "2025_Unit_Group_Shortage_List_4_digit_ANZSCO.xlsx",
    "2025_OSD_downloadable_Tables_and_Figures.xlsx",
]

targets = {
    "7331": "Truck Drivers",
    "3212": "Motor Mechanics",
    "4511": "Beauty Therapists",
    "3911": "Hairdressers",
    "7211": "Agricultural, Forestry and Horticultural Plant Operators",
    "2254": "Technical Sales Representatives",
}

def normalise(value):
    if value is None:
        return ""
    return str(value).strip().removesuffix(".0")

def display(row):
    return " | ".join(
        f"C{index}={str(value)[:85]}"
        for index, value in enumerate(row, start=1)
        if value is not None
    )[:650]

for filename in files:
    path = base / filename
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        print(f"\nFILE: {filename}")
        print("SHEETS:", " | ".join(workbook.sheetnames))

        for worksheet in workbook.worksheets:
            first_rows = []
            matches = []

            for row_number, row in enumerate(
                worksheet.iter_rows(values_only=True), start=1
            ):
                if not any(value is not None for value in row):
                    continue

                if len(first_rows) < 3:
                    first_rows.append((row_number, row))

                codes_found = [
                    code for code in targets
                    if any(normalise(value) == code for value in row)
                ]
                if codes_found:
                    matches.append((row_number, codes_found, row))

            if not matches:
                continue

            print(f"\nSHEET: {worksheet.title} | matching rows: {len(matches)}")
            print("FIRST NONEMPTY ROWS:")
            for row_number, row in first_rows:
                print(f"  R{row_number}: {display(row)}")

            print("TARGET ROWS:")
            for row_number, codes, row in matches[:18]:
                print(
                    f"  R{row_number} | target={','.join(codes)} | "
                    f"{display(row)}"
                )
            if len(matches) > 18:
                print(f"  Additional matching rows omitted: {len(matches) - 18}")
    finally:
        workbook.close()

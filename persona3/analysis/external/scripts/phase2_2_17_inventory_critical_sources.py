from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1] / "raw_classmate_provided"
files = [
    "Persona3_External_Workforce_Evidence.xlsx",
    "Persona3_Workforce_Gap_Closing_Dataset.xlsx",
]

keywords = (
    "shortage", "osl", "osd", "occupation",
    "projection", "eq08", "eq09", "wpp", "ivi",
)

for filename in files:
    workbook = load_workbook(base / filename, read_only=True, data_only=True)
    try:
        print(f"\nFILE: {filename}")

        for sheet_name in ("Sources", "Availability"):
            if sheet_name not in workbook.sheetnames:
                continue

            worksheet = workbook[sheet_name]
            print(f"\nSHEET: {sheet_name}")

            for row_number, row in enumerate(
                worksheet.iter_rows(values_only=True), start=1
            ):
                values = [
                    str(value).replace("\n", " ").strip()
                    for value in row
                    if value is not None
                ]
                joined = " | ".join(values)
                if not any(word in joined.lower() for word in keywords):
                    continue
                print(f"  R{row_number}: {joined[:850]}")
    finally:
        workbook.close()

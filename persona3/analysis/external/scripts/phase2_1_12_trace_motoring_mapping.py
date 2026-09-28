from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1] / "raw_classmate_provided"
files = [
    "Persona3_External_Workforce_Evidence.xlsx",
    "Persona3_Workforce_Gap_Closing_Dataset.xlsx",
]
target_sheets = {
    "Sources", "Mappings", "Validation", "Limitations",
    "Gap Register", "Audit & Guide",
}
terms = (
    "motoring", "other services", "financial and insurance",
    "occupation by industry", "industry by occupation",
    "eq08", "eq09", "w12", "top occupation", "crosswalk",
)

for filename in files:
    path = base / filename
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        print(f"\nFILE: {filename}")
        print("SHEETS:", " | ".join(workbook.sheetnames))

        for worksheet in workbook.worksheets:
            if worksheet.title not in target_sheets:
                continue

            print(f"\nSHEET: {worksheet.title}")
            matches = 0
            for row_number, row in enumerate(
                worksheet.iter_rows(values_only=True), start=1
            ):
                text = " | ".join(
                    str(value).replace("\n", " ")
                    for value in row if value is not None
                )
                if not any(term in text.lower() for term in terms):
                    continue

                matches += 1
                if matches <= 25:
                    print(f"  ROW {row_number}: {text[:900]}")

            print(f"MATCHING ROWS: {matches}")
            if matches > 25:
                print("Only the first 25 matching rows are displayed.")
    finally:
        workbook.close()

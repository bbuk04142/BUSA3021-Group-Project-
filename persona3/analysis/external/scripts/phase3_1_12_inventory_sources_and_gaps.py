from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
official_dir = external / "raw_official_gapfill"
team_file = (
    external / "raw_classmate_provided"
    / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
)

print("PHASE 3 OFFICIAL FILES")
if official_dir.is_dir():
    for path in sorted(official_dir.iterdir()):
        if path.is_file():
            print(f"  {path.name} | {path.stat().st_size:,} bytes")
else:
    print("  DIRECTORY MISSING")

print("\nPHASE 3 SCRIPTS")
for path in sorted((external / "scripts").glob("phase3_*.py")):
    print(f"  {path.name}")

print("\nPHASE 3 DIAGNOSTIC OUTPUTS")
for path in sorted(
    (external / "outputs" / "diagnostics").glob("phase3_*.txt")
):
    print(f"  {path.name}")

print("\nTEAM GAP REGISTER")
book = load_workbook(team_file, read_only=True, data_only=True)
try:
    sheet = book["Gap Register"]
    for row_number, row in enumerate(
        sheet.iter_rows(min_row=1, values_only=True),
        start=1,
    ):
        if row_number < 4:
            continue

        values = [
            str(value).replace("\n", " ").strip()[:155]
            if value is not None else ""
            for value in row[:6]
        ]
        if not any(values):
            continue

        print(
            f"  R{row_number} | requirement={values[0]} "
            f"| before={values[1]} | team_after={values[2]}"
        )
        print(f"    evidence={values[3]}")
        print(f"    boundary={values[4]}")
finally:
    book.close()

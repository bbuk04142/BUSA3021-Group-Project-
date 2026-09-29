import csv
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
summary_path = external / "outputs/prepared/phase5_4_q2_occupation_summary.csv"
osl_path = (
    external / "raw_official_spotcheck"
    / "2025_Unit_Group_Shortage_List_4_digit_ANZSCO.xlsx"
)

with summary_path.open(encoding="utf-8-sig", newline="") as handle:
    summary = list(csv.DictReader(handle))

workbook = load_workbook(osl_path, read_only=True, data_only=True)
sheet = workbook["2025 Unit group Shortage List"]
official = {}
for excel_row, cells in enumerate(sheet.iter_rows(values_only=True), start=1):
    code = str(cells[0]).strip() if cells[0] is not None else ""
    if not (len(code) == 4 and code.isdigit()):
        continue
    if code in official:
        raise ValueError(f"Duplicate official OSL code: {code}")
    official[code] = {
        "title": str(cells[1]).strip() if cells[1] is not None else "",
        "national": str(cells[2]).strip() if cells[2] is not None else "",
        "excel_row": excel_row,
    }

patterns = Counter()
missing_codes = set()

print(f"Q2 OCCUPATIONS: {len(summary)}")
print(f"OFFICIAL OSL FOUR-DIGIT CODES: {len(official)}")
print("\nOFFICIAL RATING BY MAPPED CODE:")
for row in summary:
    v13 = row["ANZSCO_v13_Unit_Group"]
    mapped = [
        code.strip()
        for code in row["ANZSCO_2022_Unit_Groups"].split(";")
        if code.strip()
    ]
    found = [
        f"{code}:{official[code]['national']}"
        if code in official else f"{code}:NO_OFFICIAL_ROW"
        for code in mapped
    ]
    missing_codes.update(code for code in mapped if code not in official)
    pattern = tuple(sorted({
        official[code]["national"] for code in mapped if code in official
    }))
    patterns[pattern] += 1
    print(
        f"  {v13} | {row['Occupation_Group']} | "
        f"mapped={'; '.join(mapped)} | official={'; '.join(found)} | "
        f"team_flag={row['National_In_Shortage']} | "
        f"crosswalk={row['Crosswalk_Type_Classmate']}/"
        f"{row['Crosswalk_Confidence_Classmate']}"
    )

print("\nRATING PATTERNS:")
for pattern, count in sorted(patterns.items()):
    print(f"  {pattern}: {count}")
print(f"MAPPED CODES WITHOUT OFFICIAL OSL ROW: {sorted(missing_codes)}")

workbook.close()

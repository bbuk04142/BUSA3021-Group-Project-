import csv
from collections import Counter
from datetime import datetime
from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
csv_path = (
    external / "outputs" / "prepared"
    / "phase4_1_ivi_occupation_state.csv"
)
ivi_path = (
    external / "raw_official_gapfill"
    / "internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx"
)
dates = {
    "2025-08": "IVI_3Month_Average_2025_08",
    "2026-07": "IVI_3Month_Average_2026_07",
    "2026-08": "IVI_3Month_Average_2026_08",
}
regions = {"AUST", "NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}

with csv_path.open(newline="", encoding="utf-8-sig") as source:
    prepared = list(csv.DictReader(source))
selected_codes = {row["ANZSCO_v13_Unit_Group"] for row in prepared}

book = load_workbook(ivi_path, read_only=True, data_only=True)
try:
    sheet = book["4 digit 3 month average"]
    iterator = sheet.iter_rows(values_only=True)
    header = next(iterator)
    date_cols = {
        value.strftime("%Y-%m"): index
        for index, value in enumerate(header)
        if isinstance(value, datetime)
    }

    official = {}
    for excel_row, row in enumerate(iterator, start=2):
        code = str(row[0]).strip() if row[0] is not None else ""
        region = str(row[2]).strip()
        if code in selected_codes and region in regions:
            key = (code, region)
            if key in official:
                raise ValueError(f"Duplicate official code-region row: {key}")
            official[key] = (excel_row, row)
finally:
    book.close()

issues = []
seen = set()
matched = 0
checked_values = 0

for row in prepared:
    code = row["ANZSCO_v13_Unit_Group"].strip()
    region = row["Region"].strip()
    key = (code, region)

    if key in seen:
        issues.append(f"Duplicate CSV key: {key}")
    seen.add(key)

    if region not in regions:
        issues.append(f"Unexpected region: {key}")
        continue

    reference = official.get(key)
    if reference is None:
        if row["IVI_Match_Status"] != "NO_IVI_CODE":
            issues.append(f"Missing official row not flagged: {key}")
        if row["Source_Excel_Row"]:
            issues.append(f"Missing official row has source row: {key}")
        if any(row[field] != "" for field in dates.values()):
            issues.append(f"Missing official row has numeric value: {key}")
        continue

    matched += 1
    source_row_number, values = reference

    if row["IVI_Match_Status"] != "MATCHED":
        issues.append(f"Official row marked unmatched: {key}")
    if row["Source_Excel_Row"] != str(source_row_number):
        issues.append(f"Source row mismatch: {key}")
    if row["IVI_Occupation_Title"] != str(values[1]).strip():
        issues.append(f"IVI title mismatch: {key}")

    expected_title_status = (
        "MATCH"
        if row["Occupation_v13_Classmate"] == row["IVI_Occupation_Title"]
        else "TITLE_DIFFERENCE"
    )
    if row["Title_Match_Status"] != expected_title_status:
        issues.append(f"Title status mismatch: {key}")

    for date, field in dates.items():
        original = values[date_cols[date]]
        try:
            prepared_value = float(row[field])
        except (TypeError, ValueError):
            issues.append(f"Missing or nonnumeric CSV value: {key}, {date}")
            continue

        checked_values += 1
        if abs(prepared_value - original) > 1e-8:
            issues.append(
                f"Value mismatch: {key}, {date}, "
                f"CSV={prepared_value}, official={original}"
            )

expected_keys = {
    (code, region)
    for code in {row["ANZSCO_v13_Unit_Group"] for row in prepared}
    for region in regions
}
if seen != expected_keys:
    issues.append(
        f"Key coverage differs: expected={len(expected_keys)}, "
        f"observed={len(seen)}"
    )

print(f"CSV ROWS: {len(prepared)}")
print(f"UNIQUE CODE-REGION KEYS: {len(seen)}")
print(f"MATCHED OFFICIAL ROWS: {matched}")
print(f"NUMERIC VALUES COMPARED: {checked_values}")
print("MATCH STATUS: " + str(dict(Counter(
    row["IVI_Match_Status"] for row in prepared
))))
print(f"ISSUES: {len(issues)}")
for issue in issues[:25]:
    print(f"  {issue}")
if len(issues) > 25:
    print(f"  ... {len(issues) - 25} further issues")

import csv
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
prepared = external / "outputs/prepared"
source_path = prepared / "phase5_4_q2_occupation_summary.csv"
review_path = prepared / "phase5_5_q2_official_rating_review.csv"
osl_path = (
    external / "raw_official_spotcheck"
    / "2025_Unit_Group_Shortage_List_4_digit_ANZSCO.xlsx"
)

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)

source_columns, source = read_csv(source_path)
review_columns, review = read_csv(review_path)
issues = []

workbook = load_workbook(osl_path, read_only=True, data_only=True)
sheet = workbook["2025 Unit group Shortage List"]
official = {}
for excel_row, cells in enumerate(sheet.iter_rows(values_only=True), start=1):
    code = str(cells[0]).strip() if cells[0] is not None else ""
    if len(code) == 4 and code.isdigit():
        if code in official:
            issues.append(f"Duplicate official code: {code}")
        official[code] = (
            str(cells[2]).strip() if cells[2] is not None else "",
            excel_row,
        )
workbook.close()

source_by_code = {r["ANZSCO_v13_Unit_Group"]: r for r in source}
review_by_code = {r["ANZSCO_v13_Unit_Group"]: r for r in review}
if len(source_by_code) != len(source) or len(review_by_code) != len(review):
    issues.append("Duplicate v1.3 occupation code")
if set(source_by_code) != set(review_by_code):
    issues.append("Source and review occupation sets differ")
if review_columns[:len(source_columns)] != source_columns:
    issues.append("Original columns or their order changed")

original_cells_checked = 0
official_links_checked = 0
statuses = Counter()

for code, row in review_by_code.items():
    original = source_by_code.get(code)
    if original is None:
        continue

    for column in source_columns:
        original_cells_checked += 1
        if row[column] != original[column]:
            issues.append(f"Original value changed: {code} | {column}")

    mapped = [
        item.strip()
        for item in original["ANZSCO_2022_Unit_Groups"].split(";")
        if item.strip()
    ]
    expected_ratings = "; ".join(
        f"{item}:{official[item][0]}" if item in official
        else f"{item}:NO_OFFICIAL_ROW"
        for item in mapped
    )
    expected_rows = "; ".join(
        f"{item}:R{official[item][1]}"
        for item in mapped if item in official
    )
    if row["Official_OSL_National_Ratings_By_2022_Code"] != expected_ratings:
        issues.append(f"Official rating mapping differs: {code}")
    if row["Official_OSL_Source_Rows"] != expected_rows:
        issues.append(f"Official source rows differ: {code}")
    official_links_checked += len(mapped)

    found = [item for item in mapped if item in official]
    missing = [item for item in mapped if item not in official]
    ratings = {official[item][0] for item in found}
    if missing and found:
        expected_status = "PARTIAL_OFFICIAL_COVERAGE"
    elif missing:
        expected_status = "NO_OFFICIAL_ROW"
    elif ratings == {"NS", "S"}:
        expected_status = "MIXED_MAPPED_RATINGS_HOLD"
    elif ratings == {"R"}:
        expected_status = "REGIONAL_SHORTAGE_R"
    elif ratings == {"S"}:
        expected_status = "OFFICIAL_SHORTAGE_S"
    elif ratings == {"NS"}:
        expected_status = "OFFICIAL_NO_SHORTAGE_NS"
    else:
        issues.append(f"Unresolved official rating pattern: {code} | {ratings}")
        continue

    if row["Shortage_Interpretation_Status"] != expected_status:
        issues.append(f"Interpretation status differs: {code}")
    if not row["Shortage_Final_Use_Note"]:
        issues.append(f"Missing interpretation note: {code}")
    if not row["Official_OSL_Source_URL"].startswith("https://www.jobsandskills.gov.au/"):
        issues.append(f"Invalid JSA source URL: {code}")
    statuses[row["Shortage_Interpretation_Status"]] += 1

print(f"SOURCE ROWS: {len(source)}")
print(f"REVIEW ROWS: {len(review)}")
print(f"UNIQUE REVIEW OCCUPATIONS: {len(review_by_code)}")
print(f"ORIGINAL CELLS COMPARED: {original_cells_checked}")
print(f"MAPPED OFFICIAL CODE LINKS CHECKED: {official_links_checked}")
print("STATUS COUNTS:")
print(dict(statuses))
print(f"ISSUES: {len(issues)}")
for issue in issues[:30]:
    print(f"  {issue}")

if issues:
    raise ValueError("Q2 official rating review validation failed")

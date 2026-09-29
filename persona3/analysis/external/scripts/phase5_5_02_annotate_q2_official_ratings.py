import csv
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
source_path = external / "outputs/prepared/phase5_4_q2_occupation_summary.csv"
destination = external / "outputs/prepared/phase5_5_q2_official_rating_review.csv"
osl_path = (
    external / "raw_official_spotcheck"
    / "2025_Unit_Group_Shortage_List_4_digit_ANZSCO.xlsx"
)
osl_url = "https://www.jobsandskills.gov.au/data/occupation-shortage/occupation-shortage-list"

with source_path.open(encoding="utf-8-sig", newline="") as handle:
    reader = csv.DictReader(handle)
    original_columns = reader.fieldnames
    source = list(reader)

workbook = load_workbook(osl_path, read_only=True, data_only=True)
sheet = workbook["2025 Unit group Shortage List"]
official = {}
for excel_row, cells in enumerate(sheet.iter_rows(values_only=True), start=1):
    code = str(cells[0]).strip() if cells[0] is not None else ""
    if len(code) != 4 or not code.isdigit():
        continue
    if code in official:
        raise ValueError(f"Duplicate official OSL code: {code}")
    official[code] = {
        "rating": str(cells[2]).strip() if cells[2] is not None else "",
        "row": excel_row,
    }
workbook.close()

added_columns = [
    "Official_OSL_National_Ratings_By_2022_Code",
    "Official_OSL_Source_Rows",
    "Shortage_Interpretation_Status",
    "Shortage_Final_Use_Note",
    "Official_OSL_Source_URL",
]
result = []

for original in source:
    row = dict(original)
    mapped = [
        code.strip()
        for code in row["ANZSCO_2022_Unit_Groups"].split(";")
        if code.strip()
    ]
    if not mapped or len(mapped) != len(set(mapped)):
        raise ValueError(f"Invalid mapped codes: {row['ANZSCO_v13_Unit_Group']}")

    found = [code for code in mapped if code in official]
    missing = [code for code in mapped if code not in official]
    ratings = {official[code]["rating"] for code in found}

    if missing and found:
        status = "PARTIAL_OFFICIAL_COVERAGE"
        note = (
            "At least one mapped 2022 code has no official OSL row; "
            "do not treat the observed rating as complete classification coverage."
        )
    elif missing:
        status = "NO_OFFICIAL_ROW"
        note = (
            "No mapped 2022 code was found in the official OSL table; "
            "the team Boolean is not independently resolved here."
        )
    elif ratings == {"NS", "S"}:
        status = "MIXED_MAPPED_RATINGS_HOLD"
        note = (
            "Mapped 2022 codes have different national ratings; "
            "do not assign the S rating to the entire v1.3 occupation."
        )
    elif ratings == {"R"}:
        status = "REGIONAL_SHORTAGE_R"
        note = (
            "Official national rating is R for regional shortage; "
            "do not report this as an unrestricted S rating."
        )
    elif ratings == {"S"}:
        status = "OFFICIAL_SHORTAGE_S"
        note = (
            "Official mapped code has national S rating. "
            "Sector relevance remains a broad-industry proxy."
        )
    elif ratings == {"NS"}:
        status = "OFFICIAL_NO_SHORTAGE_NS"
        note = (
            "Official mapped code or codes have national NS rating. "
            "This does not prove absence of local CME recruitment difficulty."
        )
    else:
        raise ValueError(
            f"Unrecognised official rating pattern: "
            f"{row['ANZSCO_v13_Unit_Group']} | {ratings}"
        )

    row["Official_OSL_National_Ratings_By_2022_Code"] = "; ".join(
        f"{code}:{official[code]['rating']}" if code in official
        else f"{code}:NO_OFFICIAL_ROW"
        for code in mapped
    )
    row["Official_OSL_Source_Rows"] = "; ".join(
        f"{code}:R{official[code]['row']}" for code in found
    )
    row["Shortage_Interpretation_Status"] = status
    row["Shortage_Final_Use_Note"] = note
    row["Official_OSL_Source_URL"] = osl_url
    result.append(row)

if len(result) != 39:
    raise ValueError(f"Expected 39 occupations; got {len(result)}")

destination.parent.mkdir(parents=True, exist_ok=True)
with destination.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=original_columns + added_columns)
    writer.writeheader()
    writer.writerows(result)

print(f"OUTPUT: {destination}")
print(f"ROWS: {len(result)}")
print(f"ORIGINAL COLUMNS RETAINED: {len(original_columns)}")
print(f"ADDED COLUMNS: {len(added_columns)}")
print("INTERPRETATION STATUS:")
print(dict(Counter(row["Shortage_Interpretation_Status"] for row in result)))
for code in ("7331", "2254", "7211", "8419", "4518"):
    row = next(r for r in result if r["ANZSCO_v13_Unit_Group"] == code)
    print(
        f"  {code}: {row['Official_OSL_National_Ratings_By_2022_Code']} | "
        f"{row['Shortage_Interpretation_Status']}"
    )
print(f"FILE SIZE: {destination.stat().st_size:,} bytes")

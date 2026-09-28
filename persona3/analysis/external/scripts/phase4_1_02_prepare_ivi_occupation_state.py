import csv
from collections import Counter
from datetime import datetime
from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
ivi_path = (
    external / "raw_official_gapfill"
    / "internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx"
)
team_path = (
    external / "raw_classmate_provided"
    / "Persona3_External_Workforce_Evidence.xlsx"
)
prepared_dir = external / "outputs" / "prepared"
prepared_dir.mkdir(parents=True, exist_ok=True)
csv_path = prepared_dir / "phase4_1_ivi_occupation_state.csv"

source_url = (
    "https://www.jobsandskills.gov.au/sites/default/files/2026-09/"
    "internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx"
)
regions = ("AUST", "NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT")
dates = ("2025-08", "2026-07", "2026-08")

team_book = load_workbook(team_path, read_only=True, data_only=True)
try:
    sheet = team_book["Q2_Occupations"]
    header = next(sheet.iter_rows(min_row=4, max_row=4, values_only=True))
    cols = {name: index for index, name in enumerate(header) if name}
    required = (
        "ANZSCO_v13_Unit_Group", "Occupation_v13",
        "Crosswalk_Type", "Crosswalk_Confidence",
    )
    if any(name not in cols for name in required):
        raise ValueError("Required Q2 columns are missing")

    occupations = {}
    for row in sheet.iter_rows(min_row=5, values_only=True):
        value = row[cols["ANZSCO_v13_Unit_Group"]]
        if value is None:
            continue
        code = str(value).strip()
        if code in occupations:
            raise ValueError(f"Duplicate Q2 code: {code}")
        occupations[code] = {
            "title": str(row[cols["Occupation_v13"]]).strip(),
            "crosswalk_type": row[cols["Crosswalk_Type"]],
            "crosswalk_confidence": row[cols["Crosswalk_Confidence"]],
        }
finally:
    team_book.close()

ivi_book = load_workbook(ivi_path, read_only=True, data_only=True)
try:
    sheet = ivi_book["4 digit 3 month average"]
    iterator = sheet.iter_rows(values_only=True)
    header = next(iterator)
    date_cols = {
        value.strftime("%Y-%m"): index
        for index, value in enumerate(header)
        if isinstance(value, datetime)
    }
    if any(date not in date_cols for date in dates):
        raise ValueError(f"Missing date columns: {dates}")

    source_rows = {}
    for excel_row, row in enumerate(iterator, start=2):
        code = str(row[0]).strip() if row[0] is not None else ""
        region = str(row[2]).strip()
        if code not in occupations or region not in regions:
            continue
        key = (code, region)
        if key in source_rows:
            raise ValueError(f"Duplicate IVI row: {key}")

        values = [row[date_cols[date]] for date in dates]
        if any(
            not isinstance(value, (int, float)) or value < 0
            for value in values
        ):
            raise ValueError(f"Invalid selected IVI value: {key}")

        source_rows[key] = {
            "title": str(row[1]).strip(),
            "values": values,
            "excel_row": excel_row,
        }
finally:
    ivi_book.close()

fieldnames = (
    "ANZSCO_v13_Unit_Group", "Occupation_v13_Classmate",
    "IVI_Occupation_Title", "Region",
    "IVI_3Month_Average_2025_08",
    "IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08",
    "Crosswalk_Type_Classmate",
    "Crosswalk_Confidence_Classmate",
    "IVI_Match_Status", "Title_Match_Status",
    "Source_File", "Source_Sheet", "Source_Excel_Row", "Source_URL",
)
output_rows = []
for code, info in occupations.items():
    for region in regions:
        source = source_rows.get((code, region))
        values = source["values"] if source else (None, None, None)
        output_rows.append({
            "ANZSCO_v13_Unit_Group": code,
            "Occupation_v13_Classmate": info["title"],
            "IVI_Occupation_Title": source["title"] if source else "",
            "Region": region,
            "IVI_3Month_Average_2025_08": values[0],
            "IVI_3Month_Average_2026_07": values[1],
            "IVI_3Month_Average_2026_08": values[2],
            "Crosswalk_Type_Classmate": info["crosswalk_type"],
            "Crosswalk_Confidence_Classmate": info["crosswalk_confidence"],
            "IVI_Match_Status": "MATCHED" if source else "NO_IVI_CODE",
            "Title_Match_Status": (
                "MATCH" if source and source["title"] == info["title"]
                else "TITLE_DIFFERENCE" if source else "NOT_APPLICABLE"
            ),
            "Source_File": ivi_path.name,
            "Source_Sheet": "4 digit 3 month average",
            "Source_Excel_Row": source["excel_row"] if source else "",
            "Source_URL": source_url,
        })

if len(occupations) != 39 or len(output_rows) != 351:
    raise ValueError(
        f"Unexpected output dimensions: "
        f"{len(occupations)} occupations, {len(output_rows)} rows"
    )

with csv_path.open("w", newline="", encoding="utf-8-sig") as target:
    writer = csv.DictWriter(target, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(output_rows)

print(f"OUTPUT: {csv_path}")
print(f"OCCUPATIONS: {len(occupations)}")
print(f"REGIONS: {len(regions)}")
print(f"ROWS: {len(output_rows)}")
print("IVI MATCH STATUS: " + str(dict(Counter(
    row["IVI_Match_Status"] for row in output_rows
))))
print("TITLE STATUS: " + str(dict(Counter(
    row["Title_Match_Status"] for row in output_rows
))))
print("NO_IVI_CODE: " + str(sorted({
    row["ANZSCO_v13_Unit_Group"] for row in output_rows
    if row["IVI_Match_Status"] == "NO_IVI_CODE"
})))
print("TITLE_DIFFERENCE: " + str(sorted({
    row["ANZSCO_v13_Unit_Group"] for row in output_rows
    if row["Title_Match_Status"] == "TITLE_DIFFERENCE"
})))
print(f"FILE SIZE: {csv_path.stat().st_size:,} bytes")

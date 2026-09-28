from collections import Counter, defaultdict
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
regions = {"AUST", "NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}

team_book = load_workbook(team_path, read_only=True, data_only=True)
try:
    sheet = team_book["Q2_Occupations"]
    header = next(sheet.iter_rows(min_row=4, max_row=4, values_only=True))
    columns = {name: index for index, name in enumerate(header) if name}
    code_col = columns["ANZSCO_v13_Unit_Group"]
    title_col = columns["Occupation_v13"]

    occupations = {}
    for row in sheet.iter_rows(min_row=5, values_only=True):
        value = row[code_col]
        if value is not None:
            code = str(value).strip()
            if code in occupations:
                raise ValueError(f"Duplicate classmate occupation code: {code}")
            occupations[code] = str(row[title_col]).strip()
finally:
    team_book.close()

ivi_book = load_workbook(ivi_path, read_only=True, data_only=True)
try:
    sheet = ivi_book["4 digit 3 month average"]
    rows = sheet.iter_rows(values_only=True)
    header = next(rows)

    date_columns = {}
    for index, value in enumerate(header):
        if isinstance(value, datetime):
            date_columns[value.strftime("%Y-%m")] = index

    required_dates = ("2025-08", "2026-07", "2026-08")
    missing_dates = [date for date in required_dates if date not in date_columns]
    if missing_dates:
        raise ValueError(f"Required IVI dates missing: {missing_dates}")

    records = defaultdict(dict)
    duplicates = []
    title_differences = []
    nonnumeric = []
    negative = []

    for row_number, row in enumerate(rows, start=2):
        code = str(row[0]).strip() if row[0] is not None else ""
        if code not in occupations:
            continue

        title = str(row[1]).strip()
        region = str(row[2]).strip()
        if region not in regions:
            continue

        if region in records[code]:
            duplicates.append((code, region, row_number))
            continue

        values = {}
        for date in required_dates:
            value = row[date_columns[date]]
            if not isinstance(value, (int, float)):
                nonnumeric.append((code, region, date, repr(value)))
            elif value < 0:
                negative.append((code, region, date, value))
            values[date] = value

        records[code][region] = values
        if title != occupations[code]:
            title_differences.append(
                (code, occupations[code], title, region)
            )

    missing_codes = sorted(set(occupations) - set(records))
    incomplete = {
        code: sorted(regions - set(region_rows))
        for code, region_rows in records.items()
        if set(region_rows) != regions
    }

    print(f"CLASSMATE OCCUPATIONS: {len(occupations)}")
    print(f"IVI CODES MATCHED: {len(records)}")
    print(f"CODE-REGION ROWS MATCHED: {sum(map(len, records.values()))}")
    print(f"REQUIRED DATE COLUMNS: {', '.join(required_dates)}")
    print(f"MISSING CODES: {missing_codes}")
    print(f"CODES WITH MISSING REGIONS: {incomplete}")
    print(f"DUPLICATE CODE-REGION ROWS: {duplicates}")
    print(f"NONNUMERIC SELECTED VALUES: {len(nonnumeric)}")
    for item in nonnumeric[:10]:
        print(f"  {item}")
    print(f"NEGATIVE SELECTED VALUES: {negative[:10]}")

    unique_titles = {
        (code, classmate_title, ivi_title)
        for code, classmate_title, ivi_title, _ in title_differences
    }
    print(f"TITLE DIFFERENCES BY CODE: {len(unique_titles)}")
    for code, classmate_title, ivi_title in sorted(unique_titles):
        print(f"  {code}: classmate={classmate_title!r}; IVI={ivi_title!r}")

    print("SELECTED EXAMPLES: AUSTRALIA VALUES")
    for code in ("7331", "3212", "2254", "7211"):
        print(f"  {code}: {records.get(code, {}).get('AUST')}")
finally:
    ivi_book.close()

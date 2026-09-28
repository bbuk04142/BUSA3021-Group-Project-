import sys
sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace")

from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
ivi_path = external / "raw_official_gapfill" / (
    "internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx"
)
osl_path = external / "raw_official_spotcheck" / (
    "2025_Unit_Group_Shortage_List_4_digit_ANZSCO.xlsx"
)
abs_path = external / "raw_official_spotcheck" / "ANZSCO_2021_correspondence.xlsx"
team_path = external / "raw_classmate_provided" / (
    "Persona3_External_Workforce_Evidence.xlsx"
)

def code(value):
    return str(value).strip().removesuffix(".0") if value is not None else ""

print("CLASSMATE Q2")
wb = load_workbook(team_path, read_only=True, data_only=True)
try:
    ws = wb["Q2_Occupations"]
    rows = ws.iter_rows(values_only=True)
    for row in rows:
        if "ANZSCO_v13_Unit_Group" in row:
            headers = row
            break
    else:
        raise ValueError("Q2 header not found")

    for row in rows:
        record = dict(zip(headers, row))
        if code(record.get("ANZSCO_v13_Unit_Group")) in {"1311", "4518"}:
            for field in (
                "ANZSCO_v13_Unit_Group", "Occupation_v13",
                "National_In_Shortage", "National_Ratings",
                "Crosswalk_Type", "Crosswalk_Confidence", "Evidence_Status"
            ):
                print(f"  {field}={record.get(field)!r}")
finally:
    wb.close()

print("\nIVI: AUSTRALIA ROWS WITH PREFIX 131 OR 451")
wb = load_workbook(ivi_path, read_only=True, data_only=True)
try:
    ws = wb["4 digit 3 month average"]
    rows = ws.iter_rows(values_only=True)
    headers = next(rows)
    last_index = len(headers) - 1

    for row in rows:
        occupation_code = code(row[0])
        if row[2] == "AUST" and occupation_code.startswith(("131", "451")):
            value = row[last_index] if last_index < len(row) else None
            print(
                f"  code={occupation_code!r} | title={row[1]!r} | "
                f"latest={value!r}"
            )
finally:
    wb.close()

print("\nOFFICIAL 2025 OSL: CODES 1311 AND 4518")
wb = load_workbook(osl_path, read_only=True, data_only=True)
try:
    ws = wb["2025 Unit group Shortage List"]
    found = 0
    for row_number, row in enumerate(ws.iter_rows(values_only=True), start=1):
        if code(row[0]) in {"1311", "4518"}:
            found += 1
            print(
                f"  R{row_number}: code={row[0]!r} | title={row[1]!r} | "
                f"national={row[2]!r}"
            )
    print(f"  matching rows={found}")
finally:
    wb.close()

print("\nABS 2021 TO VERSION 1.3: SIX-DIGIT PREFIXES 1311 AND 4518")
wb = load_workbook(abs_path, read_only=True, data_only=True)
try:
    ws = wb["Table 2"]
    previous_code = ""
    previous_title = ""
    matches = []

    for row_number, row in enumerate(ws.iter_rows(values_only=True), start=1):
        if row_number < 7:
            continue

        values = list(row[:5])
        values.extend([None] * (5 - len(values)))

        if len(code(values[0])) == 6 and code(values[0]).isdigit():
            previous_code = code(values[0])
            previous_title = str(values[1] or "").strip()

        target_code = code(values[2])
        if not target_code.isdigit():
            continue

        if previous_code.startswith(("1311", "4518")) or target_code.startswith(("1311", "4518")):
            matches.append(
                (row_number, previous_code, previous_title,
                 target_code, str(values[4] or "").strip(), values[3])
            )

    print(f"  related mapping rows={len(matches)}")
    for row_number, before, before_title, after, after_title, flag in matches[:30]:
        print(
            f"  R{row_number}: 2021 {before} {before_title!r} -> "
            f"v1.3 {after} {after_title!r} | flag={flag!r}"
        )
finally:
    wb.close()

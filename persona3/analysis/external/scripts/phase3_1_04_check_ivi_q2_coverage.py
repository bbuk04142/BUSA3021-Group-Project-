import sys
sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace")

from collections import Counter, defaultdict
from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
ivi_path = external / "raw_official_gapfill" / (
    "internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx"
)
team_path = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"

states = {"NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}

def as_code(value):
    return str(value).strip().removesuffix(".0") if value is not None else ""

def normalise_title(value):
    return " ".join(str(value or "").casefold().split())

team = {}
wb = load_workbook(team_path, read_only=True, data_only=True)
try:
    ws = wb["Q2_Occupations"]
    rows = ws.iter_rows(values_only=True)
    for row in rows:
        if "ANZSCO_v13_Unit_Group" in row:
            headers = row
            break
    else:
        raise ValueError("Q2 occupation header was not found")

    for row in rows:
        record = dict(zip(headers, row))
        code = as_code(record.get("ANZSCO_v13_Unit_Group"))
        if len(code) == 4 and code.isdigit():
            team[code] = str(record.get("Occupation_v13") or "").strip()
finally:
    wb.close()

ivi = defaultdict(dict)
duplicates = []
latest_date = None
wb = load_workbook(ivi_path, read_only=True, data_only=True)
try:
    ws = wb["4 digit 3 month average"]
    rows = ws.iter_rows(values_only=True)
    headers = next(rows)
    latest_index = len(headers) - 1
    latest_date = headers[latest_index]

    for row in rows:
        code = as_code(row[0])
        if code not in team:
            continue
        state = str(row[2]).strip() if row[2] is not None else ""
        if state in ivi[code]:
            duplicates.append((code, state))
        ivi[code][state] = (
            str(row[1] or "").strip(),
            row[latest_index] if latest_index < len(row) else None,
        )
finally:
    wb.close()

status = Counter()
examples = defaultdict(list)

for code, team_title in sorted(team.items()):
    records = ivi.get(code, {})
    if not records:
        status["NO_IVI_CODE"] += 1
        examples["NO_IVI_CODE"].append(code)
        continue

    missing_states = sorted(states - records.keys())
    if missing_states:
        status["MISSING_STATE_ROW"] += 1
        examples["MISSING_STATE_ROW"].append(f"{code}: {','.join(missing_states)}")

    if "AUST" not in records:
        status["MISSING_AUST_ROW"] += 1
        examples["MISSING_AUST_ROW"].append(code)
    else:
        ivi_title = records["AUST"][0]
        if normalise_title(team_title) != normalise_title(ivi_title):
            status["TITLE_DIFFERENCE"] += 1
            examples["TITLE_DIFFERENCE"].append(
                f"{code}: team={team_title!r}; IVI={ivi_title!r}"
            )

    unavailable = [
        state for state, (_, value) in records.items()
        if value is None or str(value).strip() in {"", "."}
    ]
    if unavailable:
        status["LATEST_VALUE_UNAVAILABLE"] += 1
        examples["LATEST_VALUE_UNAVAILABLE"].append(
            f"{code}: {','.join(sorted(unavailable))}"
        )

print(f"TEAM Q2 OCCUPATIONS: {len(team)}")
print(f"IVI LATEST COLUMN: {latest_date}")
print(f"MATCHED OCCUPATION CODES: {sum(code in ivi for code in team)}")
print(f"DUPLICATE CODE-STATE ROWS: {len(duplicates)}")

for label in (
    "NO_IVI_CODE", "MISSING_STATE_ROW", "MISSING_AUST_ROW",
    "TITLE_DIFFERENCE", "LATEST_VALUE_UNAVAILABLE"
):
    print(f"{label}: {status[label]}")
    for example in examples[label][:10]:
        print(f"  {example}")

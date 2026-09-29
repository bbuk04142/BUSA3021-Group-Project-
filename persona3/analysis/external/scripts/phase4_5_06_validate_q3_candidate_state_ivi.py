import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
team_path = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
ivi_path = external / "outputs" / "prepared" / "phase4_1_ivi_occupation_state.csv"
prepared_path = external / "outputs" / "prepared" / "phase4_5_q3_candidate_state_ivi.csv"

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)

def read_team(path):
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = wb["Q3 Candidate State"].iter_rows(values_only=True)
        for values in rows:
            if "ANZSCO_v13_Unit_Group" in values:
                headers = [str(v).strip() for v in values if v is not None]
                return headers, [
                    dict(zip(headers, row))
                    for row in rows
                    if any(v is not None for v in row)
                ]
        raise ValueError("Q3 header not found")
    finally:
        wb.close()

def equivalent(left, right):
    a = "" if left is None else str(left).strip()
    b = "" if right is None else str(right).strip()
    if a == b:
        return True
    if a.lower() == b.lower() and a.lower() in {"true", "false"}:
        return True
    try:
        return abs(Decimal(a) - Decimal(b)) <= Decimal("0.0000000001")
    except InvalidOperation:
        return False

team_headers, team_rows = read_team(team_path)
ivi_headers, ivi_rows = read_csv(ivi_path)
prepared_headers, prepared_rows = read_csv(prepared_path)

key = lambda r, region: (str(r["ANZSCO_v13_Unit_Group"]).strip(), str(r[region]).strip())
team = {key(r, "State"): r for r in team_rows}
ivi = {key(r, "Region"): r for r in ivi_rows if r["Region"] != "AUST"}
prepared = {key(r, "State"): r for r in prepared_rows}

ivi_fields = [
    "IVI_Occupation_Title",
    "IVI_3Month_Average_2025_08",
    "IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08",
    "IVI_Match_Status",
    "Title_Match_Status",
    "Source_File",
    "Source_Sheet",
    "Source_Excel_Row",
    "Source_URL",
]

issues = []
if len(team) != len(team_rows):
    issues.append("Duplicate team Q3 keys")
if len(prepared) != len(prepared_rows):
    issues.append("Duplicate prepared keys")
if set(prepared) != set(team):
    issues.append(f"Prepared/team key difference: {set(prepared) ^ set(team)}")
if len(prepared_headers) != len(set(prepared_headers)):
    issues.append("Duplicate prepared column names")

team_cells_checked = 0
ivi_cells_checked = 0
for row_key, source in team.items():
    output = prepared.get(row_key)
    iv = ivi.get(row_key)
    if output is None or iv is None:
        issues.append(f"Missing join row: {row_key}")
        continue

    for field in team_headers:
        team_cells_checked += 1
        if not equivalent(source.get(field), output.get(field)):
            issues.append(f"Q3 value mismatch: {row_key} / {field}")

    for field in ivi_fields:
        ivi_cells_checked += 1
        output_field = "IVI_" + field
        if not equivalent(iv.get(field), output.get(output_field)):
            issues.append(f"IVI value mismatch: {row_key} / {field}")

    boundary = output.get("IVI_Interpretation_Boundary", "")
    if "not CME-specific vacancy demand" not in boundary or "or a continuous shortage-severity score" not in boundary:
        issues.append(f"IVI boundary missing: {row_key}")

print(f"TEAM Q3 ROWS: {len(team_rows)}")
print(f"PREPARED ROWS: {len(prepared_rows)}")
print(f"UNIQUE PREPARED KEYS: {len(prepared)}")
print(f"TEAM Q3 COLUMNS COMPARED: {len(team_headers)}")
print(f"TEAM Q3 CELLS COMPARED: {team_cells_checked}")
print(f"IVI COLUMNS COMPARED: {len(ivi_fields)}")
print(f"IVI CELLS COMPARED: {ivi_cells_checked}")
print(
    "PREPARED IVI STATUS: "
    + repr(dict(Counter(row["IVI_IVI_Match_Status"] for row in prepared_rows)))
)
print(f"ISSUES: {len(issues)}")
for issue in issues[:20]:
    print("  " + issue)

if issues:
    raise ValueError("Prepared Q3 candidate-state validation failed")

import csv
from collections import Counter
from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
team_file = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
ivi_file = external / "outputs" / "prepared" / "phase4_1_ivi_occupation_state.csv"
destination = external / "outputs" / "prepared" / "phase4_5_q3_candidate_state_ivi.csv"

def read_q3(path):
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = wb["Q3 Candidate State"].iter_rows(values_only=True)
        for values in rows:
            if "ANZSCO_v13_Unit_Group" in values:
                headers = [str(v).strip() if v is not None else "" for v in values]
                headers = [name for name in headers if name]
                data = [
                    dict(zip(headers, row))
                    for row in rows
                    if any(v is not None for v in row)
                ]
                return headers, data
        raise ValueError("Q3 Candidate State header not found")
    finally:
        wb.close()

q3_headers, q3_rows = read_q3(team_file)
with ivi_file.open("r", encoding="utf-8-sig", newline="") as handle:
    ivi_rows = list(csv.DictReader(handle))

ivi_by_key = {}
for row in ivi_rows:
    if row["Region"] == "AUST":
        continue
    key = (row["ANZSCO_v13_Unit_Group"].strip(), row["Region"].strip())
    if key in ivi_by_key:
        raise ValueError(f"Duplicate IVI key: {key}")
    ivi_by_key[key] = row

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
extra_fields = ["IVI_" + field for field in ivi_fields]
boundary_field = "IVI_Interpretation_Boundary"
boundary = (
    "JSA IVI is a three-month moving average of online job advertisements "
    "at occupation-by-state level across all employers; it is not CME-specific "
    "vacancy demand or a continuous shortage-severity score."
)

prepared = []
seen = set()
for row in q3_rows:
    key = (str(row["ANZSCO_v13_Unit_Group"]).strip(), str(row["State"]).strip())
    if key in seen:
        raise ValueError(f"Duplicate Q3 key: {key}")
    seen.add(key)
    source = ivi_by_key.get(key)
    if source is None:
        raise ValueError(f"Missing IVI key: {key}")

    out = dict(row)
    for field in ivi_fields:
        out["IVI_" + field] = source.get(field, "")
    out[boundary_field] = boundary
    prepared.append(out)

destination.parent.mkdir(parents=True, exist_ok=True)
with destination.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(
        handle,
        fieldnames=q3_headers + extra_fields + [boundary_field],
        extrasaction="raise",
    )
    writer.writeheader()
    writer.writerows(prepared)

print(f"OUTPUT: {destination}")
print(f"ROWS: {len(prepared)}")
print(f"UNIQUE OCCUPATION-STATE KEYS: {len(seen)}")
print(f"OCCUPATIONS: {len({key[0] for key in seen})}")
print(f"STATES: {len({key[1] for key in seen})}")
print(f"COLUMNS: {len(q3_headers) + len(extra_fields) + 1}")
print("CANDIDATE TIERS: " + repr(dict(Counter(str(r["Candidate_Tier"]) for r in prepared))))
print("IVI MATCH STATUS: " + repr(dict(Counter(r["IVI_IVI_Match_Status"] for r in prepared))))
print(f"FILE SIZE: {destination.stat().st_size:,} bytes")

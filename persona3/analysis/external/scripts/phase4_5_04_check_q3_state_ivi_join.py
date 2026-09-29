import csv
from collections import Counter
from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
workbook_path = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
ivi_path = external / "outputs" / "prepared" / "phase4_1_ivi_occupation_state.csv"
q2_path = external / "outputs" / "prepared" / "phase4_2_q2_occupation_state_ivi.csv"

def read_excel_table(path, sheet_name):
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = wb[sheet_name].iter_rows(values_only=True)
        for values in rows:
            if "ANZSCO_v13_Unit_Group" in values:
                headers = [str(v).strip() if v is not None else "" for v in values]
                return [
                    dict(zip(headers, row))
                    for row in rows
                    if any(v is not None for v in row)
                ]
        raise ValueError(f"Header not found: {sheet_name}")
    finally:
        wb.close()

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

def key(code, state):
    return str(code).strip(), str(state).strip()

q3 = read_excel_table(workbook_path, "Q3 Candidate State")
ivi = read_csv(ivi_path)
q2 = read_csv(q2_path)

q3_keys = [key(r["ANZSCO_v13_Unit_Group"], r["State"]) for r in q3]
ivi_states = [r for r in ivi if r["Region"] != "AUST"]
ivi_keys = [key(r["ANZSCO_v13_Unit_Group"], r["Region"]) for r in ivi_states]
q2_keys = [key(r["ANZSCO_v13_Unit_Group"], r["State"]) for r in q2]

for name, keys in [("Q3", q3_keys), ("IVI state", ivi_keys), ("Q2 state", q2_keys)]:
    duplicates = sorted(k for k, count in Counter(keys).items() if count > 1)
    print(f"{name.upper()}: rows={len(keys)} | unique_keys={len(set(keys))} | duplicate_keys={duplicates[:10]}")

ivi_by_key = {key(r["ANZSCO_v13_Unit_Group"], r["Region"]): r for r in ivi_states}
q2_by_key = {key(r["ANZSCO_v13_Unit_Group"], r["State"]): r for r in q2}

missing_ivi_key = []
missing_q2_key = []
ivi_status = Counter()
field_mismatches = []
matched_values = 0

for r in q3:
    current_key = key(r["ANZSCO_v13_Unit_Group"], r["State"])
    iv = ivi_by_key.get(current_key)
    q = q2_by_key.get(current_key)
    if iv is None:
        missing_ivi_key.append(current_key)
        continue
    if q is None:
        missing_q2_key.append(current_key)
        continue

    ivi_status[iv["IVI_Match_Status"]] += 1
    if iv["IVI_Match_Status"] == "MATCHED":
        matched_values += 1

    for q3_field, q2_field in [
        ("State_In_Shortage", "State_In_Shortage"),
        ("Jurisdictions_In_Shortage", "Jurisdictions_In_Shortage"),
        ("Drivers", "Drivers"),
        ("Growth_2025_2035", "Growth_2025_2035"),
        ("CME_Sector_Count", "CME_Sector_Count"),
        ("CME_Sectors", "CME_Sectors"),
    ]:
        a = r.get(q3_field)
        b = q.get(q2_field)
        if a is None and (b is None or b == ""):
            continue
        if str(a).strip() != str(b).strip():
            if q3_field == "Growth_2025_2035":
                try:
                    if abs(float(a) - float(b)) < 1e-10:
                        continue
                except (TypeError, ValueError):
                    pass
            if q3_field in {"State_In_Shortage", "Jurisdictions_In_Shortage", "CME_Sector_Count"}:
                if str(a).lower() == str(b).lower():
                    continue
            field_mismatches.append((current_key, q3_field, a, b))

print(f"\nQ3 KEYS WITHOUT IVI STATE ROW: {missing_ivi_key}")
print(f"Q3 KEYS WITHOUT Q2 STATE ROW: {missing_q2_key}")
print(f"Q3 IVI STATUS: {dict(ivi_status)}")
print(f"Q3 ROWS WITH AVAILABLE AUGUST 2026 IVI: {matched_values}")
print(f"Q3/Q2 COMPARED-FIELD MISMATCHES: {len(field_mismatches)}")
for mismatch in field_mismatches[:12]:
    print("  " + repr(mismatch))

print("\nTRUCK DRIVER STATE IVI: 2026-08 THREE-MONTH MOVING AVERAGE")
for r in q3:
    current_key = key(r["ANZSCO_v13_Unit_Group"], r["State"])
    if current_key[0] == "7331":
        iv = ivi_by_key[current_key]
        print(
            f"  {current_key[1]} | Q3_state_shortage={r.get('State_In_Shortage')} "
            f"| IVI_2026_08={iv.get('IVI_3Month_Average_2026_08')} "
            f"| IVI_status={iv.get('IVI_Match_Status')}"
        )

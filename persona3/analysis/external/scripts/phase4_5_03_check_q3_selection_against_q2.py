from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
path = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"

def read_sheet(workbook, name):
    rows = workbook[name].iter_rows(values_only=True)
    for row in rows:
        if "ANZSCO_v13_Unit_Group" in row:
            headers = [str(value).strip() if value is not None else "" for value in row]
            return [
                dict(zip(headers, values))
                for values in rows
                if any(value is not None for value in values)
            ]
    raise ValueError(f"Header missing: {name}")

wb = load_workbook(path, read_only=True, data_only=True)
try:
    q2 = read_sheet(wb, "Q2_Occupations")
    q3 = read_sheet(wb, "Q3_Initiatives")
finally:
    wb.close()

q2_by_code = {str(row["ANZSCO_v13_Unit_Group"]): row for row in q2}
q3_by_code = {str(row["ANZSCO_v13_Unit_Group"]): row for row in q3}

print(f"Q2 ROWS: {len(q2)} | UNIQUE CODES: {len(q2_by_code)}")
print(f"Q3 ROWS: {len(q3)} | UNIQUE CODES: {len(q3_by_code)}")
print(f"Q3 CODES ABSENT FROM Q2: {sorted(set(q3_by_code) - set(q2_by_code))}")

print("\nALL Q2 OCCUPATIONS WITH NATIONAL SHORTAGE OR MULTIPLE CME SECTORS:")
for code, row in q2_by_code.items():
    if row.get("National_In_Shortage") is not True and int(row.get("CME_Sector_Count") or 0) < 2:
        continue

    candidate = q3_by_code.get(code)
    fields = [
        "Occupation_v13", "CME_Sector_Count", "CME_Sectors",
        "National_In_Shortage", "Jurisdictions_In_Shortage",
        "Drivers", "Growth_2025_2035"
    ]
    differences = [
        name for name in fields
        if candidate is not None and row.get(name) != candidate.get(name)
    ]
    print(
        f"  {code} | {row.get('Occupation_v13')} "
        f"| sectors={row.get('CME_Sector_Count')} "
        f"| national={row.get('National_In_Shortage')} "
        f"| states={row.get('Jurisdictions_In_Shortage')} "
        f"| driver={row.get('Drivers')!r} "
        f"| Q3_tier={candidate.get('Candidate_Tier') if candidate else 'NOT_INCLUDED'} "
        f"| compared_field_differences={differences}"
    )

print("\nQ3 CANDIDATE TIER COUNTS:")
tiers = {}
for row in q3:
    tier = str(row.get("Candidate_Tier"))
    tiers[tier] = tiers.get(tier, 0) + 1
for tier, count in sorted(tiers.items()):
    print(f"  {tier}: {count}")

print("\nQ3 ROWS WITH ANY COMPARED FIELD DIFFERENCE:")
for code, candidate in q3_by_code.items():
    source = q2_by_code.get(code)
    if source is None:
        continue
    fields = [
        "Occupation_v13", "CME_Sector_Count", "CME_Sectors",
        "National_In_Shortage", "Jurisdictions_In_Shortage",
        "Drivers", "Growth_2025_2035"
    ]
    differences = [name for name in fields if source.get(name) != candidate.get(name)]
    if differences:
        print(f"  {code}: {differences}")

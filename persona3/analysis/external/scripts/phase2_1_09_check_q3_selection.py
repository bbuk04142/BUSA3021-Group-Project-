from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
path = base / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"
wb = load_workbook(path, read_only=True, data_only=True)

def table(name):
    rows = wb[name].iter_rows(values_only=True)
    for _ in range(3):
        next(rows)
    header = [str(v).strip() if v is not None else "" for v in next(rows)]
    return [dict(zip(header, row)) for row in rows if any(v is not None for v in row)]

try:
    q2 = table("Q2_Occupations")
    q3 = table("Q3_Initiatives")
    q3_codes = {str(r["ANZSCO_v13_Unit_Group"]) for r in q3}

    print(f"Q2 rows: {len(q2)} | Q3 rows: {len(q3)}")
    for r in q2:
        code = str(r["ANZSCO_v13_Unit_Group"])
        if r.get("National_In_Shortage") is True or (r.get("Jurisdictions_In_Shortage") or 0) > 0:
            print(
                f"{code} | {r.get('Occupation_v13')} | "
                f"sectors={r.get('CME_Sector_Count')} | "
                f"national={r.get('National_In_Shortage')} | "
                f"states={r.get('Jurisdictions_In_Shortage')} | "
                f"driver={r.get('Drivers')} | "
                f"growth={r.get('Growth_2025_2035')} | "
                f"in_Q3={code in q3_codes}"
            )
finally:
    wb.close()

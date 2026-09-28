from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
path = base / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"
wb = load_workbook(path, read_only=True, data_only=True)

try:
    rows = wb["Q2_Occupations"].iter_rows(values_only=True)
    for _ in range(3):
        next(rows)
    header = [str(v).strip() if v is not None else "" for v in next(rows)]

    for values in rows:
        if not any(v is not None for v in values):
            continue
        row = dict(zip(header, values))
        if row.get("National_In_Shortage") is not True and (row.get("Jurisdictions_In_Shortage") or 0) == 0:
            continue

        fields = [
            "ANZSCO_v13_Unit_Group", "Occupation_v13",
            "CME_Sector_Count", "CME_Sectors",
            "National_In_Shortage", "Jurisdictions_In_Shortage",
            "Drivers", "Crosswalk_Type", "Crosswalk_Confidence",
            "Evidence_Status"
        ]
        print(" | ".join(f"{key}={row.get(key)}" for key in fields))
finally:
    wb.close()

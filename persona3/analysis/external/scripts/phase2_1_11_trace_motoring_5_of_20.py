from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
path = base / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"

def read_table(workbook, sheet_name):
    worksheet = workbook[sheet_name]
    rows = worksheet.iter_rows(values_only=True)
    for _ in range(3):
        next(rows)
    headers = [str(value).strip() if value is not None else "" for value in next(rows)]
    records = [
        dict(zip(headers, values))
        for values in rows
        if any(value is not None for value in values)
    ]
    return headers, records

workbook = load_workbook(path, read_only=True, data_only=True)
try:
    print("FILE:", path.name)
    print("SHEETS:", " | ".join(workbook.sheetnames))

    for sheet_name in ("Q1_Sector", "Q1_State", "Q2_Occupations"):
        headers, records = read_table(workbook, sheet_name)
        print(f"\nSHEET: {sheet_name} | rows: {len(records)}")
        print("COLUMNS:", " | ".join(headers))

        if sheet_name == "Q1_Sector":
            matches = [
                row for row in records
                if "motoring" in str(row.get("CME_Sector", "")).lower()
            ]
            print(f"MOTORING ROWS: {len(matches)}")
            for row in matches:
                for key in headers:
                    if key:
                        print(f"  {key}: {row.get(key)!r}")

        elif sheet_name == "Q1_State":
            matches = [
                row for row in records
                if "motoring" in str(row.get("CME_Sector", "")).lower()
            ]
            print(f"MOTORING STATE ROWS: {len(matches)}")
            if matches:
                print("FIRST MOTORING STATE ROW:")
                for key in headers:
                    if key:
                        print(f"  {key}: {matches[0].get(key)!r}")

        else:
            matches = [
                row for row in records
                if "motoring" in str(row.get("CME_Sectors", "")).lower()
            ]
            print(f"Q2 OCCUPATIONS LABELLED MOTORING: {len(matches)}")
            for row in matches:
                print(
                    "  code={code!r} | occupation={occupation!r} | "
                    "shortage={shortage!r} | states={states!r} | "
                    "sectors={sectors!r} | status={status!r}".format(
                        code=row.get("ANZSCO_v13_Unit_Group"),
                        occupation=row.get("Occupation_v13"),
                        shortage=row.get("National_In_Shortage"),
                        states=row.get("Jurisdictions_In_Shortage"),
                        sectors=row.get("CME_Sectors"),
                        status=row.get("Evidence_Status"),
                    )
                )
finally:
    workbook.close()

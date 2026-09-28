from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
path = base / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
sheets = ("Q2 Occupation State", "Q3 Candidate State")

def read_table(workbook, sheet_name):
    rows = workbook[sheet_name].iter_rows(values_only=True)
    for _ in range(3):
        next(rows)
    headers = [
        str(value).strip() if value is not None else ""
        for value in next(rows)
    ]
    records = [
        dict(zip(headers, values))
        for values in rows
        if any(value is not None for value in values)
    ]
    return headers, records

workbook = load_workbook(path, read_only=True, data_only=True)
try:
    for sheet_name in sheets:
        headers, records = read_table(workbook, sheet_name)
        matches = [
            row for row in records
            if str(row.get("ANZSCO_v13_Unit_Group")).strip().removesuffix(".0") == "7331"
        ]

        print(f"\nSHEET: {sheet_name} | TRUCK DRIVER ROWS: {len(matches)}")

        relevant = [
            key for key in headers
            if key in {
                "State", "State_In_Shortage",
                "State_All_CME_Organisations",
                "Potentially_Exposed_CME_Organisations_Context",
                "National_Sector_Organisation_Upper_Bound",
                "Reported_Top100_Candidate_Sector_State_Turnover_AUD",
                "Reported_Candidate_Sectors_with_Top100_Turnover",
                "Candidate_Tier",
            }
            or (
                any(word in key.lower() for word in (
                    "employment", "vacanc", "severity", "density", "pressure"
                ))
                and "national" not in key.lower()
            )
        ]
        print("DISPLAYED COLUMNS:", " | ".join(relevant))

        for row in matches:
            parts = [
                f"{key}={row.get(key)!r}"
                for key in relevant
            ]
            print(" | ".join(parts))
finally:
    workbook.close()

from collections import Counter
from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
folder = external / "raw_classmate_provided"
targets = [
    ("Persona3_External_Workforce_Evidence.xlsx", "Q3_Initiatives"),
    ("Persona3_Workforce_Gap_Closing_Dataset.xlsx", "Q3 Candidate State"),
]

def read_table(path, sheet_name):
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb[sheet_name]
        rows = ws.iter_rows(values_only=True)
        for excel_row, values in enumerate(rows, start=1):
            values = tuple(values)
            if "ANZSCO_v13_Unit_Group" in values:
                headers = [str(value).strip() if value is not None else "" for value in values]
                records = []
                for data_row, data_values in enumerate(rows, start=excel_row + 1):
                    if not any(value is not None for value in data_values):
                        continue
                    record = {
                        header: data_values[index] if index < len(data_values) else None
                        for index, header in enumerate(headers)
                        if header
                    }
                    record["_excel_row"] = data_row
                    if record.get("ANZSCO_v13_Unit_Group") is not None:
                        records.append(record)
                return excel_row, headers, records
        raise ValueError(f"Header not found: {path.name} / {sheet_name}")
    finally:
        wb.close()

for filename, sheet in targets:
    path = folder / filename
    if not path.is_file():
        raise FileNotFoundError(path)
    header_row, headers, records = read_table(path, sheet)

    print(f"\nFILE: {filename}")
    print(f"SHEET: {sheet} | header row={header_row} | data rows={len(records)}")
    print("COLUMNS: " + " | ".join(header for header in headers if header))

    keys = [
        (str(r.get("ANZSCO_v13_Unit_Group")), str(r.get("State", "")))
        for r in records
    ]
    print(f"UNIQUE CODE-STATE KEYS: {len(set(keys))}")
    print("ROWS PER CODE: " + repr(dict(sorted(Counter(code for code, _ in keys).items()))))

    if sheet == "Q3_Initiatives":
        print("\nCANDIDATES:")
        selected = [
            "ANZSCO_v13_Unit_Group", "Occupation_v13", "Candidate_Tier",
            "CME_Sector_Count", "CME_Sectors", "National_In_Shortage",
            "Jurisdictions_In_Shortage", "Drivers", "Growth_2025_2035",
            "Potentially_Exposed_CME_Organisations_Context",
            "Suggested_Initiative", "Evidence_Status"
        ]
        for r in records:
            print("  " + " | ".join(f"{name}={r.get(name)!r}" for name in selected if name in r))
    else:
        print("\nSTATE COUNTS: " + repr(dict(sorted(Counter(str(r.get("State")) for r in records).items()))))
        print("CANDIDATE TIERS: " + repr(dict(Counter(str(r.get("Candidate_Tier")) for r in records))))
        print("\nTRUCK DRIVER STATE ROWS:")
        selected = [
            "State", "State_In_Shortage",
            "Mapped_Industry_Major_Group_Employment_2021",
            "State_All_CME_Organisations",
            "Potentially_Exposed_CME_Organisations_Context",
            "Reported_Top100_Candidate_Sector_State_Turnover_AUD",
            "Reported_Candidate_Sectors_with_Top100_Turnover",
            "Candidate_Tier"
        ]
        for r in records:
            if str(r.get("ANZSCO_v13_Unit_Group")) == "7331":
                print("  " + " | ".join(f"{name}={r.get(name)!r}" for name in selected if name in r))

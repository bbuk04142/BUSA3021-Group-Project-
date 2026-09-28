from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
targets = {
    "Persona3_External_Workforce_Evidence.xlsx": [
        "Q1_Sector", "Q2_Occupations", "Q3_Initiatives"
    ],
    "Persona3_Workforce_Gap_Closing_Dataset.xlsx": [
        "Q1 Context", "Q2 State Drivers", "Q3 Candidate State"
    ],
}

for filename, sheets in targets.items():
    wb = load_workbook(base / "raw_classmate_provided" / filename,
                       read_only=True, data_only=True)
    try:
        print(f"\nFILE: {filename}")
        for name in sheets:
            iterator = wb[name].iter_rows(values_only=True)
            for _ in range(3):
                next(iterator)
            header = [str(v).strip() if v is not None else "" for v in next(iterator)]
            rows = [row for row in iterator if any(v is not None for v in row)]

            print(f"\nSHEET: {name} | data rows: {len(rows)}")
            print("COLUMNS:", " | ".join(header))
            for row in rows[:5]:
                print("ROW:", " | ".join(
                    f"{header[i]}={str(value)[:80]}"
                    for i, value in enumerate(row[:len(header)])
                    if value is not None and header[i]
                ))
    finally:
        wb.close()

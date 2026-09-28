from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
path = base / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"

workbook = load_workbook(path, read_only=True, data_only=True)
try:
    worksheet = workbook["Q1 Detail"]
    rows = worksheet.iter_rows(values_only=True)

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

    print(f"FILE: {path.name}")
    print(f"SHEET: Q1 Detail | data rows: {len(records)}")
    print("COLUMNS:", " | ".join(headers))

    matches = [
        row for row in records
        if "motoring" in str(row.get("CME_Sector", "")).lower()
    ]
    print(f"MOTORING ROWS: {len(matches)}")

    for index, row in enumerate(matches, start=1):
        print(f"\nMOTORING ROW {index}")
        for key in headers:
            if key:
                print(f"  {key}: {row.get(key)!r}")

    if not matches:
        print("\nNO CME_Sector MATCH. FIRST TWO DATA ROWS:")
        for index, row in enumerate(records[:2], start=1):
            print(f"ROW {index}")
            for key in headers:
                if key:
                    print(f"  {key}: {row.get(key)!r}")
finally:
    workbook.close()

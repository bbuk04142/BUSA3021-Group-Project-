from collections import Counter
from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]

targets = [
    (
        "Persona3_External_Workforce_Evidence.xlsx",
        "Q1_State",
        ["Coverage", "Top100_Turnover_Note",
         "Evidence_Status", "Employment_Exposure_Note"],
    ),
    (
        "Persona3_Workforce_Gap_Closing_Dataset.xlsx",
        "Q1 Context",
        ["Sector_State_CME_Organisation_Count",
         "Sector_State_CME_Organisation_Count_Status",
         "Evidence_Status", "Interpretation_Boundary"],
    ),
]

for filename, sheet_name, columns in targets:
    path = base / "raw_classmate_provided" / filename
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        iterator = wb[sheet_name].iter_rows(values_only=True)
        for _ in range(3):
            next(iterator)
        header = [str(v).strip() if v is not None else "" for v in next(iterator)]
        rows = [
            dict(zip(header, values))
            for values in iterator
            if any(v is not None for v in values)
        ]

        print(f"\nFILE: {filename} | SHEET: {sheet_name} | ROWS: {len(rows)}")
        for column in columns:
            if column not in header:
                print(f"\n{column}: COLUMN NOT FOUND")
                continue

            counts = Counter(
                str(row[column]).strip() if row[column] is not None else "<BLANK>"
                for row in rows
            )
            print(f"\n{column}: {len(counts)} distinct value(s)")
            for value, count in counts.most_common():
                print(f"  {count:>2} row(s) | {value[:350]}")
    finally:
        wb.close()

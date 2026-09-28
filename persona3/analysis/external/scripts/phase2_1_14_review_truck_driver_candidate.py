from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1] / "raw_classmate_provided"
targets = [
    (
        "Persona3_External_Workforce_Evidence.xlsx",
        "Q2_Occupations",
    ),
    (
        "Persona3_External_Workforce_Evidence.xlsx",
        "Q3_Initiatives",
    ),
    (
        "Persona3_Workforce_Gap_Closing_Dataset.xlsx",
        "Q2 Occupation State",
    ),
    (
        "Persona3_Workforce_Gap_Closing_Dataset.xlsx",
        "Q3 Candidate State",
    ),
]

def read_table(workbook, sheet_name):
    rows = workbook[sheet_name].iter_rows(values_only=True)
    for _ in range(3):
        next(rows)
    headers = [
        str(value).strip() if value is not None else ""
        for value in next(rows)
    ]
    return headers, [
        dict(zip(headers, values))
        for values in rows
        if any(value is not None for value in values)
    ]

for filename, sheet_name in targets:
    path = base / filename
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        headers, records = read_table(workbook, sheet_name)
        code_columns = [
            key for key in headers
            if "ANZSCO" in key.upper() and
            ("CODE" in key.upper() or "GROUP" in key.upper())
        ]

        matches = [
            row for row in records
            if any(
                str(row.get(key)).strip().removesuffix(".0") == "7331"
                for key in code_columns
            )
        ]

        print(f"\nFILE: {filename}")
        print(f"SHEET: {sheet_name} | all rows: {len(records)}")
        print("CODE COLUMNS:", " | ".join(code_columns) or "<NONE>")
        print(f"TRUCK DRIVER ROWS: {len(matches)}")

        if len(matches) == 1:
            for key in headers:
                if key:
                    print(f"  {key}: {matches[0].get(key)!r}")
        elif matches:
            selected = [
                key for key in headers
                if any(term in key.lower() for term in (
                    "state", "jurisdiction", "shortage", "driver",
                    "tier", "candidate", "growth", "sector",
                    "organisation", "evidence", "status",
                ))
            ]
            print("SELECTED COLUMNS:", " | ".join(selected))
            for row in matches:
                parts = [
                    f"{key}={row.get(key)!r}"
                    for key in selected
                    if row.get(key) is not None
                ]
                print("  " + " | ".join(parts)[:500])
    finally:
        workbook.close()

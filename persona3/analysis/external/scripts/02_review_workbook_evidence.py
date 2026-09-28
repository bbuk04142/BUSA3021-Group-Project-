from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
raw = base / "raw_classmate_provided"

target_names = {
    "Sources", "Validation", "Gap Register", "Master Audit",
    "Audit & Guide", "Availability", "Driver_Coverage"
}

for path in sorted(raw.glob("*.xlsx")):
    print(f"\n{'=' * 70}\nFILE: {path.name}")
    wb = load_workbook(path, read_only=True, data_only=False)
    try:
        for ws in wb.worksheets:
            if ws.title not in target_names:
                continue

            print(f"\nSHEET: {ws.title}")
            nonempty_count = 0
            for excel_row, row in enumerate(ws.iter_rows(values_only=True), start=1):
                if not any(value is not None for value in row):
                    continue
                nonempty_count += 1
                if nonempty_count <= 35:
                    parts = []
                    for col, value in enumerate(row[:9], start=1):
                        if value is not None:
                            cleaned = str(value).replace("\n", " ")[:160]
                            parts.append(f"C{col}={cleaned}")
                    print(f"  R{excel_row}: " + " | ".join(parts))
            print(f"NONEMPTY ROWS: {nonempty_count}")
    finally:
        wb.close()

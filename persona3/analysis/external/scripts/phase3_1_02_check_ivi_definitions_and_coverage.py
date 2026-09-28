import sys
sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace")

from collections import Counter
from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
source = external / "raw_official_gapfill" / (
    "internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx"
)

wb = load_workbook(source, read_only=True, data_only=True)
try:
    notes = wb["Notes"]
    print("NOTES: NONEMPTY TEXT IN ROWS 1-52")
    for row_number, row in enumerate(notes.iter_rows(values_only=True), start=1):
        parts = [
            str(value).replace("\n", " ").strip()
            for value in row
            if value is not None and str(value).strip()
        ]
        if parts:
            print(f"  R{row_number}: {' | '.join(parts)[:270]}")

    ws = wb["4 digit 3 month average"]
    rows = ws.iter_rows(values_only=True)
    headers = next(rows)
    dates = [
        (index, value)
        for index, value in enumerate(headers)
        if index >= 3 and value is not None
    ]
    print("\nDATE COLUMNS")
    print(f"  first={dates[0][1]} | last={dates[-1][1]} | count={len(dates)}")
    print("  final_three=" + " | ".join(str(value) for _, value in dates[-3:]))

    selected = {"7331", "3212", "2254", "7211"}
    target_rows = []
    all_states = Counter()

    for row in rows:
        code = str(row[0]).strip().removesuffix(".0") if row[0] is not None else ""
        state = str(row[2]).strip() if row[2] is not None else ""
        all_states[state] += 1
        if code in selected:
            target_rows.append(row)

    print("\nSTATE VALUES ACROSS ALL DATA ROWS")
    for state, count in sorted(all_states.items()):
        print(f"  {state}: {count}")

    print("\nSELECTED OCCUPATIONS: LATEST THREE VALUES")
    print(f"  selected rows={len(target_rows)}")
    for row in target_rows:
        last_values = [
            f"{str(headers[index])[:10]}={row[index]!r}"
            for index, _ in dates[-3:]
        ]
        print(
            f"  code={row[0]} | title={row[1]!r} | state={row[2]} | "
            + " | ".join(last_values)
        )
finally:
    wb.close()

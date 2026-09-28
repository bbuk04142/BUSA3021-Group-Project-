import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
nme_path = base.parent / "NME_internal" / "final_delivery" / "NME_Persona3_Analysis_Master.csv"

def number(value):
    if value is None or str(value).strip() == "":
        return None
    try:
        return Decimal(str(value).replace(",", ""))
    except InvalidOperation:
        return None

with nme_path.open(encoding="utf-8-sig", newline="") as file:
    nme = list(csv.DictReader(file))

def reference(level, state, industry, metric):
    matches = [
        row for row in nme
        if row["Record_Level"] == level
        and row["State"] == state
        and row["Industry"] == industry
        and row["Metric"] == metric
        and row["Scope"] == "NME state overview" if False
    ]
    return matches

# Use level, location and metric; show any multiple matches instead of choosing silently.
def find_values(level, state, industry, metric):
    return [
        (row["Record_ID"], number(row["Value"]), row["Scope"])
        for row in nme
        if row["Record_Level"] == level
        and row["State"] == state
        and row["Industry"] == industry
        and row["Metric"] == metric
    ]

def table_rows(path, sheet_name):
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = wb[sheet_name].iter_rows(values_only=True)
        for _ in range(3):
            next(rows)
        headers = [str(v).strip() if v is not None else "" for v in next(rows)]
        return [
            dict(zip(headers, row))
            for row in rows
            if any(v is not None for v in row)
        ]
    finally:
        wb.close()

checks = [
    (
        "Persona3_External_Workforce_Evidence.xlsx",
        "Q1_State",
        "State",
        [
            ("CME_Organisations", "Total_CME_Organisations"),
            ("Direct_Employment", "Direct_Employment"),
            ("Combined_Turnover_AUD", "Combined_Turnover_AUD"),
        ],
    ),
    (
        "Persona3_Workforce_Gap_Closing_Dataset.xlsx",
        "Q1 Context",
        "Industry",
        [
            ("Sector_National_CME_Organisations", "Total_CME_Organisations"),
            ("Sector_National_Turnover_AUD", "Combined_Turnover_AUD"),
            ("Sector_National_Assets_AUD", "Combined_Assets_AUD"),
        ],
    ),
]

for filename, sheet, level, columns in checks:
    rows = table_rows(base / "raw_classmate_provided" / filename, sheet)
    print(f"\nFILE: {filename} | SHEET: {sheet} | data rows: {len(rows)}")
    print("Columns:", " | ".join(rows[0].keys()) if rows else "(empty)")

    for column, metric in columns:
        results = Counter()
        examples = []
        for row in rows:
            state = str(row.get("State") or "").strip() if level == "State" else ""
            industry = str(row.get("CME_Sector") or "").strip() if level == "Industry" else ""
            actual = number(row.get(column))
            refs = find_values(level, state, industry, metric)
            if actual is None:
                status = "BLANK_OR_NONNUMERIC"
            elif len(refs) != 1:
                status = f"REFERENCE_COUNT_{len(refs)}"
            elif actual == refs[0][1]:
                status = "MATCH"
            else:
                status = "DIFFERENT"
            results[status] += 1
            if len(examples) < 5 or status != "MATCH":
                examples.append(
                    (industry or row.get("CME_Sector"), state, actual, status, refs[:3])
                )

        print(f"\n  {column} vs NME {level} / {metric}: {dict(results)}")
        for item in examples[:15]:
            print(f"    sector={item[0]!r} state={item[1]!r} value={item[2]} status={item[3]} reference={item[4]}")

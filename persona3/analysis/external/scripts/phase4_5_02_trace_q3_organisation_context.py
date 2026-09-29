import csv
from collections import defaultdict
from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
repo = external.parents[2]
q3_file = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"
state_file = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
nme_file = repo / "persona3" / "analysis" / "NME_internal" / "final_delivery" / "NME_Persona3_Analysis_Master.csv"

def records(path, sheet):
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb[sheet]
        iterator = ws.iter_rows(values_only=True)
        for row_number, values in enumerate(iterator, 1):
            if "ANZSCO_v13_Unit_Group" in values:
                headers = [str(v).strip() if v is not None else "" for v in values]
                return [
                    dict(zip(headers, row))
                    for row in iterator
                    if any(v is not None for v in row)
                ]
        raise ValueError(f"Q3 header not found: {path.name}/{sheet}")
    finally:
        wb.close()

def number(value):
    if value is None or str(value).strip() == "":
        return None
    return int(float(str(value).replace(",", "")))

q3 = records(q3_file, "Q3_Initiatives")
states = records(state_file, "Q3 Candidate State")

with nme_file.open("r", encoding="utf-8-sig", newline="") as handle:
    nme = list(csv.DictReader(handle))

print(f"Q3 CANDIDATES: {len(q3)}")
print(f"Q3 STATE ROWS: {len(states)}")
print(f"NME MASTER ROWS: {len(nme)}")
print("NME COLUMNS: " + " | ".join(nme[0].keys()))

for item in q3:
    code = str(item["ANZSCO_v13_Unit_Group"])
    sectors = [s.strip() for s in str(item["CME_Sectors"]).split(";")]
    context = number(item["Potentially_Exposed_CME_Organisations_Context"])
    matched = [
        row for row in nme
        if row.get("Record_Level") == "Industry"
        and row.get("Metric") == "Total_CME_Organisations"
        and row.get("Industry") in sectors
    ]
    by_sector = defaultdict(list)
    for row in matched:
        by_sector[row["Industry"]].append(row)

    print(f"\n{code} | {item['Occupation_v13']} | tier={item['Candidate_Tier']}")
    print(f"  SECTORS: {sectors}")
    print(f"  Q3 CONTEXT: {context}")
    print(f"  Q3 COUNT NOTE: {item.get('Organisation_Count_Note')!r}")
    print(f"  Q3 DECISION BOUNDARY: {item.get('Decision_Boundary')!r}")

    components = []
    for sector in sectors:
        rows = by_sector[sector]
        print(
            f"  NME {sector}: "
            + repr([(r.get("Record_ID"), r.get("Value"), r.get("Period"), r.get("Scope")) for r in rows])
        )
        if len(rows) == 1:
            components.append(number(rows[0]["Value"]))

    if len(components) == len(sectors):
        print(f"  NME NATIONAL SECTOR SUM: {sum(components)}")
        print(f"  MATCHES Q3 CONTEXT: {sum(components) == context}")
    else:
        print("  NME NATIONAL SECTOR SUM: NOT CALCULATED; missing or ambiguous sector record")

    state_rows = [
        row for row in states
        if str(row.get("ANZSCO_v13_Unit_Group")) == code
    ]
    state_contexts = {
        number(row.get("Potentially_Exposed_CME_Organisations_Context"))
        for row in state_rows
    }
    print(f"  STATE ROWS: {len(state_rows)} | REPEATED CONTEXT VALUES: {sorted(state_contexts, key=lambda x: (x is None, x))}")
    print(
        "  STATE INTERPRETATION BOUNDARIES: "
        + repr(sorted({str(row.get("Interpretation_Boundary")) for row in state_rows}))
    )

import csv
import hashlib
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
source = analysis / "outputs/analysis/phase6_09_ivi_change_level_review.csv"
output = analysis / "outputs/analysis/phase6_10_q1_answer_draft.md"

before = hashlib.sha256(source.read_bytes()).hexdigest()
with source.open(encoding="utf-8-sig", newline="") as handle:
    rows = list(csv.DictReader(handle))

lookup = {}
for row in rows:
    key = (row["ANZSCO_v13_Unit_Group"], row["State"])
    if key in lookup:
        raise ValueError(f"Duplicate source key: {key}")
    lookup[key] = row

if len(lookup) != 64:
    raise ValueError("Unexpected review row count")

baseline = "IVI_3Month_Average_2025_08"
latest = "IVI_3Month_Average_2026_08"
absolute = "IVI_YoY_Absolute_Change_2025_08_to_2026_08"
growth = "IVI_YoY_Growth_Fraction_2025_08_to_2026_08"

def table_row(row):
    return (
        f"| {row['State']} | "
        f"{Decimal(row[baseline]):,.2f} | "
        f"{Decimal(row[latest]):,.2f} | "
        f"{Decimal(row[absolute]):+,.2f} | "
        f"{Decimal(row[growth]):+.2%} |"
    )

states = ["NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"]
truck_rows = [lookup[("7331", state)] for state in states]
if any(
    row["Shortage_Interpretation_Status"] != "OFFICIAL_SHORTAGE_S"
    for row in truck_rows
):
    raise ValueError("Unexpected Truck Drivers interpretation")

truck_increases = sum(Decimal(row[growth]) > 0 for row in truck_rows)
truck_decreases = sum(Decimal(row[growth]) < 0 for row in truck_rows)

examples = []
for code in ["7211", "3911"]:
    row = lookup[(code, "NT")]
    examples.append(
        f"- {row['Occupation_v13']} in NT: "
        f"{Decimal(row[baseline]):.2f} to {Decimal(row[latest]):.2f}; "
        f"absolute change {Decimal(row[absolute]):+.2f}; "
        f"year-on-year change {Decimal(row[growth]):+.2%}."
    )

document = """# Q1 — Evidence-based answer draft

Status: DRAFT_PENDING_FINAL_REVIEW.
Question: Which Australian CME sectors and states show workforce pressure?

## Proposed answer

Within the selected broad-industry occupation lists, agribusiness and wholesale
share a confirmed national-shortage occupation: Truck Drivers.
This makes their shared transport workforce a reasonable starting point for
BCCM employer investigation. It does not establish actual CME vacancies
or prove that these sectors have the greatest overall workforce pressure.

The current evidence cannot establish a defensible combined sector-state
CME workforce-pressure ranking. National sector scale, all-sector state scale,
Top 100 turnover, occupation shortage ratings and online advertisements
describe different populations and measures.

## Truck Drivers: state advertisement context

The 2025 official national rating is S.
State advertisement comparisons are a separate measure for August 2025
and August 2026, using three-month moving averages.
These figures cover the wider labour market, not just CME employers.

| State | August 2025 baseline | August 2026 latest | Absolute change | YoY change |
|---|---:|---:|---:|---:|
""" + "\n".join(table_row(row) for row in truck_rows) + f"""

Advertisements increased in {truck_increases} jurisdictions and decreased in
{truck_decreases}. The variation supports state-specific investigation.
It does not identify the jurisdiction with the greatest shortage severity.
Changes in advertisements do not establish changes in shortage status.

## Other sector evidence and limitations

- Agribusiness includes Plant Operators with national rating R: regional shortage.
  Keep this distinct from national S.
- Technical Sales Representatives has mixed mapped ratings and remains on hold.
- Motoring's five national-S linked occupations come from a composite of two broad
  industry lists. The combined count is not a measured Motoring CME shortage rate.
- Financial Services and Health Insurance use the same selected financial-industry
  occupation list. Its ten NS ratings do not rule out local CME recruitment problems.
- The analysis covers five selected CME sectors and selected occupation lists,
  not all CME sectors or every occupation employed in them.

## Why advertisement levels must accompany percentages

""" + "\n".join(examples) + """

These large percentage changes arise from small baseline advertisement levels.
They should not be used as headline evidence of the greatest workforce pressure.
Fractional levels are expected because these are three-month moving averages.

## Proposed BCCM follow-up, subject to Q2 and Q3 analysis

Investigate Truck Driver demand with agribusiness and wholesale CME employers.
Collect employer occupation demand, operating locations, vacancy duration,
recruitment difficulties and turnover before selecting an intervention.
Do not assume training, recruitment or retention is the cause from IVI change.
Regional investigation for Plant Operators should preserve its R classification.

## What the evidence does not establish

- Actual affected CME organisation counts by sector, occupation and state.
- CME-specific vacancy or shortage rates.
- A continuous state shortage-severity ranking.
- Intervention costs, feasibility or expected impact.
- That a fall in advertisements means a shortage has been resolved.

## Power BI presentation requirements

Use the 40-row sector-state comparison for separately labelled CME scale context.
Use occupation-state detail for advertisement levels and changes.
Offer sector, occupation and state filters; keep national and state scopes visible.
Show classification holds and missing evidence explicitly.
Do not add repeated national totals across states or state totals across sectors.
Do not sum repeated occupation-state advertisements across linked sectors.
Show baseline and latest levels alongside percentage change.

## Evidence trail

- `phase6_06_q1_sector_state_comparison.csv`
- `phase6_05_q1_detail_with_ivi_yoy.csv`
- `phase6_09_ivi_change_level_review.csv`
- Delivery Source Index and Data Dictionary in `../final_delivery/`
- IVI calculations independently checked in Phase 6-04.
- Sector-state descriptive counts independently checked in Phase 6-07.
- Phase 6-09 checked source fidelity after correcting its pandas index lookup
  to retain key columns with `set_index(keys, drop=False)`.

Tables display rounded figures; calculation CSVs retain their stored precision.
This draft does not complete Q2, Q3 or dashboard implementation.
"""

output.write_text(document, encoding="utf-8")
if output.read_text(encoding="utf-8") != document:
    raise ValueError("Document write/read mismatch")
if hashlib.sha256(source.read_bytes()).hexdigest() != before:
    raise ValueError("Source file changed")

print(f"OUTPUT: {output}")
print(f"TRUCK DRIVER STATE ROWS PRESENTED: {len(truck_rows)}")
print(f"TRUCK DRIVER INCREASING/DECREASING STATES: {truck_increases}/{truck_decreases}")
print(f"SMALL-BASELINE EXAMPLES PRESENTED: {len(examples)}")
print("SOURCE FILES CHANGED: 0")
print("DOCUMENT WRITE/READ CHECK: PASSED")
print("Q1 STATUS: DRAFT_PENDING_FINAL_REVIEW")
print("Q2/Q3 AND POWER BI IMPLEMENTATION: NOT_COMPLETED")
print("BOUNDARY: Draft interpretation, not a verified CME pressure ranking.")

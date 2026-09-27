from collections import defaultdict
from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
master_path = (
    persona_dir / "WCM" / "analysis_package" / "data"
    / "wcm_persona3_analysis_master.csv"
)

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

if len(rows) != 339:
    raise ValueError(f"Unexpected Master row count: {len(rows)}")

by_activity = defaultdict(list)
for row in rows:
    activity = row["economic_activity_standardised"].strip()
    if not activity:
        raise ValueError("Blank economic activity in Master")
    by_activity[activity].append(row)

print(f"MASTER ORGANISATIONS (UNION OF TWO RANKINGS): {len(rows)}")
print(f"ECONOMIC ACTIVITIES: {len(by_activity)}")
print(
    "\nCounts below describe organisations in WCM ranking datasets, "
    "not sector populations."
)

turnover_total = 0
gdp_total = 0
employee_total = 0

for activity in sorted(by_activity):
    group = by_activity[activity]
    turnover = [
        row for row in group if row["turnover_rank_2023"].strip()
    ]
    gdp = [
        row for row in group if row["gdp_rank_2023"].strip()
    ]
    employees = [
        row for row in turnover if row["employees_2023"].strip()
    ]
    headcount = sum(
        row["employee_measure_type_standardised"].strip() == "Headcount"
        for row in employees
    )
    fte = sum(
        row["employee_measure_type_standardised"].strip() == "FTE"
        for row in employees
    )
    other_measure = len(employees) - headcount - fte

    turnover_total += len(turnover)
    gdp_total += len(gdp)
    employee_total += len(employees)

    print(f"\nACTIVITY: {activity}")
    print(f"  Turnover Top 300 entries: {len(turnover)}")
    print(f"  GDP-per-capita Top 300 entries: {len(gdp)}")
    print(
        f"  Turnover-ranking entries with employee data: "
        f"{len(employees)}/{len(turnover)}"
    )
    print(
        f"  Employee measure types: "
        f"Headcount={headcount}, FTE={fte}, other={other_measure}"
    )
    print(
        "  Australian organisations in union: "
        + str(sum(
            row["country_standardised"].strip() == "Australia"
            for row in group
        ))
    )

if (turnover_total, gdp_total, employee_total) != (300, 300, 154):
    raise ValueError(
        "Ranking or employee coverage does not match Phase 1: "
        f"{turnover_total}, {gdp_total}, {employee_total}"
    )

print("\nCOVERAGE CHECK: PASS")
print("Turnover ranking: 300; GDP-per-capita ranking: 300")
print("Employee values in turnover ranking: 154")
print("No turnover or employee figures were summed.")

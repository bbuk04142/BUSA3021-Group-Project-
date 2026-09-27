from collections import defaultdict
from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
persona_dir = analysis_dir.parents[1]
master_path = (
    persona_dir / "WCM" / "analysis_package" / "data"
    / "wcm_persona3_analysis_master.csv"
)
output_dir = analysis_dir / "outputs"
output_path = output_dir / "phase2_wcm_global_activity_coverage.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    master = list(csv.DictReader(file))

if len(master) != 339:
    raise ValueError(f"Unexpected Master row count: {len(master)}")

groups = defaultdict(list)
for row in master:
    activity = row["economic_activity_standardised"].strip()
    if not activity:
        raise ValueError("Blank economic activity")
    groups[activity].append(row)

fields = [
    "WCM_Economic_Activity",
    "Union_Organisation_Count",
    "Turnover_Top300_Organisation_Count",
    "GDP_Per_Capita_Top300_Organisation_Count",
    "Turnover_Ranking_Employee_Data_Available_Count",
    "Turnover_Ranking_Employee_Headcount_Count",
    "Turnover_Ranking_Employee_FTE_Count",
    "Australian_Organisation_Count_In_Union",
    "Coverage",
    "Source_Dataset",
    "Interpretation_Note",
]

output_rows = []
for activity in sorted(groups):
    group = groups[activity]
    turnover = [row for row in group if row["turnover_rank_2023"].strip()]
    gdp = [row for row in group if row["gdp_rank_2023"].strip()]
    employee = [row for row in turnover if row["employees_2023"].strip()]
    headcount = sum(
        row["employee_measure_type_standardised"].strip() == "Headcount"
        for row in employee
    )
    fte = sum(
        row["employee_measure_type_standardised"].strip() == "FTE"
        for row in employee
    )
    if headcount + fte != len(employee):
        raise ValueError(f"Unknown employee measure type: {activity}")

    output_rows.append({
        "WCM_Economic_Activity": activity,
        "Union_Organisation_Count": len(group),
        "Turnover_Top300_Organisation_Count": len(turnover),
        "GDP_Per_Capita_Top300_Organisation_Count": len(gdp),
        "Turnover_Ranking_Employee_Data_Available_Count": len(employee),
        "Turnover_Ranking_Employee_Headcount_Count": headcount,
        "Turnover_Ranking_Employee_FTE_Count": fte,
        "Australian_Organisation_Count_In_Union": sum(
            row["country_standardised"].strip() == "Australia"
            for row in group
        ),
        "Coverage": "WCM 2025 report; 2023 ranking measures; global ranked organisations",
        "Source_Dataset": str(master_path.relative_to(persona_dir)).replace("\\", "/"),
        "Interpretation_Note": (
            "Counts describe WCM ranking membership and data availability; "
            "not national sector totals or workforce shortages"
        ),
    })

if len(output_rows) != 10:
    raise ValueError(f"Expected 10 activities; found {len(output_rows)}")
if sum(int(row["Union_Organisation_Count"]) for row in output_rows) != 339:
    raise ValueError("Union count does not reconcile to 339")
if sum(int(row["Turnover_Top300_Organisation_Count"]) for row in output_rows) != 300:
    raise ValueError("Turnover ranking count does not reconcile to 300")
if sum(int(row["GDP_Per_Capita_Top300_Organisation_Count"]) for row in output_rows) != 300:
    raise ValueError("GDP ranking count does not reconcile to 300")
if sum(
    int(row["Turnover_Ranking_Employee_Data_Available_Count"])
    for row in output_rows
) != 154:
    raise ValueError("Employee availability count does not reconcile to 154")

output_dir.mkdir(parents=True, exist_ok=True)
with output_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(output_rows)

print("GLOBAL ACTIVITY COVERAGE CHECK: PASS")
print(f"OUTPUT: {output_path}")
print(f"ACTIVITY ROWS: {len(output_rows)}")
print("UNION: 339 | TURNOVER RANKING: 300 | GDP RANKING: 300")
print("TURNOVER-RANKING EMPLOYEE DATA AVAILABLE: 154")
print("AUSTRALIAN ORGANISATIONS IN UNION:", sum(
    int(row["Australian_Organisation_Count_In_Union"])
    for row in output_rows
))
print("No turnover or employee figures were summed.")

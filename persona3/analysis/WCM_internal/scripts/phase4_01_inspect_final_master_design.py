from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
examples_path = analysis_dir / "outputs" / "phase2_wcm_australian_examples.csv"
coverage_path = (
    analysis_dir / "outputs" / "phase2_wcm_global_activity_coverage.csv"
)

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return reader.fieldnames, list(reader)

example_columns, examples = read_csv(examples_path)
coverage_columns, coverage = read_csv(coverage_path)

if len(examples) != 3 or len(coverage) != 10:
    raise ValueError("Unexpected Phase 2 input row counts")

organisation_metrics = (
    "turnover_rank_2023",
    "turnover_2023_usd_bn",
    "gdp_rank_2023",
    "turnover_gdp_per_capita_2023",
    "employees_2023",
)
activity_metrics = (
    "Union_Organisation_Count",
    "Turnover_Top300_Organisation_Count",
    "GDP_Per_Capita_Top300_Organisation_Count",
    "Turnover_Ranking_Employee_Data_Available_Count",
    "Turnover_Ranking_Employee_Headcount_Count",
    "Turnover_Ranking_Employee_FTE_Count",
    "Australian_Organisation_Count_In_Union",
)

for field in organisation_metrics:
    if field not in example_columns:
        raise ValueError(f"Missing organisation field: {field}")
for field in activity_metrics:
    if field not in coverage_columns:
        raise ValueError(f"Missing activity field: {field}")

print("FINAL MASTER DESIGN INPUTS:")
print(f"  Australian organisation example rows: {len(examples)}")
print(f"  Global activity coverage rows: {len(coverage)}")

print("\nAUSTRALIAN ORGANISATION METRICS:")
organisation_count = 0
for field in organisation_metrics:
    count = sum(bool(row[field].strip()) for row in examples)
    organisation_count += count
    print(f"  {field}: {count}/{len(examples)}")

print("\nGLOBAL ACTIVITY COVERAGE METRICS:")
activity_count = 0
for field in activity_metrics:
    count = sum(bool(row[field].strip()) for row in coverage)
    activity_count += count
    print(f"  {field}: {count}/{len(coverage)}")

if organisation_count != 13 or activity_count != 70:
    raise ValueError(
        "Unexpected numeric observation counts: "
        f"organisation={organisation_count}, activity={activity_count}"
    )

names = Counter(row["organisation_match_key"].strip() for row in examples)
activities = Counter(row["WCM_Economic_Activity"].strip() for row in coverage)
if any(count != 1 for count in names.values()):
    raise ValueError("Duplicate Australian organisation key")
if any(count != 1 for count in activities.values()):
    raise ValueError("Duplicate WCM activity label")

print("\nPROPOSED FINAL MASTER GRAIN:")
print("  One row per observed metric, with organisation or activity grain.")
print(f"  Australian organisation metric observations: {organisation_count}")
print(f"  Global activity coverage observations: {activity_count}")
print(f"  TOTAL DISTINCT NUMERIC OBSERVATIONS: {organisation_count + activity_count}")
print("  Missing HCF and Capricorn employee values will not become zero.")
print("No final-delivery files were created.")

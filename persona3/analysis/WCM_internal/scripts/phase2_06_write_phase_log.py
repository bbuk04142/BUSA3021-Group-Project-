from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import csv
import subprocess
import sys

# Script location: persona3/analysis/WCM_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
persona_dir = analysis_dir.parents[1]
master_path = (
    persona_dir / "WCM" / "analysis_package" / "data"
    / "wcm_persona3_analysis_master.csv"
)
examples_path = analysis_dir / "outputs" / "phase2_wcm_australian_examples.csv"
coverage_path = analysis_dir / "outputs" / "phase2_wcm_global_activity_coverage.csv"
log_dir = analysis_dir / "logs"
log_path = log_dir / "02_WCM_Internal_Analysis_Phase2_Log.md"

if log_path.exists():
    raise FileExistsError(f"Phase 2 log already exists: {log_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

def as_number(value):
    cleaned = value.strip().replace(",", "")
    return Decimal(cleaned) if cleaned else None

check_script = Path(__file__).parent / "phase2_02_reconcile_australian_rows.py"
result = subprocess.run(
    [sys.executable, str(check_script)],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.PIPE,
)
if result.returncode != 0:
    raise RuntimeError(
        "Australian reconciliation failed:\n"
        + result.stderr.decode("utf-8", errors="replace")
    )

master = read_csv(master_path)
examples = read_csv(examples_path)
coverage = read_csv(coverage_path)

if len(master) != 339 or len(examples) != 3 or len(coverage) != 10:
    raise ValueError("Unexpected Master or Phase 2 output row count")

australian = {
    row["organisation_match_key"].strip(): row
    for row in master
    if row["country_standardised"].strip() == "Australia"
}
if len(australian) != 3:
    raise ValueError("Australian Master keys are not unique or complete")

for row in examples:
    key = row["organisation_match_key"].strip()
    if key not in australian:
        raise ValueError(f"Unknown Australian output key: {key}")
    source = australian[key]
    for field in (
        "organisation_name",
        "country_standardised",
        "economic_activity_standardised",
        "type_standardised",
        "ranking_membership",
        "turnover_economic_data_source",
        "gdp_source_standardised",
        "employee_measure_type_standardised",
        "employee_reference_date_standardised",
        "employee_data_availability_flag",
    ):
        if row[field].strip() != source[field].strip():
            raise ValueError(f"Australian output mismatch: {key}, {field}")
    for field in (
        "turnover_rank_2023",
        "turnover_2023_usd_bn",
        "turnover_source_pdf_page",
        "gdp_rank_2023",
        "turnover_gdp_per_capita_2023",
        "gdp_source_pdf_page",
        "employees_2023",
    ):
        if as_number(row[field]) != as_number(source[field]):
            raise ValueError(f"Australian numeric mismatch: {key}, {field}")

groups = defaultdict(list)
for row in master:
    groups[row["economic_activity_standardised"].strip()].append(row)

if {row["WCM_Economic_Activity"].strip() for row in coverage} != set(groups):
    raise ValueError("Activity labels do not match Master")

for row in coverage:
    activity = row["WCM_Economic_Activity"].strip()
    group = groups[activity]
    turnover = [item for item in group if item["turnover_rank_2023"].strip()]
    gdp = [item for item in group if item["gdp_rank_2023"].strip()]
    employee = [item for item in turnover if item["employees_2023"].strip()]
    expected = {
        "Union_Organisation_Count": len(group),
        "Turnover_Top300_Organisation_Count": len(turnover),
        "GDP_Per_Capita_Top300_Organisation_Count": len(gdp),
        "Turnover_Ranking_Employee_Data_Available_Count": len(employee),
        "Turnover_Ranking_Employee_Headcount_Count": sum(
            item["employee_measure_type_standardised"].strip() == "Headcount"
            for item in employee
        ),
        "Turnover_Ranking_Employee_FTE_Count": sum(
            item["employee_measure_type_standardised"].strip() == "FTE"
            for item in employee
        ),
        "Australian_Organisation_Count_In_Union": sum(
            item["country_standardised"].strip() == "Australia"
            for item in group
        ),
    }
    for field, value in expected.items():
        if as_number(row[field]) != value:
            raise ValueError(f"Activity output mismatch: {activity}, {field}")

content = """# WCM Persona 3 Internal Analysis — Phase 2 Log

## Purpose
Describe WCM's three Australian ranked organisation examples and the
coverage of global WCM economic-activity categories for Persona 3.

## Input and checks
- Analysis input: `persona3/WCM/analysis_package/data/wcm_persona3_analysis_master.csv`.
- The three Australian Master rows were reconciled with both cleaned ranking
  CSVs: 75 field comparisons passed in Phase 2 Step 02.
- Both Phase 2 outputs were compared with the existing Master again before
  this log was created. Australian values and industry counts matched.

## Outputs
- `outputs/phase2_wcm_australian_examples.csv`: three ranked Australian
  organisation examples with separate ranking measures and PDF page fields.
- `outputs/phase2_wcm_global_activity_coverage.csv`: ten WCM economic
  activities with separate union, turnover-ranking and GDP-ranking counts,
  employee-data availability, and Australian-example counts.

## Key coverage findings
- The Master is the deduplicated union of 339 organisations from two
  separate global Top 300 rankings. Each ranking contains 300 entries.
- Three Australian organisations appear in both rankings: CBH Group,
  HCF and Capricorn Society.
- Employee data are available for CBH Group only among those three.
- Across the global turnover ranking, 154 of 300 entries have employee
  values. Headcount and FTE are identified separately.

## Interpretation boundaries
- Ranked organisation counts are not total sector organisation counts.
- The three Australian entries are examples, not a census of Australian CMEs.
- Do not add the two ranking counts: organisations can appear in both.
- WCM turnover can represent different economic measures across sectors.
- Turnover/GDP-per-capita is contextual, not GDP contribution.
- Employee values were not added because coverage, measure type and
  reference dates differ.
- WCM does not establish Australian state location, occupation shortages,
  shortage causes, projections or workforce priority.

## Next phase
Assess precisely which WCM measures can support Persona 3 Q1–Q3 and
identify integration limits before preparing the final team delivery.
"""

log_dir.mkdir(parents=True, exist_ok=True)
log_path.write_text(content, encoding="utf-8")

print("PHASE 2 OUTPUT CHECKS: PASS")
print(f"AUSTRALIAN EXAMPLE ROWS: {len(examples)}")
print(f"GLOBAL ACTIVITY ROWS: {len(coverage)}")
print(f"LOG CREATED: {log_path}")

from collections import Counter
from decimal import Decimal
from pathlib import Path
import csv
import re

# Script location: persona3/analysis/WCM_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
delivery_dir = analysis_dir / "final_delivery"
master_path = delivery_dir / "WCM_Persona3_Analysis_Master.csv"
brief_path = delivery_dir / "WCM_Persona3_Team_Brief.md"
examples_path = analysis_dir / "outputs" / "phase2_wcm_australian_examples.csv"
coverage_path = (
    analysis_dir / "outputs" / "phase2_wcm_global_activity_coverage.csv"
)
register_path = (
    analysis_dir / "outputs" / "phase3_wcm_question_evidence_register.csv"
)

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

def number(value):
    cleaned = value.strip().replace(",", "")
    return Decimal(cleaned) if cleaned else None

files = {path.name for path in delivery_dir.iterdir() if path.is_file()}
expected_files = {
    "WCM_Persona3_Analysis_Master.csv",
    "WCM_Persona3_Team_Brief.md",
}
if files != expected_files:
    raise ValueError(f"Final delivery must contain exactly two files: {files}")

master = read_csv(master_path)
examples = read_csv(examples_path)
coverage = read_csv(coverage_path)
register = read_csv(register_path)
brief = brief_path.read_text(encoding="utf-8")

if len(master) != 83 or len(examples) != 3 or len(coverage) != 10:
    raise ValueError("Unexpected Master or source-output row count")
if Counter(row["Record_Level"] for row in master) != {
    "Organisation": 13,
    "WCM Economic Activity": 70,
}:
    raise ValueError("Final Master grain counts are incorrect")

ids = [row["Analysis_Record_ID"].strip() for row in master]
if len(set(ids)) != 83 or any(not value for value in ids):
    raise ValueError("Missing or duplicate Analysis_Record_ID")

grain_metric_keys = [
    (
        row["Record_Level"],
        row["Organisation_Match_Key"] or row["WCM_Economic_Activity"],
        row["Metric"],
    )
    for row in master
]
if len(set(grain_metric_keys)) != 83:
    raise ValueError("Duplicate final Master grain and metric")

example_index = {
    row["organisation_match_key"].strip(): row for row in examples
}
coverage_index = {
    row["WCM_Economic_Activity"].strip(): row for row in coverage
}
if len(example_index) != 3 or len(coverage_index) != 10:
    raise ValueError("Duplicate input identity")

expected_organisation_metrics = {
    "turnover_rank_2023": ("Turnover Top 300", "turnover_source_pdf_page"),
    "turnover_2023_usd_bn": ("Turnover Top 300", "turnover_source_pdf_page"),
    "gdp_rank_2023": (
        "Turnover/GDP-per-capita Top 300", "gdp_source_pdf_page"
    ),
    "turnover_gdp_per_capita_2023": (
        "Turnover/GDP-per-capita Top 300", "gdp_source_pdf_page"
    ),
    "employees_2023": ("Turnover Top 300", "turnover_source_pdf_page"),
}
expected_activity_metrics = {
    "Union_Organisation_Count": "Union of two rankings",
    "Turnover_Top300_Organisation_Count": "Turnover Top 300",
    "GDP_Per_Capita_Top300_Organisation_Count":
        "Turnover/GDP-per-capita Top 300",
    "Turnover_Ranking_Employee_Data_Available_Count": "Turnover Top 300",
    "Turnover_Ranking_Employee_Headcount_Count": "Turnover Top 300",
    "Turnover_Ranking_Employee_FTE_Count": "Turnover Top 300",
    "Australian_Organisation_Count_In_Union": "Union of two rankings",
}

for row in master:
    if number(row["Value"]) is None:
        raise ValueError(f"Blank value: {row['Analysis_Record_ID']}")
    if row["Measure_Period"].strip() == "":
        raise ValueError(f"Blank period: {row['Analysis_Record_ID']}")
    if "wcm_persona3_analysis_master.csv" not in row["Source_Master"]:
        raise ValueError(f"Source Master missing: {row['Analysis_Record_ID']}")

    metric = row["Metric"]
    if row["Record_Level"] == "Organisation":
        key = row["Organisation_Match_Key"].strip()
        if key not in example_index or metric not in expected_organisation_metrics:
            raise ValueError(f"Unknown organisation metric: {key}, {metric}")
        source = example_index[key]
        ranking, page_field = expected_organisation_metrics[metric]
        if number(row["Value"]) != number(source[metric]):
            raise ValueError(f"Organisation value mismatch: {key}, {metric}")
        if row["Organisation_Name"] != source["organisation_name"]:
            raise ValueError(f"Organisation name mismatch: {key}")
        if row["WCM_Economic_Activity"] != source["economic_activity_standardised"]:
            raise ValueError(f"Organisation activity mismatch: {key}")
        if row["Country"] != "Australia" or row["Ranking_Coverage"] != ranking:
            raise ValueError(f"Organisation scope mismatch: {key}, {metric}")
        if number(row["Source_PDF_Page"]) != number(source[page_field]):
            raise ValueError(f"PDF page mismatch: {key}, {metric}")
        if metric == "employees_2023":
            if row["Employee_Measure_Type"] != source["employee_measure_type_standardised"]:
                raise ValueError("Employee measure mismatch")
            if row["Employee_Reference_Date"] != source["employee_reference_date_standardised"]:
                raise ValueError("Employee date mismatch")
            if row["Measure_Period"] != row["Employee_Reference_Date"]:
                raise ValueError("Employee period mismatch")
        elif row["Measure_Period"] != "2023":
            raise ValueError(f"Wrong ranking measure period: {metric}")
    elif row["Record_Level"] == "WCM Economic Activity":
        activity = row["WCM_Economic_Activity"].strip()
        if activity not in coverage_index or metric not in expected_activity_metrics:
            raise ValueError(f"Unknown activity metric: {activity}, {metric}")
        if number(row["Value"]) != number(coverage_index[activity][metric]):
            raise ValueError(f"Activity count mismatch: {activity}, {metric}")
        if row["Ranking_Coverage"] != expected_activity_metrics[metric]:
            raise ValueError(f"Ranking coverage mismatch: {activity}, {metric}")
        if row["Measure_Period"] != "2023 ranking":
            raise ValueError(f"Activity ranking period mismatch: {activity}")
        if row["Organisation_Match_Key"] or row["Organisation_Name"]:
            raise ValueError(f"Organisation identity in activity row: {activity}")
    else:
        raise ValueError(f"Unknown record level: {row['Record_Level']}")

expected_keys = {
    ("Organisation", source["organisation_match_key"], metric)
    for source in examples
    for metric in expected_organisation_metrics
    if source[metric].strip()
} | {
    ("WCM Economic Activity", source["WCM_Economic_Activity"], metric)
    for source in coverage
    for metric in expected_activity_metrics
}
if set(grain_metric_keys) != expected_keys:
    raise ValueError("Missing or extra final Master observations")

brief_ids = set(re.findall(r"WCM-IA-\d{3}", brief))
unknown_ids = brief_ids - set(ids)
if unknown_ids or len(brief_ids) != 10:
    raise ValueError(
        f"Brief evidence IDs invalid: unknown={unknown_ids}, count={len(brief_ids)}"
    )

for row in register:
    question = row["Question_ID"]
    status = row["WCM_Feasibility"]
    if f"{question}**" not in brief or f"{status}; WCM alone: NO" not in brief:
        raise ValueError(f"Question assessment missing from Brief: {question}")

for phrase in (
    "not all Australian CMEs",
    "do not add them",
    "not estimates of Australian sector populations",
    "No amounts have been combined",
    "no occupation-level answer",
):
    if phrase.casefold() not in brief.casefold():
        raise ValueError(f"Brief safeguard missing: {phrase}")

print("FINAL DELIVERY VALIDATION: PASS")
print("DELIVERY FILES: exactly 2")
print("FINAL MASTER: 83 unique numeric observations")
print("MASTER-TO-PHASE2 VALUE, GRAIN AND PAGE CHECK: 83/83")
print(f"BRIEF EVIDENCE IDS CHECKED: {len(brief_ids)}")
print("QUESTION STATUS AND INTERPRETATION CHECKS: PASS")

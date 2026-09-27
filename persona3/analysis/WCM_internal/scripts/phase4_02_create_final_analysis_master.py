from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
examples_path = analysis_dir / "outputs" / "phase2_wcm_australian_examples.csv"
coverage_path = (
    analysis_dir / "outputs" / "phase2_wcm_global_activity_coverage.csv"
)
delivery_dir = analysis_dir / "final_delivery"
output_path = delivery_dir / "WCM_Persona3_Analysis_Master.csv"

if output_path.exists():
    raise FileExistsError(f"Final Master already exists: {output_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

def numeric_text(raw):
    cleaned = raw.strip().replace(",", "")
    if not cleaned:
        return None
    try:
        value = Decimal(cleaned)
    except InvalidOperation as error:
        raise ValueError(f"Invalid numeric value: {raw!r}") from error
    if not value.is_finite():
        raise ValueError(f"Non-finite numeric value: {raw!r}")
    return format(value, "f")

examples = read_csv(examples_path)
coverage = read_csv(coverage_path)
if len(examples) != 3 or len(coverage) != 10:
    raise ValueError("Unexpected Phase 2 output row counts")

fields = [
    "Analysis_Record_ID",
    "Record_Level",
    "Organisation_Match_Key",
    "Organisation_Name",
    "Country",
    "WCM_Economic_Activity",
    "Metric",
    "Value",
    "Unit",
    "Measure_Period",
    "Ranking_Coverage",
    "Population_Scope",
    "Employee_Measure_Type",
    "Employee_Reference_Date",
    "Economic_Data_Source",
    "Source_PDF_Page",
    "Source_Master",
    "Analysis_Source_Output",
    "Relevant_Questions",
    "Interpretation_Note",
]

organisation_metrics = (
    ("turnover_rank_2023", "Ranking position", "Turnover Top 300",
     "turnover_economic_data_source", "turnover_source_pdf_page", "Q1;Q3"),
    ("turnover_2023_usd_bn", "USD billions", "Turnover Top 300",
     "turnover_economic_data_source", "turnover_source_pdf_page", "Q1"),
    ("gdp_rank_2023", "Ranking position", "Turnover/GDP-per-capita Top 300",
     "gdp_source_standardised", "gdp_source_pdf_page", "Q1;Q3"),
    ("turnover_gdp_per_capita_2023", "WCM reported ratio",
     "Turnover/GDP-per-capita Top 300",
     "gdp_source_standardised", "gdp_source_pdf_page", "Q1"),
    ("employees_2023", "Persons if Headcount; FTE if FTE",
     "Turnover Top 300",
     "", "turnover_source_pdf_page", "Q1"),
)
activity_metrics = (
    ("Union_Organisation_Count", "Union of two rankings"),
    ("Turnover_Top300_Organisation_Count", "Turnover Top 300"),
    ("GDP_Per_Capita_Top300_Organisation_Count",
     "Turnover/GDP-per-capita Top 300"),
    ("Turnover_Ranking_Employee_Data_Available_Count",
     "Turnover Top 300"),
    ("Turnover_Ranking_Employee_Headcount_Count",
     "Turnover Top 300"),
    ("Turnover_Ranking_Employee_FTE_Count", "Turnover Top 300"),
    ("Australian_Organisation_Count_In_Union",
     "Union of two rankings"),
)

records = []
for item in sorted(examples, key=lambda row: row["organisation_match_key"]):
    for metric, unit, ranking, source_field, page_field, questions in organisation_metrics:
        value = numeric_text(item[metric])
        if value is None:
            continue
        note = (
            "Selected Australian organisation in global WCM ranking; "
            "not an Australian sector total or workforce-pressure measure."
        )
        if metric == "turnover_gdp_per_capita_2023":
            note += " Contextual ratio, not GDP contribution."
        if metric == "employees_2023":
            note += (
                " Employee measure and reference date are organisation-specific; "
                "missing employee observations remain missing."
            )
        records.append({
            "Analysis_Record_ID": "",
            "Record_Level": "Organisation",
            "Organisation_Match_Key": item["organisation_match_key"].strip(),
            "Organisation_Name": item["organisation_name"].strip(),
            "Country": item["country_standardised"].strip(),
            "WCM_Economic_Activity": item["economic_activity_standardised"].strip(),
            "Metric": metric,
            "Value": value,
            "Unit": unit,
            "Measure_Period": (
                item["employee_reference_date_standardised"].strip()
                if metric == "employees_2023" else "2023"
            ),
            "Ranking_Coverage": ranking,
            "Population_Scope": "Selected Australian WCM ranked organisation",
            "Employee_Measure_Type": (
                item["employee_measure_type_standardised"].strip()
                if metric == "employees_2023" else ""
            ),
            "Employee_Reference_Date": (
                item["employee_reference_date_standardised"].strip()
                if metric == "employees_2023" else ""
            ),
            "Economic_Data_Source": (
                item[source_field].strip() if source_field
                else "WCM employee data; see original analysis Master"
            ),
            "Source_PDF_Page": numeric_text(item[page_field]) or "",
            "Source_Master": (
                "persona3/WCM/analysis_package/data/"
                "wcm_persona3_analysis_master.csv"
            ),
            "Analysis_Source_Output": (
                "outputs/phase2_wcm_australian_examples.csv"
            ),
            "Relevant_Questions": questions,
            "Interpretation_Note": note,
        })

for item in sorted(coverage, key=lambda row: row["WCM_Economic_Activity"]):
    for metric, ranking in activity_metrics:
        value = numeric_text(item[metric])
        if value is None:
            raise ValueError(
                f"Missing activity count: {item['WCM_Economic_Activity']}, {metric}"
            )
        records.append({
            "Analysis_Record_ID": "",
            "Record_Level": "WCM Economic Activity",
            "Organisation_Match_Key": "",
            "Organisation_Name": "",
            "Country": (
                "Australia (ranked examples)"
                if metric == "Australian_Organisation_Count_In_Union"
                else "Global"
            ),
            "WCM_Economic_Activity": item["WCM_Economic_Activity"].strip(),
            "Metric": metric,
            "Value": value,
            "Unit": "Organisations",
            "Measure_Period": "2023 ranking",
            "Ranking_Coverage": ranking,
            "Population_Scope": (
                "WCM ranked organisations only; not a sector population"
            ),
            "Employee_Measure_Type": "",
            "Employee_Reference_Date": "",
            "Economic_Data_Source": "",
            "Source_PDF_Page": "",
            "Source_Master": (
                "persona3/WCM/analysis_package/data/"
                "wcm_persona3_analysis_master.csv"
            ),
            "Analysis_Source_Output": (
                "outputs/phase2_wcm_global_activity_coverage.csv"
            ),
            "Relevant_Questions": "Q1;Q3",
            "Interpretation_Note": (
                "Count of rows meeting this condition within the specified "
                "WCM ranking coverage; zero is an observed count, not a "
                "missing organisation or evidence of no workforce shortage."
            ),
        })

counts = Counter(row["Record_Level"] for row in records)
if counts != {"Organisation": 13, "WCM Economic Activity": 70}:
    raise ValueError(f"Unexpected final Master grain counts: {counts}")

for index, row in enumerate(records, start=1):
    row["Analysis_Record_ID"] = f"WCM-IA-{index:03d}"

keys = {
    (
        row["Record_Level"],
        row["Organisation_Match_Key"] or row["WCM_Economic_Activity"],
        row["Metric"],
    )
    for row in records
}
if len(keys) != 83:
    raise ValueError("Duplicate grain and metric in final Master")

delivery_dir.mkdir(parents=True, exist_ok=True)
with output_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(records)

print(f"FINAL WCM MASTER CREATED: {output_path}")
print(f"ROWS: {len(records)}")
print("ORGANISATION OBSERVATIONS: 13")
print("WCM ACTIVITY COVERAGE OBSERVATIONS: 70")
print(f"UNIQUE GRAIN + METRIC KEYS: {len(keys)}")
print("Missing Australian employee values were not filled with zero.")

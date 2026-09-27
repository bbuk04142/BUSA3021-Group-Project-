from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
persona_dir = analysis_dir.parents[1]
feasibility_dir = persona_dir / "WCM" / "feasibility_results"
summary_path = feasibility_dir / "wcm_persona3_question_feasibility_summary.csv"
requirements_path = feasibility_dir / "wcm_persona3_requirement_feasibility.csv"
examples_path = analysis_dir / "outputs" / "phase2_wcm_australian_examples.csv"
coverage_path = analysis_dir / "outputs" / "phase2_wcm_global_activity_coverage.csv"
output_dir = analysis_dir / "outputs"
output_path = output_dir / "phase3_wcm_question_evidence_register.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

summary = read_csv(summary_path)
requirements = read_csv(requirements_path)
examples = read_csv(examples_path)
coverage = read_csv(coverage_path)

if len(summary) != 3 or {row["question_id"] for row in summary} != {
    "Q1", "Q2", "Q3"
}:
    raise ValueError("Unexpected question feasibility summary")
if len(requirements) != 18 or len(examples) != 3 or len(coverage) != 10:
    raise ValueError("Unexpected feasibility or analysis output row count")
if sum(bool(row["employees_2023"].strip()) for row in examples) != 1:
    raise ValueError("Unexpected Australian employee-data availability")

expected_status = {"Q1": "PARTIAL", "Q2": "MISSING", "Q3": "PARTIAL"}
expected_requirements = {"Q1": 6, "Q2": 7, "Q3": 5}
requirement_counts = Counter(row["question_id"].strip() for row in requirements)
if requirement_counts != expected_requirements:
    raise ValueError(f"Unexpected question requirement counts: {requirement_counts}")

fieldnames = [
    "Question_ID",
    "WCM_Feasibility",
    "Can_WCM_Answer_Alone",
    "WCM_Role",
    "Verified_Internal_Evidence",
    "WCM_Critical_Gaps",
    "External_Data_Priority",
    "Feasibility_Requirement_Count",
    "Evidence_Output_Paths",
    "Interpretation_Safeguard",
]

verified_evidence = {
    "Q1": (
        "Three Australian organisations occur in both WCM rankings; "
        "three 2023 turnover values and three turnover/GDP-per-capita "
        "values are available; only CBH Group has an employee value."
    ),
    "Q2": (
        "Ten broad WCM economic-activity categories occur across the "
        "339-organisation union; no occupation or shortage-driver "
        "observation is present."
    ),
    "Q3": (
        "Three Australian ranked organisations have country and broad "
        "activity labels; WCM provides no Australian state/territory "
        "field or population count of affected CMEs."
    ),
}
safeguards = {
    "Q1": (
        "Australian entries are ranked examples, not Australian sector "
        "counts or evidence of workforce pressure; turnover measures "
        "vary by sector."
    ),
    "Q2": (
        "Economic-activity labels and employee counts do not identify "
        "occupations, shortages, training gaps or retention drivers."
    ),
    "Q3": (
        "Global ranking membership cannot measure affected Australian "
        "organisations or justify geographic workforce priorities."
    ),
}

output_rows = []
for source in sorted(summary, key=lambda row: row["question_id"]):
    question = source["question_id"].strip()
    if source["overall_wcm_feasibility"].strip() != expected_status[question]:
        raise ValueError(f"Unexpected WCM feasibility for {question}")
    if source["can_wcm_answer_question_alone"].strip() != "NO":
        raise ValueError(f"Unexpected standalone answer flag for {question}")

    output_rows.append({
        "Question_ID": question,
        "WCM_Feasibility": source["overall_wcm_feasibility"].strip(),
        "Can_WCM_Answer_Alone": "NO",
        "WCM_Role": source["wcm_role"].strip(),
        "Verified_Internal_Evidence": verified_evidence[question],
        "WCM_Critical_Gaps": source["critical_wcm_gaps"].strip(),
        "External_Data_Priority": source["external_data_priority"].strip(),
        "Feasibility_Requirement_Count": requirement_counts[question],
        "Evidence_Output_Paths": (
            "outputs/phase2_wcm_australian_examples.csv; "
            "outputs/phase2_wcm_global_activity_coverage.csv; "
            "persona3/WCM/feasibility_results/"
            "wcm_persona3_requirement_feasibility.csv"
        ),
        "Interpretation_Safeguard": safeguards[question],
    })

output_dir.mkdir(parents=True, exist_ok=True)
with output_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(output_rows)

print(f"QUESTION EVIDENCE REGISTER CREATED: {output_path}")
for row in output_rows:
    print(
        f"{row['Question_ID']}: {row['WCM_Feasibility']} | "
        f"requirements={row['Feasibility_Requirement_Count']} | "
        f"WCM alone={row['Can_WCM_Answer_Alone']}"
    )
print("Three Australian organisations are treated as examples only.")

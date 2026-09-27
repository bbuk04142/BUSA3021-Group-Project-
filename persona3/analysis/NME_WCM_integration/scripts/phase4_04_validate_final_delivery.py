from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
integration_dir = Path(__file__).resolve().parents[1]
analysis_root = integration_dir.parent
delivery_dir = integration_dir / "final_delivery"
master_path = (
    delivery_dir / "Persona3_NME_WCM_Integrated_Evidence_Master.csv"
)
brief_path = (
    delivery_dir / "Persona3_NME_WCM_Integrated_Team_Brief.md"
)
outputs = integration_dir / "outputs"
nme_path = (
    analysis_root / "NME_internal" / "final_delivery"
    / "NME_Persona3_Analysis_Master.csv"
)
wcm_path = (
    analysis_root / "WCM_internal" / "final_delivery"
    / "WCM_Persona3_Analysis_Master.csv"
)

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

expected_files = {
    master_path.name,
    brief_path.name,
}
actual_files = {
    path.name for path in delivery_dir.iterdir() if path.is_file()
}
if actual_files != expected_files:
    raise ValueError(f"Final delivery must contain exactly two files: {actual_files}")

final = read_csv(master_path)
source_links = {
    row["Evidence_Link_ID"]:
        row for row in read_csv(outputs / "phase2_citable_evidence_links.csv")
}
source_requirements = {
    row["Requirement_ID"]:
        row for row in read_csv(outputs / "phase3_external_data_requirements.csv")
}
insights = read_csv(
    outputs / "phase3_confirmed_insights_and_open_decisions.csv"
)
matrix = read_csv(outputs / "phase2_question_coverage_matrix.csv")
nme = {row["Record_ID"]: row for row in read_csv(nme_path)}
wcm = {row["Analysis_Record_ID"]: row for row in read_csv(wcm_path)}
brief = brief_path.read_text(encoding="utf-8")

if len(final) != 22 or len(source_links) != 10 or len(source_requirements) != 12:
    raise ValueError("Unexpected final or source-output row count")
if Counter(row["Record_Type"] for row in final) != {
    "EVIDENCE": 10, "EXTERNAL_REQUIREMENT": 12
}:
    raise ValueError("Unexpected final Master record types")

final_by_id = {row["Integration_Record_ID"]: row for row in final}
if len(final_by_id) != 22:
    raise ValueError("Duplicate final Integration_Record_ID")
if set(final_by_id) != set(source_links) | set(source_requirements):
    raise ValueError("Missing or extra final Master IDs")

insight_links = defaultdict(set)
for insight in insights:
    for link_id in insight["Supporting_Evidence_Link_IDs"].split(";"):
        insight_links[link_id].add(insight["Insight_ID"])
    for requirement_id in insight["External_Requirement_IDs"].split(";"):
        insight_links[requirement_id].add(insight["Insight_ID"])

evidence_field_pairs = {
    "Relevant_Questions": "Relevant_Questions",
    "Evidence_Role_Or_Data_Requirement": "Evidence_Role",
    "Source": "Source",
    "Source_Record_ID": "Source_Record_ID",
    "Record_Level_Or_Preferred_Grain": "Record_Level",
    "Geography_Or_Country": "Geography_Or_Country",
    "Industry_Or_Activity": "Industry_Or_Activity",
    "Organisation": "Organisation",
    "Metric": "Metric",
    "Unit": "Unit",
    "Period": "Period",
    "Scope": "Scope",
    "Source_PDF_Page": "Source_PDF_Page",
    "Source_Final_Master": "Source_Final_Master",
    "Interpretation_Boundary_Or_Gap": "Interpretation_Boundary",
}
requirement_field_pairs = {
    "Relevant_Questions": "Relevant_Questions",
    "Evidence_Role_Or_Data_Requirement": "Data_Requirement",
    "Record_Level_Or_Preferred_Grain": "Preferred_Grain",
    "Geography_Or_Country": "Australian_Geography",
    "Interpretation_Boundary_Or_Gap": "Why_NME_WCM_Insufficient",
    "Required_Fields": "Required_Fields",
    "Minimum_Usability_Check": "Minimum_Usability_Check",
    "Fallback_If_Unavailable": "Fallback_If_Unavailable",
    "Priority": "Priority",
    "Status": "Status",
}

for record_id, row in final_by_id.items():
    if set(filter(None, row["Linked_Insight_IDs"].split(";"))) != insight_links[record_id]:
        raise ValueError(f"Insight association mismatch: {record_id}")

    if row["Record_Type"] == "EVIDENCE":
        original = source_links[record_id]
        for final_field, source_field in evidence_field_pairs.items():
            if row[final_field] != original[source_field]:
                raise ValueError(f"Evidence metadata mismatch: {record_id}, {final_field}")
        if Decimal(row["Value"]) != Decimal(original["Value"]):
            raise ValueError(f"Evidence value mismatch: {record_id}")
        if row["Status"] != "VERIFIED_INTERNAL_EVIDENCE":
            raise ValueError(f"Wrong evidence status: {record_id}")
        source_id = row["Source_Record_ID"]
        if row["Source"] == "NME":
            if source_id not in nme:
                raise ValueError(f"Unknown NME ID: {source_id}")
            source = nme[source_id]
            if (
                Decimal(row["Value"]) != Decimal(source["Value"])
                or row["Metric"] != source["Metric"]
                or row["Unit"] != source["Unit"]
                or row["Period"] != source["Period"]
            ):
                raise ValueError(f"NME original Master mismatch: {record_id}")
        elif row["Source"] == "WCM":
            if source_id not in wcm:
                raise ValueError(f"Unknown WCM ID: {source_id}")
            source = wcm[source_id]
            if (
                Decimal(row["Value"]) != Decimal(source["Value"])
                or row["Metric"] != source["Metric"]
                or row["Unit"] != source["Unit"]
                or row["Period"] != source["Measure_Period"]
            ):
                raise ValueError(f"WCM original Master mismatch: {record_id}")
        else:
            raise ValueError(f"Unknown evidence source: {record_id}")
    else:
        original = source_requirements[record_id]
        for final_field, source_field in requirement_field_pairs.items():
            if row[final_field] != original[source_field]:
                raise ValueError(
                    f"External requirement mismatch: {record_id}, {final_field}"
                )
        if any(row[field].strip() for field in (
            "Source", "Source_Record_ID", "Metric", "Value", "Unit",
            "Period", "Source_PDF_Page", "Source_Final_Master"
        )):
            raise ValueError(f"Unsourced requirement contains evidence: {record_id}")
        if row["Status"] != "TO_SOURCE_AND_VALIDATE":
            raise ValueError(f"Requirement prematurely completed: {record_id}")

if len(insights) != 5 or len(matrix) != 3:
    raise ValueError("Missing insight or question row")

for row in insights:
    if row["Insight_ID"] not in brief:
        raise ValueError(f"Insight ID missing from Brief: {row['Insight_ID']}")
    if row["Confirmed_Descriptive_Finding"] not in brief:
        raise ValueError(f"Insight wording differs: {row['Insight_ID']}")

for row in source_requirements.values():
    if (
        row["Requirement_ID"] not in brief
        or row["Required_Fields"] not in brief
        or row["Minimum_Usability_Check"] not in brief
        or row["Fallback_If_Unavailable"] not in brief
    ):
        raise ValueError(f"External task missing from Brief: {row['Requirement_ID']}")

for row in matrix:
    if (
        f"### {row['Question_ID']}" not in brief
        or row["Currently_Supported_Finding"] not in brief
        or row["Unresolved_Decision"] not in brief
    ):
        raise ValueError(f"Question assessment missing: {row['Question_ID']}")

for phrase in (
    "do not yet answer",
    "not an Australian CME census",
    "No currency conversion",
    "not zero",
    "Do not publish a priority ranking yet",
):
    if phrase.casefold() not in brief.replace("**", "").casefold():
        raise ValueError(f"Missing interpretation safeguard: {phrase}")

print("FINAL INTEGRATED DELIVERY VALIDATION: PASS")
print("TEAM-FACING FILES: exactly 2")
print("INTEGRATED MASTER: 10 evidence + 12 unsourced requirements")
print("ORIGINAL NME/WCM MASTER VALUE CHECK: 10/10")
print("EXTERNAL REQUIREMENT RECONCILIATION: 12/12")
print("BRIEF: 3 questions, 5 insights, 12 external tasks")
print("ALL EXTERNAL REQUIREMENTS REMAIN UNSOURCED")

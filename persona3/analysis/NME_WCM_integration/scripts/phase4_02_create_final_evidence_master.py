from collections import defaultdict
from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
integration_dir = Path(__file__).resolve().parents[1]
outputs = integration_dir / "outputs"
delivery_dir = integration_dir / "final_delivery"
final_path = delivery_dir / "Persona3_NME_WCM_Integrated_Evidence_Master.csv"

if final_path.exists():
    raise FileExistsError(f"Final Evidence Master already exists: {final_path}")

def read_csv(filename):
    with (outputs / filename).open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        return list(csv.DictReader(file))

links = read_csv("phase2_citable_evidence_links.csv")
requirements = read_csv("phase3_external_data_requirements.csv")
insights = read_csv("phase3_confirmed_insights_and_open_decisions.csv")

if len(links) != 10 or len(requirements) != 12 or len(insights) != 5:
    raise ValueError("Unexpected input row counts")

evidence_to_insights = defaultdict(list)
requirement_to_insights = defaultdict(list)
for insight in insights:
    insight_id = insight["Insight_ID"].strip()
    for link_id in insight["Supporting_Evidence_Link_IDs"].split(";"):
        evidence_to_insights[link_id].append(insight_id)
    for requirement_id in insight["External_Requirement_IDs"].split(";"):
        requirement_to_insights[requirement_id].append(insight_id)

fields = [
    "Integration_Record_ID",
    "Record_Type",
    "Relevant_Questions",
    "Linked_Insight_IDs",
    "Evidence_Role_Or_Data_Requirement",
    "Source",
    "Source_Record_ID",
    "Record_Level_Or_Preferred_Grain",
    "Geography_Or_Country",
    "Industry_Or_Activity",
    "Organisation",
    "Metric",
    "Value",
    "Unit",
    "Period",
    "Scope",
    "Source_PDF_Page",
    "Source_Final_Master",
    "Interpretation_Boundary_Or_Gap",
    "Required_Fields",
    "Minimum_Usability_Check",
    "Fallback_If_Unavailable",
    "Priority",
    "Status",
]

rows = []
for item in links:
    link_id = item["Evidence_Link_ID"].strip()
    rows.append({
        "Integration_Record_ID": link_id,
        "Record_Type": "EVIDENCE",
        "Relevant_Questions": item["Relevant_Questions"].strip(),
        "Linked_Insight_IDs": ";".join(evidence_to_insights[link_id]),
        "Evidence_Role_Or_Data_Requirement": item["Evidence_Role"].strip(),
        "Source": item["Source"].strip(),
        "Source_Record_ID": item["Source_Record_ID"].strip(),
        "Record_Level_Or_Preferred_Grain": item["Record_Level"].strip(),
        "Geography_Or_Country": item["Geography_Or_Country"].strip(),
        "Industry_Or_Activity": item["Industry_Or_Activity"].strip(),
        "Organisation": item["Organisation"].strip(),
        "Metric": item["Metric"].strip(),
        "Value": item["Value"].strip(),
        "Unit": item["Unit"].strip(),
        "Period": item["Period"].strip(),
        "Scope": item["Scope"].strip(),
        "Source_PDF_Page": item["Source_PDF_Page"].strip(),
        "Source_Final_Master": item["Source_Final_Master"].strip(),
        "Interpretation_Boundary_Or_Gap":
            item["Interpretation_Boundary"].strip(),
        "Required_Fields": "",
        "Minimum_Usability_Check": "",
        "Fallback_If_Unavailable": "",
        "Priority": "",
        "Status": "VERIFIED_INTERNAL_EVIDENCE",
    })

for item in requirements:
    requirement_id = item["Requirement_ID"].strip()
    rows.append({
        "Integration_Record_ID": requirement_id,
        "Record_Type": "EXTERNAL_REQUIREMENT",
        "Relevant_Questions": item["Relevant_Questions"].strip(),
        "Linked_Insight_IDs": ";".join(requirement_to_insights[requirement_id]),
        "Evidence_Role_Or_Data_Requirement":
            item["Data_Requirement"].strip(),
        "Source": "",
        "Source_Record_ID": "",
        "Record_Level_Or_Preferred_Grain":
            item["Preferred_Grain"].strip(),
        "Geography_Or_Country": item["Australian_Geography"].strip(),
        "Industry_Or_Activity": "",
        "Organisation": "",
        "Metric": "",
        "Value": "",
        "Unit": "",
        "Period": "",
        "Scope": "",
        "Source_PDF_Page": "",
        "Source_Final_Master": "",
        "Interpretation_Boundary_Or_Gap":
            item["Why_NME_WCM_Insufficient"].strip(),
        "Required_Fields": item["Required_Fields"].strip(),
        "Minimum_Usability_Check":
            item["Minimum_Usability_Check"].strip(),
        "Fallback_If_Unavailable":
            item["Fallback_If_Unavailable"].strip(),
        "Priority": item["Priority"].strip(),
        "Status": item["Status"].strip(),
    })

ids = [row["Integration_Record_ID"] for row in rows]
if len(rows) != 22 or len(set(ids)) != 22:
    raise ValueError("Expected 22 distinct final Master rows")

delivery_dir.mkdir(parents=True, exist_ok=True)
with final_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"FINAL INTEGRATED EVIDENCE MASTER CREATED: {final_path}")
print("ROWS: 22")
print("VERIFIED INTERNAL EVIDENCE: 10")
print("EXTERNAL DATA REQUIREMENTS: 12")
print("Five descriptive insights link to these evidence and requirement IDs.")
print("No NME and WCM measures were numerically combined.")

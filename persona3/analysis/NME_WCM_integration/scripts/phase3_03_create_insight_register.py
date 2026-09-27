from decimal import Decimal
from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
integration_dir = Path(__file__).resolve().parents[1]
analysis_root = integration_dir.parent
nme_path = (
    analysis_root / "NME_internal" / "final_delivery"
    / "NME_Persona3_Analysis_Master.csv"
)
wcm_path = (
    analysis_root / "WCM_internal" / "final_delivery"
    / "WCM_Persona3_Analysis_Master.csv"
)
links_path = integration_dir / "outputs" / "phase2_citable_evidence_links.csv"
requirements_path = (
    integration_dir / "outputs" / "phase3_external_data_requirements.csv"
)
output_dir = integration_dir / "outputs"
output_path = output_dir / "phase3_confirmed_insights_and_open_decisions.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

nme = read_csv(nme_path)
wcm = read_csv(wcm_path)
links = {row["Evidence_Link_ID"]: row for row in read_csv(links_path)}
requirements = {
    row["Requirement_ID"] for row in read_csv(requirements_path)
}
if len(links) != 10 or len(requirements) != 12:
    raise ValueError("Expected 10 evidence links and 12 requirements")

def number(row):
    return Decimal(row["Value"].strip().replace(",", ""))

def nme_leader(level, scope, metric, label_field, expected_label, expected_link):
    observations = [
        row for row in nme
        if row["Record_Level"] == level
        and row["Scope"] == scope
        and row["Metric"] == metric
    ]
    maximum = max(number(row) for row in observations)
    leaders = [row for row in observations if number(row) == maximum]
    if len(leaders) != 1 or leaders[0][label_field] != expected_label:
        raise ValueError(f"Unexpected leader for {scope}, {metric}")
    if links[expected_link]["Source_Record_ID"] != leaders[0]["Record_ID"]:
        raise ValueError(f"Evidence link does not cite leader: {expected_link}")
    return leaders[0], len(observations)

industry_count, industry_count_n = nme_leader(
    "Industry", "NME industry overview", "Total_CME_Organisations",
    "Industry", "Agribusiness and Fisheries", "E01"
)
industry_turnover, industry_turnover_n = nme_leader(
    "Industry", "NME industry overview", "Combined_Turnover_AUD",
    "Industry", "Financial Services", "E02"
)
state_count, state_count_n = nme_leader(
    "State", "NME state overview", "Total_CME_Organisations",
    "State", "NSW", "E03"
)
pair_turnover, pair_n = nme_leader(
    "State x Industry", "Top 100", "Top100_State_Industry_Turnover_AUD",
    "State", "NSW", "E05"
)
if pair_turnover["Industry"] != "Health Insurance":
    raise ValueError("Unexpected industry for largest observed pair")

wcm_organisation_count = len({
    row["Organisation_Match_Key"]
    for row in wcm if row["Record_Level"] == "Organisation"
})
wcm_employee = [
    row for row in wcm
    if row["Record_Level"] == "Organisation"
    and row["Metric"] == "employees_2023"
]
if wcm_organisation_count != 3 or len(wcm_employee) != 1:
    raise ValueError("Unexpected WCM Australian example coverage")
if links["E10"]["Source_Record_ID"] != wcm_employee[0]["Analysis_Record_ID"]:
    raise ValueError("WCM employee evidence ID mismatch")

fields = [
    "Insight_ID",
    "Relevant_Questions",
    "Confirmed_Descriptive_Finding",
    "Supporting_Evidence_Link_IDs",
    "Evidence_Scope",
    "Decision_Not_Yet_Supported",
    "External_Requirement_IDs",
    "Interpretation_Status",
]

rows = [
    {
        "Insight_ID": "I01",
        "Relevant_Questions": "Q1;Q3",
        "Confirmed_Descriptive_Finding": (
            f"Agribusiness and Fisheries has the largest reported "
            f"organisation count among {industry_count_n} NME industry "
            f"overview categories: {number(industry_count):,.0f}."
        ),
        "Supporting_Evidence_Link_IDs": "E01",
        "Evidence_Scope": "NME industry overview; FY2024-25",
        "Decision_Not_Yet_Supported": (
            "Cannot call this the most shortage-affected CME industry."
        ),
        "External_Requirement_IDs": "R01;R03;R04;R05",
        "Interpretation_Status": "CONFIRMED_DESCRIPTIVE_CONTEXT",
    },
    {
        "Insight_ID": "I02",
        "Relevant_Questions": "Q1;Q3",
        "Confirmed_Descriptive_Finding": (
            f"Financial Services has the highest reported combined "
            f"turnover among {industry_turnover_n} NME industry overview "
            f"categories: AUD {number(industry_turnover):,.0f}."
        ),
        "Supporting_Evidence_Link_IDs": "E02",
        "Evidence_Scope": "NME industry overview; FY2024-25",
        "Decision_Not_Yet_Supported": (
            "Turnover does not indicate shortage severity or training priority."
        ),
        "External_Requirement_IDs": "R01;R02;R03;R04",
        "Interpretation_Status": "CONFIRMED_DESCRIPTIVE_CONTEXT",
    },
    {
        "Insight_ID": "I03",
        "Relevant_Questions": "Q1;Q3",
        "Confirmed_Descriptive_Finding": (
            f"NSW has the largest reported CME organisation count among "
            f"{state_count_n} NME state/territory rows: "
            f"{number(state_count):,.0f}."
        ),
        "Supporting_Evidence_Link_IDs": "E03",
        "Evidence_Scope": "NME state overview; FY2024-25",
        "Decision_Not_Yet_Supported": (
            "NSW cannot be ranked first for occupation shortage or "
            "affected organisations."
        ),
        "External_Requirement_IDs": "R01;R02;R03;R09;R10",
        "Interpretation_Status": "CONFIRMED_DESCRIPTIVE_CONTEXT",
    },
    {
        "Insight_ID": "I04",
        "Relevant_Questions": "Q1;Q3",
        "Confirmed_Descriptive_Finding": (
            "NSW Health Insurance has the largest turnover among "
            f"{pair_n} observed NME Top 100 state x industry pairs: "
            f"AUD {number(pair_turnover):,.0f}."
        ),
        "Supporting_Evidence_Link_IDs": "E05",
        "Evidence_Scope": "NME Top 100 observed pairs only; FY2024-25",
        "Decision_Not_Yet_Supported": (
            "This is neither the largest count of affected CMEs nor "
            "the highest workforce-pressure location."
        ),
        "External_Requirement_IDs": "R01;R02;R03;R09",
        "Interpretation_Status": "CONFIRMED_DESCRIPTIVE_CONTEXT",
    },
    {
        "Insight_ID": "I05",
        "Relevant_Questions": "Q1 context;Q3 context",
        "Confirmed_Descriptive_Finding": (
            "WCM contains three Australian ranked organisation examples; "
            "among them only CBH Group has a reported employee observation: "
            f"{number(wcm_employee[0]):,.0f} Headcount dated "
            f"{wcm_employee[0]['Employee_Reference_Date']}."
        ),
        "Supporting_Evidence_Link_IDs": "E07;E08;E09;E10",
        "Evidence_Scope": "WCM selected Australian ranked organisations; 2023",
        "Decision_Not_Yet_Supported": (
            "Three examples cannot represent Australian CME population "
            "or establish occupation shortages."
        ),
        "External_Requirement_IDs": "R01;R04;R09",
        "Interpretation_Status": "CONFIRMED_DESCRIPTIVE_CONTEXT",
    },
]

if any(
    requirement_id not in requirements
    for row in rows
    for requirement_id in row["External_Requirement_IDs"].split(";")
):
    raise ValueError("Unknown external requirement ID")
if len(rows) != 5 or len({
    row["Insight_ID"] for row in rows
}) != 5:
    raise ValueError("Expected five distinct insights")

output_dir.mkdir(parents=True, exist_ok=True)
with output_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"DESCRIPTIVE INSIGHT REGISTER CREATED: {output_path}")
for row in rows:
    print(
        f"{row['Insight_ID']}: {row['Confirmed_Descriptive_Finding']} "
        f"| evidence={row['Supporting_Evidence_Link_IDs']}"
    )
print("All five findings describe observed CME context, not workforce pressure.")

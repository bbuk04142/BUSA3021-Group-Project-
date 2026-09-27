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
output_dir = integration_dir / "outputs"
output_path = output_dir / "phase2_citable_evidence_links.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

nme = read_csv(nme_path)
wcm = read_csv(wcm_path)

def select_one(rows, criteria):
    matches = [
        row for row in rows
        if all(row.get(field, "").strip() == expected
               for field, expected in criteria.items())
    ]
    if len(matches) != 1:
        raise ValueError(
            f"Expected one source row; found {len(matches)}: {criteria}"
        )
    return matches[0]

specifications = [
    ("E01", "Q1;Q2 context;Q3", "NME", "Industry organisation scale",
     {"Record_Level": "Industry", "Scope": "NME industry overview",
      "Industry": "Agribusiness and Fisheries",
      "Metric": "Total_CME_Organisations"}),
    ("E02", "Q1;Q3", "NME", "Industry economic scale",
     {"Record_Level": "Industry", "Scope": "NME industry overview",
      "Industry": "Financial Services",
      "Metric": "Combined_Turnover_AUD"}),
    ("E03", "Q1;Q3", "NME", "State organisation scale",
     {"Record_Level": "State", "Scope": "NME state overview",
      "State": "NSW", "Metric": "Total_CME_Organisations"}),
    ("E04", "Q1;Q3", "NME", "State employment scale",
     {"Record_Level": "State", "Scope": "NME state overview",
      "State": "NSW", "Metric": "Direct_Employment"}),
    ("E05", "Q1;Q3", "NME", "Observed Top 100 state and industry turnover",
     {"Record_Level": "State x Industry", "Scope": "Top 100",
      "State": "NSW", "Industry": "Health Insurance",
      "Metric": "Top100_State_Industry_Turnover_AUD"}),
    ("E06", "Q1;Q3", "NME", "Observed Top 100 state and industry turnover",
     {"Record_Level": "State x Industry", "Scope": "Top 100",
      "State": "WA", "Industry": "Agribusiness and Fisheries",
      "Metric": "Top100_State_Industry_Turnover_AUD"}),
    ("E07", "Q1 context;Q3 context", "WCM", "Australian ranked organisation example",
     {"Record_Level": "Organisation",
      "Organisation_Name": "Capricorn Society",
      "Metric": "turnover_2023_usd_bn"}),
    ("E08", "Q1 context;Q3 context", "WCM", "Australian ranked organisation example",
     {"Record_Level": "Organisation",
      "Organisation_Name": "Co-operative Bulk Handling (CBH Group)",
      "Metric": "turnover_2023_usd_bn"}),
    ("E09", "Q1 context;Q3 context", "WCM", "Australian ranked organisation example",
     {"Record_Level": "Organisation",
      "Organisation_Name": "Hospital Contribution Fund (HCF)",
      "Metric": "turnover_2023_usd_bn"}),
    ("E10", "Q1 context", "WCM", "Reported employee example",
     {"Record_Level": "Organisation",
      "Organisation_Name": "Co-operative Bulk Handling (CBH Group)",
      "Metric": "employees_2023"}),
]

fields = [
    "Evidence_Link_ID",
    "Relevant_Questions",
    "Source",
    "Evidence_Role",
    "Source_Record_ID",
    "Record_Level",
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
    "Interpretation_Boundary",
]
links = []

for link_id, questions, source_name, role, criteria in specifications:
    if source_name == "NME":
        row = select_one(nme, criteria)
        links.append({
            "Evidence_Link_ID": link_id,
            "Relevant_Questions": questions,
            "Source": source_name,
            "Evidence_Role": role,
            "Source_Record_ID": row["Record_ID"],
            "Record_Level": row["Record_Level"],
            "Geography_Or_Country": row["State"] or "Australia",
            "Industry_Or_Activity": row["Industry"],
            "Organisation": "",
            "Metric": row["Metric"],
            "Value": row["Value"],
            "Unit": row["Unit"],
            "Period": row["Period"],
            "Scope": row["Scope"],
            "Source_PDF_Page": row["Source_Page"],
            "Source_Final_Master": (
                "persona3/analysis/NME_internal/final_delivery/"
                "NME_Persona3_Analysis_Master.csv"
            ),
            "Interpretation_Boundary": row["Interpretation_Note"],
        })
    else:
        row = select_one(wcm, criteria)
        links.append({
            "Evidence_Link_ID": link_id,
            "Relevant_Questions": questions,
            "Source": source_name,
            "Evidence_Role": role,
            "Source_Record_ID": row["Analysis_Record_ID"],
            "Record_Level": row["Record_Level"],
            "Geography_Or_Country": row["Country"],
            "Industry_Or_Activity": row["WCM_Economic_Activity"],
            "Organisation": row["Organisation_Name"],
            "Metric": row["Metric"],
            "Value": row["Value"],
            "Unit": row["Unit"],
            "Period": row["Measure_Period"],
            "Scope": row["Ranking_Coverage"],
            "Source_PDF_Page": row["Source_PDF_Page"],
            "Source_Final_Master": (
                "persona3/analysis/WCM_internal/final_delivery/"
                "WCM_Persona3_Analysis_Master.csv"
            ),
            "Interpretation_Boundary": row["Interpretation_Note"],
        })

if len(links) != 10 or len({
    row["Evidence_Link_ID"] for row in links
}) != 10:
    raise ValueError("Expected 10 distinct evidence links")

output_dir.mkdir(parents=True, exist_ok=True)
with output_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(links)

print(f"CITABLE EVIDENCE LINKS CREATED: {output_path}")
print("NME AGGREGATE OBSERVATIONS: 6")
print("WCM AUSTRALIAN ORGANISATION OBSERVATIONS: 4")
for row in links:
    print(
        f"{row['Evidence_Link_ID']} | {row['Source_Record_ID']} | "
        f"{row['Metric']}={row['Value']} {row['Unit']}"
    )
print("No NME and WCM numeric values were combined.")

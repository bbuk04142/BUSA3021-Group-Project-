from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
integration_dir = Path(__file__).resolve().parents[1]
outputs = integration_dir / "outputs"

files = {
    "question_matrix": "phase2_question_coverage_matrix.csv",
    "evidence_links": "phase2_citable_evidence_links.csv",
    "insights": "phase3_confirmed_insights_and_open_decisions.csv",
    "requirements": "phase3_external_data_requirements.csv",
}
expected = {
    "question_matrix": 3,
    "evidence_links": 10,
    "insights": 5,
    "requirements": 12,
}
rows = {}

for label, filename in files.items():
    path = outputs / filename
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        rows[label] = list(reader)
        columns = reader.fieldnames
    if len(rows[label]) != expected[label]:
        raise ValueError(
            f"{label}: expected {expected[label]} rows, "
            f"found {len(rows[label])}"
        )
    print(f"{label}: {len(rows[label])} rows | {len(columns)} columns")

evidence_ids = {
    row["Evidence_Link_ID"] for row in rows["evidence_links"]
}
requirement_ids = {
    row["Requirement_ID"] for row in rows["requirements"]
}
insight_ids = {
    row["Insight_ID"] for row in rows["insights"]
}

if (len(evidence_ids), len(requirement_ids), len(insight_ids)) != (10, 12, 5):
    raise ValueError("Duplicate evidence, requirement or insight ID")

for insight in rows["insights"]:
    cited = set(insight["Supporting_Evidence_Link_IDs"].split(";"))
    needed = set(insight["External_Requirement_IDs"].split(";"))
    if not cited <= evidence_ids or not needed <= requirement_ids:
        raise ValueError(f"Broken insight linkage: {insight['Insight_ID']}")

print("\nFINAL DELIVERY DESIGN CHECK: PASS")
print("Evidence Master candidate: 10 EVIDENCE + 12 EXTERNAL_REQUIREMENT rows")
print("Team Brief: 3 questions + 5 descriptive insights + next actions")
print("All 5 insight-to-evidence and insight-to-requirement links exist.")
print("No final-delivery files were created.")

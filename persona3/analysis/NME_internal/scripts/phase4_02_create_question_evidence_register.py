from pathlib import Path
import csv

# Phase 4, Step 02: document NME evidence for each Persona 3 question.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"
output_path = output_dir / "phase4_question_evidence_register.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

inputs = {
    "phase2_industry_cme_context.csv": (5, {"Industry", "Scope", "Period"}),
    "phase2_state_cme_context.csv": (8, {"State", "Scope", "Period"}),
    "phase3_top100_industry_counts.csv": (14, {"Industry", "Scope", "Period"}),
    "phase3_top100_state_counts.csv": (8, {"State", "Scope", "Period"}),
    "phase3_top100_state_industry_turnover.csv": (
        28, {"Industry", "State", "Scope", "Period"}
    ),
}

for filename, (expected_rows, required_columns) in inputs.items():
    with (output_dir / filename).open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)
        columns = set(reader.fieldnames or [])
        rows = list(reader)

    if len(rows) != expected_rows:
        raise ValueError(f"Unexpected row count: {filename}")
    if not required_columns <= columns:
        raise ValueError(f"Missing columns: {filename}")
    if any(row["Period"] != "FY2024-25" for row in rows):
        raise ValueError(f"Unexpected period: {filename}")

records = [
    {
        "Question": "Q1",
        "NME_Output": "phase2_industry_cme_context.csv",
        "Grain": "Industry",
        "Scope": "NME industry overview; five reported industries",
        "Contribution": "CME organisation count; turnover; assets; direct employment by reported industry",
        "Boundary": "Five industry categories are not a complete industry-by-state breakdown; scale is not shortage",
        "External_Data_Required": "Occupation shortage and projected employment demand mapped to validated industries",
        "Candidate_Join_Dimension": "Industry only after validated classification mapping",
    },
    {
        "Question": "Q1",
        "NME_Output": "phase2_state_cme_context.csv",
        "Grain": "State",
        "Scope": "NME state overview; eight states and territories",
        "Contribution": "CME organisation count; turnover; assets; direct employment by state",
        "Boundary": "State totals do not identify the industry of each CME",
        "External_Data_Required": "State-level shortage and projected demand",
        "Candidate_Join_Dimension": "State code; verify period and geographic definition",
    },
    {
        "Question": "Q1",
        "NME_Output": "phase3_top100_state_industry_turnover.csv",
        "Grain": "State x Industry",
        "Scope": "Top 100 only; 28 observed pairs",
        "Contribution": "Restricted economic context for observed industry and state combinations",
        "Boundary": "Turnover is not full-population organisation count; absent pairs are not zero",
        "External_Data_Required": "Occupation shortage and projections; validated industry mapping",
        "Candidate_Join_Dimension": "State and industry only after scope and classification checks",
    },
    {
        "Question": "Q2",
        "NME_Output": "phase2_industry_cme_context.csv",
        "Grain": "Industry",
        "Scope": "NME industry overview; five reported industries",
        "Contribution": "CME industry labels and scale context for later occupation-industry mapping",
        "Boundary": "No CME occupation usage, cross-sector shortage or shortage-driver evidence",
        "External_Data_Required": "Occupation x industry employment; shortage status/severity; training, suitability and retention evidence",
        "Candidate_Join_Dimension": "Industry only after validated mapping to workforce classification",
    },
    {
        "Question": "Q2",
        "NME_Output": "phase3_top100_industry_counts.csv",
        "Grain": "Industry",
        "Scope": "Top 100 only; 14 detailed industries",
        "Contribution": "Large-CME industry representation for context",
        "Boundary": "Top 100 industries cannot establish occupation exposure across all CMEs",
        "External_Data_Required": "Occupation x industry evidence and validated industry crosswalk",
        "Candidate_Join_Dimension": "Detailed industry label; mapping still unvalidated",
    },
    {
        "Question": "Q3",
        "NME_Output": "phase2_state_cme_context.csv",
        "Grain": "State",
        "Scope": "NME state overview; eight states and territories",
        "Contribution": "Geographic CME scale and economic context",
        "Boundary": "Organisation count is not the count actually affected by shortage",
        "External_Data_Required": "State shortage severity; geographic overlap; projected demand",
        "Candidate_Join_Dimension": "State code; verify period and geographic definition",
    },
    {
        "Question": "Q3",
        "NME_Output": "phase2_industry_cme_context.csv",
        "Grain": "Industry",
        "Scope": "NME industry overview; five reported industries",
        "Contribution": "Sector CME scale and economic context",
        "Boundary": "Industry aggregates cannot locate organisations within states",
        "External_Data_Required": "Shortage occupations and projected demand by mapped industry",
        "Candidate_Join_Dimension": "Industry only after validated classification mapping",
    },
    {
        "Question": "Q3",
        "NME_Output": "phase3_top100_state_counts.csv",
        "Grain": "State",
        "Scope": "Top 100 only; eight states and territories",
        "Contribution": "Geographic distribution of large CMEs",
        "Boundary": "Not the number of all CMEs or actually affected organisations",
        "External_Data_Required": "Geographic shortage severity and projected demand",
        "Candidate_Join_Dimension": "State code with Top 100 scope retained",
    },
    {
        "Question": "Q3",
        "NME_Output": "phase3_top100_state_industry_turnover.csv",
        "Grain": "State x Industry",
        "Scope": "Top 100 only; 28 observed pairs",
        "Contribution": "Economic context for observed large-CME industry and state combinations",
        "Boundary": "No State x Industry organisation count or affected-organisation count",
        "External_Data_Required": "Occupation shortage, demand and validated industry mapping",
        "Candidate_Join_Dimension": "State and industry only after classification checks",
    },
]

fields = list(records[0])
if {row["NME_Output"] for row in records} != set(inputs):
    raise ValueError("Evidence register does not reference every input")

with output_path.open("x", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(records)

print(f"EVIDENCE REGISTER CREATED: {output_path}")
for question in ("Q1", "Q2", "Q3"):
    count = sum(row["Question"] == question for row in records)
    print(f"{question}: {count} NME evidence entries")
print("No industry crosswalk or workforce-pressure score was created.")

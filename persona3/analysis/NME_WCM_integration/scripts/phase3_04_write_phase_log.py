from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
integration_dir = Path(__file__).resolve().parents[1]
requirements_path = (
    integration_dir / "outputs" / "phase3_external_data_requirements.csv"
)
insights_path = (
    integration_dir / "outputs"
    / "phase3_confirmed_insights_and_open_decisions.csv"
)
links_path = integration_dir / "outputs" / "phase2_citable_evidence_links.csv"
matrix_path = integration_dir / "outputs" / "phase2_question_coverage_matrix.csv"
log_dir = integration_dir / "logs"
log_path = log_dir / "03_NME_WCM_Integration_Phase3_Log.md"

if log_path.exists():
    raise FileExistsError(f"Phase 3 log already exists: {log_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

requirements = read_csv(requirements_path)
insights = read_csv(insights_path)
links = {row["Evidence_Link_ID"]: row for row in read_csv(links_path)}
matrix = {row["Question_ID"]: row for row in read_csv(matrix_path)}

requirement_ids = {row["Requirement_ID"] for row in requirements}
insight_ids = {row["Insight_ID"] for row in insights}
if len(requirements) != 12 or len(requirement_ids) != 12:
    raise ValueError("External requirements must contain 12 unique IDs")
if len(insights) != 5 or len(insight_ids) != 5:
    raise ValueError("Insight register must contain five unique IDs")
if len(links) != 10 or set(matrix) != {"Q1", "Q2", "Q3"}:
    raise ValueError("Phase 2 evidence is incomplete")

for row in requirements:
    if row["Status"] != "TO_SOURCE_AND_VALIDATE":
        raise ValueError(f"Unexpected completed requirement: {row['Requirement_ID']}")
    if not row["Minimum_Usability_Check"].strip():
        raise ValueError(f"Missing acceptance check: {row['Requirement_ID']}")
    if not row["Fallback_If_Unavailable"].strip():
        raise ValueError(f"Missing fallback: {row['Requirement_ID']}")
    if not set(row["Relevant_Questions"].split(";")) <= set(matrix):
        raise ValueError(f"Unknown question: {row['Requirement_ID']}")

for row in insights:
    if row["Interpretation_Status"] != "CONFIRMED_DESCRIPTIVE_CONTEXT":
        raise ValueError(f"Unsupported interpretation: {row['Insight_ID']}")
    if not row["Decision_Not_Yet_Supported"].strip():
        raise ValueError(f"Missing decision boundary: {row['Insight_ID']}")
    cited = row["Supporting_Evidence_Link_IDs"].split(";")
    needed = row["External_Requirement_IDs"].split(";")
    if not cited or any(link not in links for link in cited):
        raise ValueError(f"Unknown evidence link: {row['Insight_ID']}")
    if not needed or any(item not in requirement_ids for item in needed):
        raise ValueError(f"Unknown external requirement: {row['Insight_ID']}")

if Counter(row["Source"] for row in links.values()) != {"NME": 6, "WCM": 4}:
    raise ValueError("Unexpected linked evidence sources")

if any(
    row["Question_Answer_Status"] != "PARTIAL_CONTEXT_ONLY"
    for row in matrix.values()
):
    raise ValueError("Unexpected claim that a workforce question is answered")

content = """# Persona 3 NME + WCM Integration — Phase 3 Log

## Purpose
Translate unresolved Persona 3 workforce questions into concrete
external-data requirements and distinguish confirmed CME context
from workforce conclusions requiring new evidence.

## Inputs
- Phase 2 question coverage matrix: Q1–Q3.
- Phase 2 citable evidence links: six NME aggregate observations and
  four WCM Australian organisation observations.
- NME and WCM mapping/review backlogs: industry classification,
  geography, overlap and comparability remain unresolved.

## Outputs
- `outputs/phase3_external_data_requirements.csv`: 12 work items with
  required fields, preferred grain, geography, usability checks,
  fallback and Q1–Q3 relevance. All remain TO_SOURCE_AND_VALIDATE.
- `outputs/phase3_confirmed_insights_and_open_decisions.csv`: five
  descriptive CME-side findings, each tied to existing evidence
  links, an unsupported workforce decision and external work items.

## Checks
- All 12 requirement IDs and five insight IDs are unique.
- Each insight references existing Phase 2 evidence and valid external
  requirement IDs; every insight records a decision boundary.
- All question rows remain PARTIAL_CONTEXT_ONLY; this means
  contextual CME evidence, not a confirmed occupation-shortage answer.

## Interpretation
- NME reports industry and state CME scale and observed Top 100
  industry x state turnover; WCM adds selected Australian ranked
  organisation examples and global ranking context.
- No occupation shortage, projected demand, shortage driver, count
  of affected CMEs, geographic shortage overlap or BCCM workforce
  initiative priority was derived.
- NME and WCM labels, periods, populations, currencies and employee
  definitions remain separate until mapping and comparability checks.

## Next phase
Create two concise team-facing integration deliverables: one brief
with question-by-question current answers, evidence, limits and
external handoff; and one evidence Master linking those claims to
source records and required follow-up data. Validate before sharing.
"""

log_dir.mkdir(parents=True, exist_ok=True)
log_path.write_text(content, encoding="utf-8")

print("INTEGRATION PHASE 3 CHECKS: PASS")
print("EXTERNAL DATA REQUIREMENTS: 12")
print("CONFIRMED DESCRIPTIVE INSIGHTS: 5")
print("ALL Q1-Q3 WORKFORCE DECISIONS: unresolved")
print(f"LOG CREATED: {log_path}")

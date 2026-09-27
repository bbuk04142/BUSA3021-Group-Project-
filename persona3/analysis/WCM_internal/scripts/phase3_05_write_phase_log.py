from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
persona_dir = analysis_dir.parents[1]
feasibility_path = (
    persona_dir / "WCM" / "feasibility_results"
    / "wcm_persona3_question_feasibility_summary.csv"
)
master_path = (
    persona_dir / "WCM" / "analysis_package" / "data"
    / "wcm_persona3_analysis_master.csv"
)
register_path = (
    analysis_dir / "outputs" / "phase3_wcm_question_evidence_register.csv"
)
backlog_path = (
    analysis_dir / "outputs"
    / "phase3_wcm_nme_integration_review_backlog.csv"
)
log_dir = analysis_dir / "logs"
log_path = log_dir / "03_WCM_Internal_Analysis_Phase3_Log.md"

if log_path.exists():
    raise FileExistsError(f"Phase 3 log already exists: {log_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

feasibility = {
    row["question_id"].strip(): row
    for row in read_csv(feasibility_path)
}
master = read_csv(master_path)
register = read_csv(register_path)
backlog = read_csv(backlog_path)

if len(feasibility) != 3 or len(master) != 339:
    raise ValueError("Unexpected feasibility or WCM Master size")
if len(register) != 3 or len(backlog) != 19:
    raise ValueError("Unexpected Phase 3 output row count")

for row in register:
    question = row["Question_ID"].strip()
    if question not in feasibility:
        raise ValueError(f"Unknown question: {question}")
    source = feasibility[question]
    if row["WCM_Feasibility"].strip() != source["overall_wcm_feasibility"].strip():
        raise ValueError(f"Feasibility changed for {question}")
    if row["Can_WCM_Answer_Alone"].strip() != "NO":
        raise ValueError(f"Unsupported standalone answer for {question}")
    if row["WCM_Critical_Gaps"].strip() != source["critical_wcm_gaps"].strip():
        raise ValueError(f"Critical gaps changed for {question}")
    if row["External_Data_Priority"].strip() != source["external_data_priority"].strip():
        raise ValueError(f"External data priority changed for {question}")

if {row["Question_ID"] for row in register} != {"Q1", "Q2", "Q3"}:
    raise ValueError("Missing or duplicate question in register")

types = Counter(row["Review_Type"].strip() for row in backlog)
expected_types = {
    "Industry classification": 10,
    "Australian organisation overlap": 3,
    "Comparability": 6,
}
if types != expected_types:
    raise ValueError(f"Unexpected review types: {types}")
if len({row["Review_ID"].strip() for row in backlog}) != 19:
    raise ValueError("Missing or duplicate backlog Review_ID")

wcm_activities = {
    row["economic_activity_standardised"].strip() for row in master
}
reviewed_activities = {
    row["WCM_Value_Or_Issue"].strip()
    for row in backlog
    if row["Review_Type"].strip() == "Industry classification"
}
if reviewed_activities != wcm_activities:
    raise ValueError("Industry review entries do not cover WCM activities")

wcm_australian_names = {
    row["organisation_name"].strip()
    for row in master
    if row["country_standardised"].strip() == "Australia"
}
reviewed_names = {
    row["WCM_Value_Or_Issue"].strip()
    for row in backlog
    if row["Review_Type"].strip() == "Australian organisation overlap"
}
if reviewed_names != wcm_australian_names:
    raise ValueError("Organisation review entries do not cover Australian rows")

for row in backlog:
    expected = {
        "Industry classification": "UNMAPPED",
        "Australian organisation overlap": "NOT_CHECKED",
        "Comparability": "REQUIRES_REVIEW",
    }[row["Review_Type"].strip()]
    if row["Status"].strip() != expected:
        raise ValueError(f"Unexpected status: {row['Review_ID']}")

content = """# WCM Persona 3 Internal Analysis — Phase 3 Log

## Purpose
Connect validated WCM internal observations to Persona 3 Q1–Q3 and
record the decisions still needed before NME/WCM integration.

## Inputs
- WCM analysis Master: 339 organisation rows.
- Existing WCM feasibility summary: Q1 PARTIAL, Q2 MISSING, Q3 PARTIAL.
- Phase 2 outputs: three Australian examples and ten global
  economic-activity coverage rows.
- NME final Master was inspected for grain and label comparison only.

## Outputs and checks
- `outputs/phase3_wcm_question_evidence_register.csv`: one row per
  Persona 3 question; three rows checked against the original WCM
  feasibility summary. WCM alone answers none of the questions.
- `outputs/phase3_wcm_nme_integration_review_backlog.csv`: 19 entries:
  ten WCM industry labels UNMAPPED; three Australian organisation
  overlaps NOT_CHECKED; six comparability issues REQUIRES_REVIEW.
- All ten WCM activity labels and all three Australian organisation
  names in the backlog match the WCM Master.

## Findings for decision-making
- Q1: WCM supplies three Australian ranked organisation examples and
  broad sector/economic context, but no Australian state, shortage or
  projected workforce-demand evidence.
- Q2: WCM supplies broad sector context but no occupation, shortage,
  training, suitability or retention-driver evidence.
- Q3: WCM supplies limited organisation/country context but cannot
  identify Australian state overlap, shortage severity or the count
  of potentially affected Australian CMEs.

## Integration controls
- No NME-to-WCM industry classification crosswalk was approved.
  Exact text overlap does not establish equivalent categories.
- No organisation-level NME/WCM identity match was claimed.
- WCM organisation-level global rankings and NME Australian
  aggregate observations must retain their own coverage and grain.
- Different periods, currencies, employee definitions and turnover
  definitions need explicit review before any quantitative comparison.
- The WCM GDP-per-capita ranking ratio is not GDP contribution.

## Next phase
Prepare a concise team-facing WCM analysis Master and a single
question-by-question brief. Validate both against the original WCM
Master, Phase 2 outputs and existing feasibility results.
"""

log_dir.mkdir(parents=True, exist_ok=True)
log_path.write_text(content, encoding="utf-8")

print("PHASE 3 CHECKS: PASS")
print("QUESTION EVIDENCE ROWS: 3")
print("INTEGRATION REVIEW ROWS: 19")
print(f"LOG CREATED: {log_path}")

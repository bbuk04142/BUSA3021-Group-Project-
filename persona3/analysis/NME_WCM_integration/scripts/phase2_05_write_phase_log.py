from collections import Counter
from decimal import Decimal
from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
integration_dir = Path(__file__).resolve().parents[1]
analysis_root = integration_dir.parent
matrix_path = integration_dir / "outputs" / "phase2_question_coverage_matrix.csv"
links_path = integration_dir / "outputs" / "phase2_citable_evidence_links.csv"
nme_path = (
    analysis_root / "NME_internal" / "final_delivery"
    / "NME_Persona3_Analysis_Master.csv"
)
wcm_path = (
    analysis_root / "WCM_internal" / "final_delivery"
    / "WCM_Persona3_Analysis_Master.csv"
)
nme_register_path = (
    analysis_root / "NME_internal" / "outputs"
    / "phase4_question_evidence_register.csv"
)
wcm_register_path = (
    analysis_root / "WCM_internal" / "outputs"
    / "phase3_wcm_question_evidence_register.csv"
)
log_dir = integration_dir / "logs"
log_path = log_dir / "02_NME_WCM_Integration_Phase2_Log.md"

if log_path.exists():
    raise FileExistsError(f"Phase 2 log already exists: {log_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

matrix = read_csv(matrix_path)
links = read_csv(links_path)
nme = {row["Record_ID"]: row for row in read_csv(nme_path)}
wcm = {row["Analysis_Record_ID"]: row for row in read_csv(wcm_path)}
nme_register = read_csv(nme_register_path)
wcm_register = {
    row["Question_ID"]: row for row in read_csv(wcm_register_path)
}

if len(matrix) != 3 or len(links) != 10:
    raise ValueError("Unexpected Phase 2 output row count")
if {row["Question_ID"] for row in matrix} != {"Q1", "Q2", "Q3"}:
    raise ValueError("Missing or duplicate question")
if len({row["Evidence_Link_ID"] for row in links}) != 10:
    raise ValueError("Duplicate evidence link ID")

nme_question_counts = Counter(row["Question"] for row in nme_register)
if nme_question_counts != {"Q1": 3, "Q2": 2, "Q3": 4}:
    raise ValueError("NME question coverage changed")

for row in matrix:
    question = row["Question_ID"]
    source = wcm_register[question]
    if int(row["NME_Evidence_Entries"]) != nme_question_counts[question]:
        raise ValueError(f"NME evidence count mismatch: {question}")
    if row["WCM_Feasibility"] != source["WCM_Feasibility"]:
        raise ValueError(f"WCM feasibility mismatch: {question}")
    if row["WCM_Critical_Gaps"] != source["WCM_Critical_Gaps"]:
        raise ValueError(f"WCM gaps mismatch: {question}")
    if row["Question_Answer_Status"] != "PARTIAL_CONTEXT_ONLY":
        raise ValueError(f"Unsupported answer status: {question}")
    if not row["Unresolved_Decision"].strip():
        raise ValueError(f"Missing unresolved decision: {question}")

for link in links:
    source_name = link["Source"]
    record_id = link["Source_Record_ID"]
    if source_name == "NME":
        if record_id not in nme:
            raise ValueError(f"Missing NME source ID: {record_id}")
        original = nme[record_id]
        expected_value = original["Value"]
        expected_metric = original["Metric"]
        expected_period = original["Period"]
        expected_unit = original["Unit"]
        expected_page = original["Source_Page"]
    elif source_name == "WCM":
        if record_id not in wcm:
            raise ValueError(f"Missing WCM source ID: {record_id}")
        original = wcm[record_id]
        expected_value = original["Value"]
        expected_metric = original["Metric"]
        expected_period = original["Measure_Period"]
        expected_unit = original["Unit"]
        expected_page = original["Source_PDF_Page"]
    else:
        raise ValueError(f"Unknown source: {source_name}")

    if (
        Decimal(link["Value"]) != Decimal(expected_value)
        or link["Metric"] != expected_metric
        or link["Period"] != expected_period
        or link["Unit"] != expected_unit
        or Decimal(link["Source_PDF_Page"]) != Decimal(expected_page)
    ):
        raise ValueError(f"Evidence provenance mismatch: {record_id}")

if Counter(row["Source"] for row in links) != {"NME": 6, "WCM": 4}:
    raise ValueError("Unexpected source mix")

content = """# Persona 3 NME + WCM Integration — Phase 2 Log

## Purpose
Bring the two completed internal analyses together at the Persona 3
question level while retaining their separate grains and scopes.

## Inputs
- NME final analysis Master: 102 observations.
- WCM final analysis Master: 83 observations.
- NME question evidence register: Q1 3 entries, Q2 2, Q3 4.
- WCM question evidence register: Q1 PARTIAL, Q2 MISSING,
  Q3 PARTIAL; none of the questions is answered by WCM alone.

## Outputs
- `outputs/phase2_question_coverage_matrix.csv`: one row per question,
  separating supported CME-side context from unresolved workforce
  decisions and external-data needs.
- `outputs/phase2_citable_evidence_links.csv`: ten selected observations
  with source Master IDs, values, units, periods and PDF pages:
  six NME aggregate values and four WCM organisation values.

## Validation
- Three question rows, ten unique evidence-link IDs.
- Question coverage reconciled with both existing evidence registers.
- All ten linked values, metrics, units, periods and source pages
  reconciled with their original final analysis Masters.

## Decision boundary
- Q1 has CME economic and organisation-scale context, but combined
  Australian workforce pressure remains unanswered.
- Q2 has industry labels only; no occupation risk or shortage-driver
  conclusion is supported. PARTIAL_CONTEXT_ONLY means context, not
  a partial answer to the occupation or driver question.
- Q3 has sector/state CME context, but no defensible BCCM workforce
  priority or number of affected organisations.
- The two datasets were not numerically pooled, mapped by unverified
  labels, or turned into a workforce-pressure score.

## Next phase
Specify the precise external workforce datasets, variables and
classification/period checks required for Q1–Q3; distinguish
confirmed descriptive insight from hypotheses requiring new data.
"""

log_dir.mkdir(parents=True, exist_ok=True)
log_path.write_text(content, encoding="utf-8")

print("INTEGRATION PHASE 2 CHECKS: PASS")
print("QUESTION COVERAGE ROWS: 3")
print("CITABLE EVIDENCE LINKS: 10")
print("SOURCE MASTER VALUE AND PROVENANCE MATCH: 10/10")
print(f"LOG CREATED: {log_path}")

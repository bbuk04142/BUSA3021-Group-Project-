import csv
import hashlib
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
results = analysis / "outputs/analysis"
logs = analysis / "logs"
handover = analysis / "handover"

draft_paths = {
    "Q1": results / "phase6_10_q1_answer_draft.md",
    "Q2": results / "phase6_17_q2_answer_and_visual_plan.md",
    "Q3": results / "phase6_22_q3_answer_and_visual_plan.md",
}
log_paths = [
    logs / "phase6_q1_analysis_and_evidence_review.md",
    logs / "phase6_q2_analysis_and_evidence_review.md",
    logs / "phase6_q3_recommendation_and_evidence_review.md",
]
actions_path = results / "phase6_20_q3_recommendation_actions.csv"
q2_path = results / "phase6_15_q2_national_evidence_comparison.csv"
validation_path = (
    analysis / "outputs/diagnostics"
    / "phase6_25_integrated_source_preservation.txt"
)
output = handover / "Persona3_Integrated_Analysis_Summary.md"

paths = list(draft_paths.values()) + log_paths + [
    actions_path, q2_path, validation_path
]
for path in paths:
    if not path.is_file():
        raise FileNotFoundError(f"Required input missing: {path}")

before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

drafts = {
    question: path.read_text(encoding="utf-8-sig")
    for question, path in draft_paths.items()
}
log_texts = [
    path.read_text(encoding="utf-8-sig") for path in log_paths
]
if any(not text.strip() for text in list(drafts.values()) + log_texts):
    raise ValueError("Empty answer draft or checkpoint log")

validation = validation_path.read_text(encoding="utf-8-sig")
for marker in [
    "FIELD DIFFERENCES: 0",
    "INPUT FILES CHANGED: 0",
    "INTEGRATED SOURCE PRESERVATION: PASSED",
]:
    if marker not in validation:
        raise ValueError(f"Missing prior validation marker: {marker}")

def read_rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)):
            raise ValueError(f"Duplicate columns: {path.name}")
        if not set(required).issubset(headers):
            raise ValueError(f"Required columns missing: {path.name}")
        rows = list(reader)
    if any(None in row or any(value is None for value in row.values())
           for row in rows):
        raise ValueError(f"Malformed CSV: {path.name}")
    return rows

actions = read_rows(actions_path, [
    "Recommendation_ID", "Recommended_Action", "Occupation_Count",
    "Proposed_Partner_Types", "Decision_Gate",
    "Proposed_Success_Measures", "Evidence_Boundary",
    "Recommendation_Status", "Cost_And_Feasibility_Status",
    "Partner_Commitment_Status", "Outcome_Target_Status",
])
q2_rows = read_rows(q2_path, [
    "ANZSCO_v13_Unit_Group", "Q2_Analyst_Review_Type"
])

expected_ids = {"Q3-A01", "Q3-A02", "Q3-A03", "Q3-A04", "Q3-A05"}
if len(actions) != 5 or {
    row["Recommendation_ID"] for row in actions
} != expected_ids:
    raise ValueError("Unexpected recommendation scope")
if len(q2_rows) != 39 or len({
    row["ANZSCO_v13_Unit_Group"] for row in q2_rows
}) != 39:
    raise ValueError("Unexpected Q2 occupation scope")

statuses = {
    "Recommendation_Status": "ANALYST_PROPOSAL_PENDING_FINAL_SYNTHESIS",
    "Cost_And_Feasibility_Status": "NOT_ESTABLISHED",
    "Partner_Commitment_Status": "NOT_CONFIRMED",
    "Outcome_Target_Status": "NO_NUMERIC_TARGET_SET",
}
for row in actions:
    if any(row[field] != value for field, value in statuses.items()):
        raise ValueError("Unexpected recommendation status")

def section(text, heading):
    lines = text.splitlines()
    if lines.count(heading) != 1:
        raise ValueError(f"Expected one section: {heading}")
    start = lines.index(heading) + 1
    end = next(
        (index for index in range(start, len(lines))
         if lines[index].startswith("## ")),
        len(lines),
    )
    content = "\n".join(lines[start:end]).strip()
    if not content:
        raise ValueError(f"Empty section: {heading}")
    return content

answers = {
    "Q1": section(drafts["Q1"], "## Proposed answer"),
    "Q2": section(drafts["Q2"], "## Proposed answer"),
    "Q3": section(drafts["Q3"], "## Draft answer"),
}

def relative_link(path):
    return "../" + path.relative_to(analysis).as_posix()

parts = [
    "# Persona 3 — Integrated analysis summary",
    "",
    "Status: INTEGRATED_DRAFT_PENDING_CONTENT_REVIEW.",
    "Power BI implementation and validation: PENDING.",
    "",
    "## Purpose and decision scope",
    "",
    (
        "This summary supports Maya, the CME Workforce Development Adviser, "
        "in deciding which workforce issues and partnership directions "
        "BCCM should investigate within five selected CME sectors."
    ),
    "",
    (
        "The analysis uses selected broad-industry occupation links. "
        "It does not cover every occupation or establish actual workforce "
        "exposure inside every CME organisation."
    ),
    "",
    "## Q1 — Which sectors and states show workforce pressure?",
    "",
    answers["Q1"],
    "",
    (
        "State advertisement levels and changes provide geographic context "
        "for employer investigation. They do not provide a continuous "
        "shortage-severity ranking. See the Q1 evidence table and full "
        "answer for baseline levels, changes and small-baseline cautions."
    ),
    "",
    "## Q2 — Which occupations create cross-sector risk, and why?",
    "",
    answers["Q2"],
    "",
    "## Q3 — Which priority partnerships should BCCM pursue?",
    "",
    answers["Q3"],
    "",
    "## How the three answers connect",
    "",
    (
        "Q1 identifies the shared transport workforce of agribusiness and "
        "wholesale as an investigation starting point while preserving "
        "the limits on combined sector-state ranking."
    ),
    "",
    (
        "Q2 identifies Truck Drivers as the sole selected shared national-S "
        "investigation candidate and retains its unresolved cause. "
        "Q3 therefore proposes a joint employer diagnostic before "
        "choosing an intervention."
    ),
    "",
    (
        "The ten shared NS occupations support parallel monitoring. "
        "Training and retention labels support conditional assessments, "
        "with actual CME employment and local causes requiring confirmation. "
        "Regional evidence and classification holds retain separate treatment."
    ),
    "",
    (
        "This connection is an analyst synthesis. Structured source checks "
        "support the retained evidence, but do not independently prove "
        "that the proposed action sequence is optimal."
    ),
    "",
    "## Proposed BCCM actions and decision gates",
    "",
]

detail_fields = [
    ("Recommended_Action", "Action"),
    ("Occupation_Count", "Selected occupation count"),
    ("Proposed_Partner_Types", "Proposed partner types"),
    ("Decision_Gate", "Condition before implementation"),
    ("Proposed_Success_Measures", "Proposed evaluation measures"),
    ("Evidence_Boundary", "Evidence limit"),
]

for row in sorted(actions, key=lambda item: item["Recommendation_ID"]):
    parts.extend([f"### {row['Recommendation_ID']}", ""])
    for field, label in detail_fields:
        parts.append(f"- **{label}:** {row[field]}")
    parts.append("")

parts.extend([
    "## Coverage retained outside the recommendation shortlist",
    "",
    (
        "The full Q2 comparison retains 39 occupations. The five Q3 action "
        "groups cover 18 distinct occupations. The remaining 21 consist "
        "of 17 selected-occupation monitoring cases and four official-coverage "
        "review cases. They remain in the evidence base."
    ),
    "",
    "## Interpretation limits",
    "",
    "- Broad-industry links are not confirmed employment within CME organisations.",
    "- Motoring uses a composite proxy and requires employer-level relevance checks.",
    "- Official shortage ratings, advertisements and projections measure different things.",
    "- Advertisement decline does not prove that a shortage has been resolved.",
    "- Positive employment projections do not establish a current shortage.",
    "- Uncertain driver evidence does not identify an intervention cause.",
    "- Regional R, classification HOLD and missing coverage must remain distinct from NS.",
    "- National organisation totals are context, not actual affected-employer counts.",
    "- Missing Top100 reporting is not evidence of zero employer presence.",
    "- Programme cost, feasibility, partner participation and effectiveness are unconfirmed.",
    "- Proposed measures are not achieved outcomes; numeric targets have not been set.",
    "",
    "## WCM treatment",
    "",
    (
        "The original delivery includes a separate WCM organisation-context "
        "table. It was included in the input profiling, but it is not used "
        "to calculate Australian workforce-pressure measures in this summary. "
        "No WCM-based employer exposure or partnership-effect claim is made."
    ),
    "",
    "## Data and validation basis",
    "",
    (
        "Phase 6-24 read the six original delivery CSVs, six analysis-result "
        "CSVs and three answer drafts, and checked four input/output key sets."
    ),
    "",
    (
        "Phase 6-25 reported 41,292 field comparisons with zero differences "
        "across retained source fields and selected Q3/Q2 shared evidence. "
        "It also confirmed recommendation group coverage."
    ),
    "",
    (
        "These comparisons include repeated checks along the processing chain. "
        "They are not 41,292 independent source observations. They do not "
        "recalculate every added measure or establish external source accuracy."
    ),
    "",
    (
        "Checkpoint logs document earlier work and its limits. Their pending "
        "statuses refer to the time each log was written. This summary remains "
        "a draft awaiting integrated content review."
    ),
    "",
    "## Evidence files for the team",
    "",
])

evidence_files = [
    ("Q1 answer and state detail", draft_paths["Q1"]),
    ("Q1 sector-state comparison",
     results / "phase6_06_q1_sector_state_comparison.csv"),
    ("Q1 occupation-state advertisement detail",
     results / "phase6_05_q1_detail_with_ivi_yoy.csv"),
    ("Q2 answer and visual plan", draft_paths["Q2"]),
    ("Q2 full occupation comparison", q2_path),
    ("Q3 answer and visual plan", draft_paths["Q3"]),
    ("Q3 action table", actions_path),
]
for label, path in evidence_files:
    if not path.is_file():
        raise FileNotFoundError(path)
    parts.append(f"- {label}: [{path.name}]({relative_link(path)})")

parts.extend(["", "### Checkpoint records", ""])
for path in log_paths:
    parts.append(f"- [{path.name}]({relative_link(path)})")

parts.extend([
    "",
    "## Next delivery steps",
    "",
    "1. Review this integrated draft against its source answers and evidence.",
    "2. Resolve any narrative inconsistencies and finalise the handover summary.",
    "3. Prepare the Power BI data guide with table grain, relationships and aggregation rules.",
    "4. Implement and verify the Power BI model, measures, filters and visuals.",
    "",
    (
        "The integrated answer is one document. Power BI data will remain "
        "separate tables where their row units differ; the model is not yet implemented."
    ),
])

text = "\n".join(parts).rstrip() + "\n"
handover.mkdir(parents=True, exist_ok=True)
output.write_text(text, encoding="utf-8-sig")

if output.read_text(encoding="utf-8-sig") != text:
    raise ValueError("Integrated summary write/read mismatch")

for question, answer in answers.items():
    if answer not in text:
        raise ValueError(f"Source answer missing: {question}")

copied = 0
for row in actions:
    for field, label in detail_fields:
        if f"- **{label}:** {row[field]}" not in text:
            raise ValueError(f"Action detail missing: {row['Recommendation_ID']} / {field}")
        copied += 1

for path, digest in before.items():
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input changed: {path.name}")

print(f"OUTPUT: {output}")
print("SOURCE ANSWER SECTIONS INCLUDED: 3")
print(f"CHECKPOINT LOGS READ: {len(log_paths)}")
print(f"RECOMMENDATION SECTIONS: {len(actions)}")
print(f"ACTION DETAIL PRESENCE CHECKS: {copied}")
print("INPUT FILES CHANGED: 0")
print("WRITE/READ CHECK: PASSED")
print("ISSUES: 0")
print("INTEGRATED SUMMARY PREPARATION: PASSED")
print("STATUS: INTEGRATED_DRAFT_PENDING_CONTENT_REVIEW")
print("POWER BI DATA GUIDE: PENDING")
print(
    "BOUNDARY: Source-section inclusion and output integrity were checked. "
    "Integrated narrative reasoning requires a separate content review."
)

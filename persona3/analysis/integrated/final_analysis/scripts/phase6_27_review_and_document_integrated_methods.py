import csv
import hashlib
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
results = analysis / "outputs/analysis"
summary_path = analysis / "handover/Persona3_Integrated_Analysis_Summary.md"
q2_path = results / "phase6_15_q2_national_evidence_comparison.csv"
actions_path = results / "phase6_20_q3_recommendation_actions.csv"

draft_specs = [
    (results / "phase6_10_q1_answer_draft.md", "## Proposed answer"),
    (results / "phase6_17_q2_answer_and_visual_plan.md", "## Proposed answer"),
    (results / "phase6_22_q3_answer_and_visual_plan.md", "## Draft answer"),
]
record_paths = [
    analysis / "logs/phase6_q1_analysis_and_evidence_review.md",
    analysis / "logs/phase6_q2_analysis_and_evidence_review.md",
    analysis / "logs/phase6_q3_recommendation_and_evidence_review.md",
    analysis / "logs/phase6_03_ivi_calculation_specification.md",
    analysis / "outputs/diagnostics/phase6_25_integrated_source_preservation.txt",
]

source_paths = [q2_path, actions_path] + [
    path for path, _ in draft_specs
] + record_paths

for path in source_paths + [summary_path]:
    if not path.is_file():
        raise FileNotFoundError(f"Required file missing: {path}")

before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in source_paths
}
summary = summary_path.read_text(encoding="utf-8-sig")

for path in record_paths:
    if not path.read_text(encoding="utf-8-sig").strip():
        raise ValueError(f"Empty record: {path.name}")

def read_rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)):
            raise ValueError(f"Duplicate columns: {path.name}")
        if not set(required).issubset(headers):
            raise ValueError(f"Missing required columns: {path.name}")
        rows = list(reader)
    if any(None in row or any(value is None for value in row.values())
           for row in rows):
        raise ValueError(f"Malformed CSV: {path.name}")
    return rows

q2 = read_rows(q2_path, [
    "ANZSCO_v13_Unit_Group", "Q2_Analyst_Review_Type",
    "Q2_Driver_Interpretation",
    "National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08",
    "National_Growth_2025_2035",
])
actions = read_rows(actions_path, [
    "Recommendation_ID", "Occupation_Codes", "Occupation_Count",
    "Recommended_Action", "Proposed_Partner_Types", "Decision_Gate",
    "Proposed_Success_Measures", "Evidence_Boundary",
])

lookup = {row["ANZSCO_v13_Unit_Group"]: row for row in q2}
if len(q2) != 39 or len(lookup) != 39:
    raise ValueError("Unexpected Q2 occupation coverage")
if len(actions) != 5 or {
    row["Recommendation_ID"] for row in actions
} != {"Q3-A01", "Q3-A02", "Q3-A03", "Q3-A04", "Q3-A05"}:
    raise ValueError("Unexpected action coverage")

def section(path, heading):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if lines.count(heading) != 1:
        raise ValueError(f"Unexpected section: {path.name} / {heading}")
    start = lines.index(heading) + 1
    end = next(
        (i for i in range(start, len(lines))
         if lines[i].startswith("## ")),
        len(lines),
    )
    content = "\n".join(lines[start:end]).strip()
    if not content:
        raise ValueError(f"Empty answer section: {path.name}")
    return content

for path, heading in draft_specs:
    if section(path, heading) not in summary:
        raise ValueError(f"Source answer not preserved: {path.name}")

shared = [
    row for row in q2
    if row["Q2_Analyst_Review_Type"] == "SHARED_SHORTAGE_INVESTIGATION"
]
if [row["ANZSCO_v13_Unit_Group"] for row in shared] != ["7331"]:
    raise ValueError("Unexpected shared-shortage scope")
if lookup["7331"]["Q2_Driver_Interpretation"] != "CAUSE_UNRESOLVED":
    raise ValueError("Truck Driver cause is not retained as unresolved")

truck = lookup["7331"]
yoy = Decimal(
    truck["National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08"]
)
projection = Decimal(truck["National_Growth_2025_2035"])
if not yoy.is_finite() or not projection.is_finite():
    raise ValueError("Non-finite Truck Driver evidence")
for displayed in [f"{yoy:+.2%}", f"{projection:+.2%}"]:
    if displayed not in summary:
        raise ValueError(f"Displayed Truck Driver figure missing: {displayed}")

monitoring = [
    row for row in q2
    if row["Q2_Analyst_Review_Type"] == "SHARED_OCCUPATION_DEMAND_MONITORING"
]
if len(monitoring) != 10:
    raise ValueError("Unexpected shared monitoring count")
for row in monitoring:
    value = Decimal(row["National_Growth_2025_2035"])
    if not value.is_finite() or value <= 0:
        raise ValueError("Positive monitoring projection condition failed")

codes = []
action_fields = [
    "Recommended_Action", "Occupation_Count", "Proposed_Partner_Types",
    "Decision_Gate", "Proposed_Success_Measures", "Evidence_Boundary",
]
for row in actions:
    for field in action_fields:
        if not row[field].strip() or row[field] not in summary:
            raise ValueError(
                f"Action detail not preserved: {row['Recommendation_ID']} / {field}"
            )
    codes.extend(
        code.strip() for code in row["Occupation_Codes"].split(";")
        if code.strip()
    )

if len(codes) != 18 or len(set(codes)) != 18:
    raise ValueError("Unexpected action occupation scope")

remaining = [row for row in q2 if row["ANZSCO_v13_Unit_Group"] not in codes]
categories = {}
for row in remaining:
    key = row["Q2_Analyst_Review_Type"]
    categories[key] = categories.get(key, 0) + 1
if categories != {
    "SELECTED_OCCUPATION_MONITORING": 17,
    "OFFICIAL_COVERAGE_REVIEW": 4,
}:
    raise ValueError("Unexpected remaining occupation categories")

method = """## How the files were prepared and analysed

### Original analysis-ready delivery

Phase 6 starts from six previously prepared delivery CSVs: sector-state
context, sector-occupation-state detail, occupation summary, occupation-state
evidence, candidate-state evidence and separate WCM organisation context.

The preceding workflow collected, structured, cleaned, validated and integrated
evidence into these tables. This handover describes that workflow at a high
level; it does not independently re-audit all earlier extraction and cleaning
steps. Earlier preparation scripts and logs remain the supporting record.

The original six CSVs are inputs. The later analysis CSVs store calculations,
comparisons, analyst annotations, recommendations or selected claim reviews.

### Q1 method

- Retain CME sector and state scale as separately labelled context.
- Join occupation-state advertisement changes to selected sector links.
- Compare retained shortage interpretation and coverage across the selected lists.
- Present baseline levels, latest levels, absolute changes and percentage changes.
- Avoid a combined sector-state severity score or repeated-total aggregation.

### Advertisement change method

- Compare August 2025 with August 2026 three-month advertisement moving averages.
- Absolute change equals latest level minus baseline level.
- Growth fraction equals absolute change divided by baseline when baseline is positive.
- A stored fraction of 0.10 means 10 percent.
- Keep percentage growth blank for a zero baseline or unavailable input.
- Use retained national AUST observations for national change.
- Do not calculate national change by averaging state percentage changes.
- Keep stored calculation precision; round only displayed values.

### Q2 method

- Review all 39 selected occupations and their broad-sector links.
- Separate shared national-S investigation from shared NS monitoring.
- Retain regional R, classification holds and official-coverage review separately.
- Compare advertisement movement and 2025-2035 employment projections as separate measures.
- Treat training and retention labels as hypotheses requiring CME confirmation.
- Retain Uncertain causes without assigning a specific intervention cause.

### Q3 method

- Compare the retained candidate shortlist with reviewed Q2 evidence.
- Include relevant additional training, retention and classification-review groups.
- Prepare five proposed actions with partner types, gates and evaluation measures.
- Require actual employer relevance and feasibility checks before implementation.
- Keep analyst sequencing separate from an official severity or investment ranking.

### Integrated document preparation

Python reads the three answer drafts, recommendation table and checkpoint records.
It copies the answer sections and action details into this document and adds an
analyst synthesis explaining how Q1, Q2 and Q3 connect.

This is a narrative handover document, not a merged Power BI fact table.
Different data grains will remain separate in the dashboard model.

### Validation performed and its limits

- Earlier Phase 6 checks address key coverage, calculation consistency,
  source fidelity and selected claim conditions.
- Phase 6-24 checks input structures and four input/output key sets.
- Phase 6-25 compares retained source fields and selected shared evidence:
  41,292 comparisons, zero differences in the reported run.
- Phase 6-26 checks source-answer inclusion, action-detail presence and write/read integrity.
- Phase 6-27 checks copied answer sections, selected numerical claims,
  occupation coverage and action-detail preservation before adding this method section.
- Input hashes detect changes during each applicable inspection.
- Data agreement does not independently approve analyst reasoning or establish
  employer exposure, programme feasibility, causality or intervention effectiveness.

The full integrated narrative remains subject to content review.
"""

heading = "## How the files were prepared and analysed"
anchor = "## Evidence files for the team"

if summary.count(anchor) != 1:
    raise ValueError("Expected one evidence-files section")

if heading in summary:
    if summary.count(heading) != 1:
        raise ValueError("Duplicate methodology sections")
    start = summary.index(heading)
    end = summary.index(anchor)
    if start >= end:
        raise ValueError("Unexpected methodology section position")
    updated = summary[:start] + method.rstrip() + "\n\n" + summary[end:]
else:
    updated = summary.replace(anchor, method.rstrip() + "\n\n" + anchor, 1)

for path, digest in before.items():
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Source changed: {path.name}")

summary_path.write_text(updated, encoding="utf-8-sig")
if summary_path.read_text(encoding="utf-8-sig") != updated:
    raise ValueError("Updated summary write/read mismatch")

print(f"UPDATED: {summary_path}")
print("SOURCE ANSWER SECTIONS CHECKED: 3")
print("TRUCK DRIVER DISPLAYED FIGURES CHECKED: 2")
print("SHARED MONITORING PROJECTIONS CHECKED: 10")
print("RECOMMENDATION DETAIL CHECKS: 30")
print("ACTION OCCUPATIONS: 18")
print("REMAINING Q2 OCCUPATIONS: 21")
print("METHOD SECTION: ADDED OR REFRESHED")
print("SOURCE FILES CHANGED: 0")
print("HANDOVER SUMMARY UPDATED: 1")
print("WRITE/READ CHECK: PASSED")
print("ISSUES: 0")
print("INTEGRATED METHODS AND SELECTED EVIDENCE REVIEW: PASSED")
print("STATUS: INTEGRATED_DRAFT_PENDING_CONTENT_REVIEW")
print(
    "BOUNDARY: Selected evidence conditions and source inclusion were checked. "
    "This does not exhaustively validate the narrative or independently "
    "re-audit pre-Phase-6 data preparation."
)

import csv
import hashlib
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"

source = analysis / "outputs/analysis/phase6_20_q3_recommendation_actions.csv"
output = analysis / "outputs/analysis/phase6_22_q3_answer_and_visual_plan.md"

before = hashlib.sha256(source.read_bytes()).hexdigest()

with source.open(encoding="utf-8-sig", newline="") as handle:
    reader = csv.DictReader(handle)
    headers = reader.fieldnames or []
    if len(headers) != len(set(headers)):
        raise ValueError("Duplicate source column names")
    actions = list(reader)

required = {
    "Recommendation_ID", "Analyst_Action_Priority",
    "Occupation_Codes", "Occupation_Count", "Linked_Sector_Context",
    "Recommended_Action", "Priority_Rationale", "Supporting_Evidence",
    "Proposed_Partner_Types", "Geographic_Approach", "Decision_Gate",
    "Proposed_Success_Measures", "Evidence_Boundary", "Evidence_File",
    "Recommendation_Status", "Cost_And_Feasibility_Status",
    "Partner_Commitment_Status", "Outcome_Target_Status",
}
if not required.issubset(headers):
    raise ValueError(f"Missing columns: {sorted(required - set(headers))}")
if any(None in row or any(value is None for value in row.values())
       for row in actions):
    raise ValueError("Malformed recommendation CSV")

lookup = {row["Recommendation_ID"]: row for row in actions}
expected_ids = {"Q3-A01", "Q3-A02", "Q3-A03", "Q3-A04", "Q3-A05"}
if len(actions) != 5 or set(lookup) != expected_ids:
    raise ValueError("Unexpected recommendation IDs or duplicates")

expected_status = {
    "Recommendation_Status": "ANALYST_PROPOSAL_PENDING_FINAL_SYNTHESIS",
    "Cost_And_Feasibility_Status": "NOT_ESTABLISHED",
    "Partner_Commitment_Status": "NOT_CONFIRMED",
    "Outcome_Target_Status": "NO_NUMERIC_TARGET_SET",
}
for row in actions:
    for field, value in expected_status.items():
        if row[field] != value:
            raise ValueError(f"{row['Recommendation_ID']}: unexpected {field}")
    for field in required:
        if not row[field].strip():
            raise ValueError(f"{row['Recommendation_ID']}: empty {field}")

headings = {
    "Q3-A01": "First shared diagnostic: Truck Drivers",
    "Q3-A02": "Parallel monitoring: ten shared NS occupations",
    "Q3-A03": "Conditional training partnership assessment",
    "Q3-A04": "Conditional retention partnership assessment",
    "Q3-A05": "Classification prerequisite: Technical Sales Representatives",
}

sections = [
    "# Persona 3 — Q3 answer draft and visual plan",
    "",
    "Status: ANSWER_DRAFT_PENDING_FINAL_SYNTHESIS.",
    "Power BI implementation: PENDING.",
    "No new external search was undertaken in this step.",
    "",
    "## Question",
    "",
    "Which priority partnerships should BCCM pursue?",
    "",
    "## Draft answer",
    "",
    (
        "BCCM should first convene agribusiness and wholesale CME employers "
        "to investigate shared Truck Driver recruitment needs. Truck Drivers "
        "is the sole selected shared national-shortage investigation candidate. "
        "Its retained driver is Uncertain, so employers should confirm actual "
        "role use, recruitment difficulties and causes before choosing a "
        "training, recruitment or retention intervention."
    ),
    "",
    (
        "In parallel, BCCM should monitor the ten shared NS occupations "
        "with relevant employer workforce and recruitment teams. Their shared "
        "sector links and positive employment projections support workforce "
        "planning, but do not establish a current shortage."
    ),
    "",
    (
        "Training-provider partnerships should be assessed for the three "
        "long-training-gap occupations only where actual CME demand is "
        "confirmed. Employer-led retention partnerships should be assessed "
        "for the three retention-gap occupations after local employment and "
        "turnover causes are confirmed. Plant Operators requires a separate "
        "regional investigation. Technical Sales Representatives remains "
        "on classification hold before any occupation-wide shortage recommendation."
    ),
    "",
    (
        "These are proposed action directions within the selected evidence "
        "scope. They are not an official severity ranking or a demonstrated "
        "ranking of programme costs, benefits or effectiveness."
    ),
    "",
    "## Recommendation details",
    "",
]

copied_fields = [
    ("Analyst_Action_Priority", "Analyst action category"),
    ("Occupation_Codes", "Occupation codes"),
    ("Occupation_Count", "Occupation count"),
    ("Linked_Sector_Context", "Linked sector context"),
    ("Recommended_Action", "Recommended action"),
    ("Priority_Rationale", "Rationale"),
    ("Supporting_Evidence", "Supporting evidence"),
    ("Proposed_Partner_Types", "Proposed partner types"),
    ("Geographic_Approach", "Geographic approach"),
    ("Decision_Gate", "Decision gate"),
    ("Proposed_Success_Measures", "Proposed success measures"),
    ("Evidence_Boundary", "Evidence boundary"),
    ("Evidence_File", "Underlying evidence file"),
]

for action_id in sorted(expected_ids):
    row = lookup[action_id]
    sections.extend([f"### {action_id} — {headings[action_id]}", ""])
    for field, label in copied_fields:
        sections.extend([f"- **{label}:** {row[field]}"])
    sections.append("")

sections.extend([
    "## Geographic and organisational limits",
    "",
    (
        "Choose investigation and pilot locations using confirmed employer "
        "operations, role use and recruitment needs. The available evidence "
        "does not establish a state severity ranking or actual affected "
        "CME organisation counts."
    ),
    "",
    (
        "National candidate-sector organisation totals are contextual. "
        "They must not be displayed as affected employers, participating "
        "partners or state-level employer reach. Top100 reporting gaps "
        "must remain distinguishable from observed zero values."
    ),
    "",
    "## Proposed delivery sequence",
    "",
    "1. Identify relevant CME employers and confirm actual occupation use.",
    "2. Establish recruitment or turnover baselines and investigate causes.",
    (
        "3. Where relevant, assess provider capacity, qualification pathways, "
        "lead times, funding and employer participation."
    ),
    "4. Agree a feasible response, evaluation approach and baseline-based targets.",
    "5. Launch a pilot only after the decision gate is met; review observed outcomes.",
    "",
    (
        "Shared NS monitoring can run in parallel. Classification resolution "
        "is a prerequisite for the affected Technical Sales roles."
    ),
    "",
    "## Power BI visual plan",
    "",
    "### Visual 1 — Recommendation action table",
    "",
    "- Grain: one row per Recommendation_ID; five rows.",
    (
        "- Display: action category, recommended action, occupation count, "
        "proposed partner types and decision gate."
    ),
    "- Use explicit display order A01–A05 for reading convenience.",
    (
        "- Label: 'Proposed BCCM actions — analyst judgement'. "
        "Display order is not a severity score."
    ),
    "",
    "### Visual 2 — Selected action detail panel",
    "",
    (
        "- Selecting an action shows rationale, supporting evidence, "
        "geographic approach, proposed measures and evidence boundary."
    ),
    (
        "- Keep 'cost/feasibility not established' and "
        "'partner participation not confirmed' visible."
    ),
    "",
    "### Visual 3 — Occupation evidence detail",
    "",
    (
        "- If occupation-level filtering is required, create and validate "
        "a Recommendation_ID × occupation-code bridge in a later modelling step."
    ),
    "- Expected bridge scope: 18 distinct action–occupation pairs.",
    (
        "- Join through unique occupation codes; do not join a semicolon-separated "
        "code field directly to occupation evidence."
    ),
    (
        "- Show shortage interpretation, driver interpretation, national IVI "
        "change and employment projection with their separate reference periods."
    ),
    (
        "- Keep Regional R, classification HOLD and unavailable coverage "
        "distinct from NS."
    ),
    "",
    "### Visual safeguards",
    "",
    "- Do not use action counts as numbers of employers or people affected.",
    "- Do not present proposed measures as achieved outcomes.",
    "- Do not manufacture numeric targets or priority scores.",
    "- Do not infer state severity from national sector totals.",
    (
        "- If sector filtering is introduced, define and validate sector "
        "relationships separately; linked-sector context is a multi-value field."
    ),
    (
        "- Test filter behaviour and totals before claiming that the "
        "Power BI model or visuals are complete."
    ),
    "",
    "## Source and review boundary",
    "",
    f"- Recommendation source: `{source.name}`.",
    "- Prior structured validation: Phase 6-21.",
    (
        "- This step assembles a narrative draft and visual specification. "
        "Write/read checks establish file integrity, not independent approval "
        "of narrative reasoning or partnership feasibility."
    ),
    (
        "- Final Q1–Q2–Q3 reconciliation, narrative claim review, "
        "Power BI implementation and checkpoint commit remain pending."
    ),
])

draft = "\n".join(sections).rstrip() + "\n"
output.write_text(draft, encoding="utf-8-sig")

if output.read_text(encoding="utf-8-sig") != draft:
    raise ValueError("Q3 draft write/read mismatch")

copied_checks = 0
for row in actions:
    for field, label in copied_fields:
        if f"- **{label}:** {row[field]}" not in draft:
            raise ValueError(f"Source detail missing: {row['Recommendation_ID']} / {field}")
        copied_checks += 1

if hashlib.sha256(source.read_bytes()).hexdigest() != before:
    raise ValueError("Recommendation input changed")

print(f"OUTPUT: {output}")
print(f"RECOMMENDATION SECTIONS: {len(actions)}")
print(f"SOURCE DETAIL PRESENCE CHECKS: {copied_checks}")
print("VISUAL SPECIFICATIONS: 3")
print("INPUT FILES CHANGED: 0")
print("WRITE/READ CHECK: PASSED")
print("ISSUES: 0")
print("Q3 ANSWER DRAFT PREPARATION: PASSED")
print("STATUS: ANSWER_DRAFT_PENDING_FINAL_SYNTHESIS")
print("POWER BI IMPLEMENTATION: PENDING")
print(
    "BOUNDARY: Narrative reasoning and final cross-question consistency "
    "require separate review. No partner commitments, budgets or "
    "intervention effects have been established."
)

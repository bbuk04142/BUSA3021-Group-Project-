import csv
import hashlib
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"

q2_path = analysis / "outputs/analysis/phase6_15_q2_national_evidence_comparison.csv"
actions_path = analysis / "outputs/analysis/phase6_20_q3_recommendation_actions.csv"
draft_path = analysis / "outputs/analysis/phase6_22_q3_answer_and_visual_plan.md"
q3_path = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q3_Candidate_State_Evidence.csv"
)
output = analysis / "outputs/analysis/phase6_23_q3_claim_evidence_review.csv"

paths = [q2_path, actions_path, draft_path, q3_path]
before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

def read_rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)):
            raise ValueError(f"Duplicate columns: {path.name}")
        missing = sorted(set(required) - set(headers))
        if missing:
            raise ValueError(f"{path.name}: missing columns {missing}")
        rows = list(reader)
    if any(None in row or any(value is None for value in row.values())
           for row in rows):
        raise ValueError(f"Malformed CSV: {path.name}")
    return rows

q2 = read_rows(q2_path, [
    "ANZSCO_v13_Unit_Group", "Linked_CME_Sectors",
    "Q2_Analyst_Review_Type", "Q2_Driver_Interpretation",
    "National_Growth_2025_2035",
])
actions = read_rows(actions_path, [
    "Recommendation_ID", "Occupation_Codes",
    "Decision_Gate", "Geographic_Approach", "Evidence_Boundary",
    "Recommendation_Status", "Cost_And_Feasibility_Status",
    "Partner_Commitment_Status", "Outcome_Target_Status",
])
q3 = read_rows(q3_path, [
    "ANZSCO_v13_Unit_Group", "State",
    "Actual_Affected_CME_Organisation_Count",
    "National_Candidate_Sector_Organisation_Context",
])
draft = draft_path.read_text(encoding="utf-8-sig")

q2_lookup = {row["ANZSCO_v13_Unit_Group"]: row for row in q2}
action_lookup = {row["Recommendation_ID"]: row for row in actions}

if len(q2) != 39 or len(q2_lookup) != 39:
    raise ValueError("Unexpected Q2 dimensions or duplicate codes")
if len(actions) != 5 or set(action_lookup) != {
    "Q3-A01", "Q3-A02", "Q3-A03", "Q3-A04", "Q3-A05"
}:
    raise ValueError("Unexpected action dimensions or IDs")
if len(q3) != 88:
    raise ValueError("Unexpected Q3 state row count")

q3_keys = [(row["ANZSCO_v13_Unit_Group"], row["State"]) for row in q3]
if len(set(q3_keys)) != 88:
    raise ValueError("Duplicate Q3 occupation-state keys")

def source_group(field, value):
    return {
        row["ANZSCO_v13_Unit_Group"]
        for row in q2 if row[field] == value
    }

def action_codes(action_id):
    values = [
        code.strip()
        for code in action_lookup[action_id]["Occupation_Codes"].split(";")
        if code.strip()
    ]
    if len(values) != len(set(values)):
        raise ValueError(f"Duplicate codes: {action_id}")
    return set(values)

def positive_projection(code):
    value = Decimal(q2_lookup[code]["National_Growth_2025_2035"])
    return value.is_finite() and value > 0

reviews = []

def review(claim_id, claim, claim_type, condition,
           phrases, files, boundary):
    missing_phrases = [phrase for phrase in phrases if phrase not in draft]
    passed = bool(condition) and not missing_phrases
    reviews.append({
        "Claim_ID": claim_id,
        "Selected_Claim": claim,
        "Claim_Type": claim_type,
        "Evidence_Condition": "PASSED" if condition else "FAILED",
        "Draft_Expression_Check": "PASSED" if not missing_phrases else "FAILED",
        "Missing_Draft_Expressions": " | ".join(missing_phrases),
        "Evidence_Files": "; ".join(path.name for path in files),
        "Review_Result": "PASSED" if passed else "FAILED",
        "Interpretation_Boundary": boundary,
    })

shared = source_group(
    "Q2_Analyst_Review_Type", "SHARED_SHORTAGE_INVESTIGATION"
)
monitoring = source_group(
    "Q2_Analyst_Review_Type", "SHARED_OCCUPATION_DEMAND_MONITORING"
)
training = source_group(
    "Q2_Driver_Interpretation",
    "TRAINING_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
)
retention = source_group(
    "Q2_Driver_Interpretation",
    "RETENTION_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
)
holds = source_group("Q2_Analyst_Review_Type", "CLASSIFICATION_HOLD")

review(
    "Q3-C01",
    "Truck Drivers is the sole selected shared shortage investigation candidate.",
    "SOURCE_DERIVED_SCOPE",
    shared == {"7331"} and action_codes("Q3-A01") == shared,
    ["sole selected shared national-shortage investigation candidate"],
    [q2_path, actions_path],
    "Applies to the selected occupation and sector lists, not every CME role.",
)

review(
    "Q3-C02",
    "Truck Driver cause evidence is unresolved; diagnosis precedes intervention.",
    "SOURCE_DERIVED_CAUSE_AND_ANALYST_RESPONSE",
    q2_lookup["7331"]["Q2_Driver_Interpretation"] == "CAUSE_UNRESOLVED"
    and "diagnose causes" in action_lookup["Q3-A01"]["Decision_Gate"],
    ["Its retained driver is Uncertain", "before choosing a"],
    [q2_path, actions_path],
    "Diagnosis-first sequencing is analyst judgement; programme effectiveness is unknown.",
)

review(
    "Q3-C03",
    "Ten shared NS occupations support monitoring; all retained projections are positive.",
    "SOURCE_DERIVED_SCOPE_AND_PROJECTION",
    len(monitoring) == 10
    and action_codes("Q3-A02") == monitoring
    and all(positive_projection(code) for code in monitoring),
    ["ten shared NS occupations", "do not establish a current shortage"],
    [q2_path, actions_path],
    "Projection growth and shared links do not establish current shortage severity.",
)

review(
    "Q3-C04",
    "Three training hypotheses support conditional partnership assessment.",
    "SOURCE_DERIVED_GROUP_AND_ANALYST_PROPOSAL",
    training == {"3212", "3232", "3421"}
    and action_codes("Q3-A03") == training
    and "funding" in action_lookup["Q3-A03"]["Decision_Gate"]
    and "provider capacity" in action_lookup["Q3-A03"]["Decision_Gate"],
    ["only where actual CME demand is confirmed"],
    [q2_path, actions_path],
    "CME demand, provider capacity, funding and pilot effectiveness are not established.",
)

review(
    "Q3-C05",
    "Three retention hypotheses require local employment and cause confirmation.",
    "SOURCE_DERIVED_GROUP_AND_ANALYST_PROPOSAL",
    retention == {"3911", "4511", "7211"}
    and action_codes("Q3-A04") == retention
    and "local turnover causes" in action_lookup["Q3-A04"]["Decision_Gate"],
    ["after local employment and", "turnover causes are confirmed"],
    [q2_path, actions_path],
    "National driver labels do not establish local CME turnover causes.",
)

review(
    "Q3-C06",
    "Plant Operators requires separate regional investigation.",
    "SOURCE_DERIVED_REGIONAL_SCOPE",
    q2_lookup["7211"]["Q2_Analyst_Review_Type"]
    == "REGIONAL_EMPLOYER_INVESTIGATION"
    and "regional Plant Operator employers"
    in action_lookup["Q3-A04"]["Geographic_Approach"],
    ["Plant Operators requires a separate", "regional investigation"],
    [q2_path, actions_path],
    "Regional evidence does not establish a shortage in every location.",
)

review(
    "Q3-C07",
    "Technical Sales remains on classification hold before a broad recommendation.",
    "SOURCE_DERIVED_HOLD",
    holds == {"2254"} and action_codes("Q3-A05") == holds
    and "retain the hold" in action_lookup["Q3-A05"]["Decision_Gate"],
    ["on classification hold before any occupation-wide shortage recommendation"],
    [q2_path, actions_path],
    "The hold preserves unresolved role-code attribution; it is not an intervention.",
)

affected_blank = all(
    not row["Actual_Affected_CME_Organisation_Count"].strip()
    for row in q3
)
context_matches = True
for code, expected_context in [("7331", "239"), ("1322", "147")]:
    matching = [
        row for row in q3 if row["ANZSCO_v13_Unit_Group"] == code
    ]
    context_matches = context_matches and len(matching) == 8 and all(
        row["National_Candidate_Sector_Organisation_Context"] == expected_context
        for row in matching
    )

review(
    "Q3-C08",
    "Affected organisation counts are unavailable; national totals are context.",
    "SOURCE_AVAILABILITY_AND_INTERPRETATION_LIMIT",
    affected_blank and context_matches,
    [
        "does not establish a state severity ranking or actual affected",
        "CME organisation counts",
        "They must not be displayed as affected employers",
    ],
    [q3_path],
    "Checks count availability and two retained context values; it does not prove a state severity ranking.",
)

status_values = {
    "Recommendation_Status": "ANALYST_PROPOSAL_PENDING_FINAL_SYNTHESIS",
    "Cost_And_Feasibility_Status": "NOT_ESTABLISHED",
    "Partner_Commitment_Status": "NOT_CONFIRMED",
    "Outcome_Target_Status": "NO_NUMERIC_TARGET_SET",
}
review(
    "Q3-C09",
    "Recommendations remain proposals with unconfirmed feasibility and participation.",
    "PROPOSAL_STATUS",
    all(
        row[field] == value
        for row in actions for field, value in status_values.items()
    ),
    [
        "not an official severity ranking",
        "cost/feasibility not established",
        "partner participation not confirmed",
        "Do not manufacture numeric targets or priority scores.",
    ],
    [actions_path],
    "Status labels describe the current evidence boundary; they do not validate feasibility.",
)

with output.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(reviews[0]))
    writer.writeheader()
    writer.writerows(reviews)

written = read_rows(output, list(reviews[0]))
if written != reviews:
    raise ValueError("Claim review write/read mismatch")

for path in paths:
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]:
        raise ValueError(f"Input changed: {path.name}")

failures = [row for row in reviews if row["Review_Result"] != "PASSED"]

print(f"OUTPUT: {output}")
for row in reviews:
    print(f"  {row['Claim_ID']}: {row['Review_Result']}")
print(f"SELECTED CLAIMS CHECKED: {len(reviews)}")
print(f"PASSED: {len(reviews) - len(failures)}")
print(f"FAILED: {len(failures)}")
print("INPUT FILES CHANGED: 0")
print("WRITE/READ CHECK: PASSED")
print(
    "BOUNDARY: Selected evidence conditions and draft expressions were checked. "
    "This is not exhaustive narrative validation, independent approval of "
    "analyst priorities, or evidence of intervention feasibility and effect."
)

if failures:
    raise ValueError(
        "Selected claim checks failed: "
        + ", ".join(row["Claim_ID"] for row in failures)
    )

print("ISSUES: 0")
print("Q3 SELECTED CLAIM EVIDENCE REVIEW: PASSED")

import csv
import hashlib
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"

source = analysis / "outputs/analysis/phase6_15_q2_national_evidence_comparison.csv"
actions_path = analysis / "outputs/analysis/phase6_20_q3_recommendation_actions.csv"

paths = [source, actions_path]
before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)):
            raise ValueError(f"Duplicate column names: {path.name}")
        result = list(reader)
        if any(None in row or any(value is None for value in row.values())
               for row in result):
            raise ValueError(f"Malformed CSV rows: {path.name}")
        return headers, result

source_headers, evidence = read_rows(source)
action_headers, actions = read_rows(actions_path)

source_required = {
    "ANZSCO_v13_Unit_Group", "Shortage_Interpretation_Status",
    "Linked_CME_Sectors", "Q2_Analyst_Review_Type",
    "Q2_Driver_Interpretation", "Team_Driver",
    "National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08",
    "National_Growth_2025_2035",
}
action_required = {
    "Recommendation_ID", "Analyst_Action_Priority", "Occupation_Codes",
    "Occupation_Count", "Linked_Sector_Context", "Recommended_Action",
    "Priority_Rationale", "Supporting_Evidence", "Proposed_Partner_Types",
    "Geographic_Approach", "Decision_Gate", "Proposed_Success_Measures",
    "Evidence_Boundary", "Evidence_File", "Recommendation_Status",
    "Cost_And_Feasibility_Status", "Partner_Commitment_Status",
    "Outcome_Target_Status",
}

for label, headers, required in [
    ("Q2", source_headers, source_required),
    ("Q3", action_headers, action_required),
]:
    missing = sorted(required - set(headers))
    if missing:
        raise ValueError(f"{label}: missing columns {missing}")

lookup = {row["ANZSCO_v13_Unit_Group"]: row for row in evidence}
action_lookup = {row["Recommendation_ID"]: row for row in actions}

if len(evidence) != 39 or len(lookup) != 39:
    raise ValueError("Unexpected Q2 dimensions or duplicate codes")
if len(actions) != 5 or len(action_lookup) != 5:
    raise ValueError("Unexpected action count or duplicate recommendation IDs")

specifications = {
    "Q3-A01": (
        "FIRST_SHARED_DIAGNOSTIC",
        "Q2_Analyst_Review_Type",
        "SHARED_SHORTAGE_INVESTIGATION",
        {"7331"},
    ),
    "Q3-A02": (
        "PARALLEL_DEMAND_MONITORING",
        "Q2_Analyst_Review_Type",
        "SHARED_OCCUPATION_DEMAND_MONITORING",
        {"1322", "1499", "2211", "2221", "2223",
         "2247", "2613", "5521", "5522", "5523"},
    ),
    "Q3-A03": (
        "CONDITIONAL_TRAINING_ASSESSMENT",
        "Q2_Driver_Interpretation",
        "TRAINING_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
        {"3212", "3232", "3421"},
    ),
    "Q3-A04": (
        "CONDITIONAL_RETENTION_ASSESSMENT",
        "Q2_Driver_Interpretation",
        "RETENTION_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
        {"3911", "4511", "7211"},
    ),
    "Q3-A05": (
        "CLASSIFICATION_PREREQUISITE",
        "Q2_Analyst_Review_Type",
        "CLASSIFICATION_HOLD",
        {"2254"},
    ),
}

if set(action_lookup) != set(specifications):
    raise ValueError("Unexpected recommendation IDs")

status_expectations = {
    "Recommendation_Status": "ANALYST_PROPOSAL_PENDING_FINAL_SYNTHESIS",
    "Cost_And_Feasibility_Status": "NOT_ESTABLISHED",
    "Partner_Commitment_Status": "NOT_CONFIRMED",
    "Outcome_Target_Status": "NO_NUMERIC_TARGET_SET",
    "Evidence_File": source.name,
}

text_fields = [
    "Recommended_Action", "Priority_Rationale", "Proposed_Partner_Types",
    "Geographic_Approach", "Decision_Gate",
    "Proposed_Success_Measures", "Evidence_Boundary",
]

all_codes = []
evidence_items_checked = 0
status_fields_checked = 0
required_text_fields_checked = 0

for action_id, (priority, field, value, expected_codes) in specifications.items():
    action = action_lookup[action_id]
    codes = [
        item.strip()
        for item in action["Occupation_Codes"].split(";")
        if item.strip()
    ]

    source_codes = {
        row["ANZSCO_v13_Unit_Group"]
        for row in evidence if row[field] == value
    }

    if source_codes != expected_codes:
        raise ValueError(f"{action_id}: source group differs from reviewed scope")
    if len(codes) != len(set(codes)) or set(codes) != source_codes:
        raise ValueError(f"{action_id}: incorrect or duplicate occupation codes")
    if action["Occupation_Count"] != str(len(codes)):
        raise ValueError(f"{action_id}: occupation count mismatch")
    if action["Analyst_Action_Priority"] != priority:
        raise ValueError(f"{action_id}: action priority mismatch")

    expected_sectors = sorted({
        sector.strip()
        for code in codes
        for sector in lookup[code]["Linked_CME_Sectors"].split(";")
        if sector.strip()
    })
    if action["Linked_Sector_Context"] != "; ".join(expected_sectors):
        raise ValueError(f"{action_id}: linked-sector context mismatch")

    expected_evidence = []
    for occupation_code in sorted(codes):
        row = lookup[occupation_code]
        yoy_text = row[
            "National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08"
        ]
        projection_text = row["National_Growth_2025_2035"]

        if not projection_text:
            raise ValueError(f"{occupation_code}: missing projection")
        projection = Decimal(projection_text)
        if not projection.is_finite():
            raise ValueError(f"{occupation_code}: non-finite projection")

        if yoy_text:
            yoy = Decimal(yoy_text)
            if not yoy.is_finite():
                raise ValueError(f"{occupation_code}: non-finite IVI change")
            yoy_display = format(yoy, ".2%")
        else:
            yoy_display = "UNAVAILABLE"

        expected_evidence.append(
            f"{occupation_code}: {row['Shortage_Interpretation_Status']}; "
            f"driver={row['Team_Driver'] or 'NOT_APPLICABLE'}; "
            f"IVI_YoY={yoy_display}; "
            f"employment_growth_2025_2035={projection:.2%}"
        )
        evidence_items_checked += 1

    actual_evidence = action["Supporting_Evidence"].split(" | ")
    if actual_evidence != expected_evidence:
        raise ValueError(f"{action_id}: supporting evidence mismatch")

    for status_field, expected_value in status_expectations.items():
        if action[status_field] != expected_value:
            raise ValueError(f"{action_id}: incorrect {status_field}")
        status_fields_checked += 1

    for text_field in text_fields:
        if not action[text_field].strip():
            raise ValueError(f"{action_id}: empty {text_field}")
        required_text_fields_checked += 1

    all_codes.extend(codes)
    print(f"  {action_id}: PASSED | occupations={len(codes)}")

if len(all_codes) != 18 or len(set(all_codes)) != 18:
    raise ValueError("Unexpected total coverage or overlapping action groups")

regional = lookup["7211"]["Q2_Analyst_Review_Type"]
if regional != "REGIONAL_EMPLOYER_INVESTIGATION":
    raise ValueError("Plant Operators regional review status was not retained")

for path in paths:
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]:
        raise ValueError(f"Input changed: {path.name}")

print(f"\nRECOMMENDATION ACTIONS CHECKED: {len(actions)}")
print(f"UNIQUE OCCUPATIONS COVERED: {len(set(all_codes))}")
print(f"OCCUPATION EVIDENCE ITEMS CHECKED: {evidence_items_checked}")
print(f"STATUS/SOURCE FIELDS CHECKED: {status_fields_checked}")
print(f"REQUIRED TEXT FIELDS PRESENT: {required_text_fields_checked}")
print("ACTION GROUP OVERLAPS: 0")
print("PLANT OPERATORS REGIONAL REVIEW STATUS: RETAINED")
print("INPUT FILES CHANGED: 0")
print("ISSUES: 0")
print("Q3 RECOMMENDATION VALIDATION: PASSED")
print(
    "BOUNDARY: Checks verify action membership, source-derived evidence, "
    "display rounding, sector context, proposal statuses and required text "
    "presence. They do not independently validate narrative reasoning, "
    "priority judgement, partner suitability, feasibility or effectiveness."
)

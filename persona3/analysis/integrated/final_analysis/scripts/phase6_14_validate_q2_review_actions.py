import csv
import hashlib
from collections import Counter
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
source_path = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q2_Occupation_Summary.csv"
)
result_path = (
    analysis / "outputs/analysis/phase6_13_q2_occupation_review_actions.csv"
)

paths = [source_path, result_path]
before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames or []
        rows = list(reader)
    if len(columns) != len(set(columns)):
        raise ValueError(f"Duplicate columns: {path.name}")
    if any(None in row or None in row.values() for row in rows):
        raise ValueError(f"Malformed CSV: {path.name}")
    indexed = {}
    for row in rows:
        code = row["ANZSCO_v13_Unit_Group"]
        if not code.strip() or code in indexed:
            raise ValueError(f"Blank or duplicate code: {path.name} | {code}")
        indexed[code] = row
    return columns, indexed

source_columns, source = read_csv(source_path)
result_columns, result = read_csv(result_path)

added_columns = [
    "Q2_Analyst_Review_Type",
    "Q2_Proposed_Next_Action",
    "Q2_Driver_Interpretation",
    "Q2_Driver_Response_To_Assess",
    "Q2_Recommendation_Status",
    "Q2_Analysis_Use_Note",
]
if result_columns != source_columns + added_columns:
    raise ValueError("Unexpected result columns or column order")
if len(source) != 39 or source.keys() != result.keys():
    raise ValueError("Source/result occupation keys differ")

# Independent lookup tables for the documented decision rules.
rating_rules = {
    "MIXED_MAPPED_RATINGS_HOLD": "CLASSIFICATION_HOLD",
    "NO_OFFICIAL_ROW": "OFFICIAL_COVERAGE_REVIEW",
    "PARTIAL_OFFICIAL_COVERAGE": "OFFICIAL_COVERAGE_REVIEW",
    "REGIONAL_SHORTAGE_R": "REGIONAL_EMPLOYER_INVESTIGATION",
}
driver_rules = {
    ("AVAILABLE", "Uncertain"): "CAUSE_UNRESOLVED",
    ("AVAILABLE", "Long training gap"): "TRAINING_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
    ("AVAILABLE", "Retention gap"): "RETENTION_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
    ("NOT APPLICABLE", ""): "NO_APPLICABLE_DRIVER_EVIDENCE",
}
action_phrases = {
    "CLASSIFICATION_HOLD": "Resolve split classification",
    "OFFICIAL_COVERAGE_REVIEW": "do not interpret missing evidence as NS",
    "REGIONAL_EMPLOYER_INVESTIGATION": "regional CME employers",
    "SHARED_SHORTAGE_INVESTIGATION": "before choosing a joint intervention",
    "SHORTAGE_WITH_CME_LINK_CONFIRMATION": "Confirm actual CME employment",
    "SHARED_OCCUPATION_DEMAND_MONITORING": "current official interpretation is NS",
    "SELECTED_OCCUPATION_MONITORING": "current official interpretation is NS",
}
response_phrases = {
    "CAUSE_UNRESOLVED": "no specific training or retention",
    "TRAINING_HYPOTHESIS_REQUIRES_CME_CONFIRMATION": "before proposing a training partnership",
    "RETENTION_HYPOTHESIS_REQUIRES_CME_CONFIRMATION": "before proposing a retention initiative",
    "NO_APPLICABLE_DRIVER_EVIDENCE": "No causal intervention is inferred",
}

issues = []
source_checks = 0
review_checks = 0
driver_checks = 0
text_checks = 0

for code, original in source.items():
    row = result[code]

    for field in source_columns:
        source_checks += 1
        if original[field] != row[field]:
            issues.append(f"Source value changed: {code} | {field}")

    rating = original["Shortage_Interpretation_Status"]
    sector_count = int(original["Linked_CME_Sector_Count"])
    sector_list = [
        value.strip() for value in original["Linked_CME_Sectors"].split(";")
        if value.strip()
    ]
    if len(set(sector_list)) != sector_count:
        raise ValueError(f"Sector list/count mismatch: {code}")

    if rating in rating_rules:
        expected_review = rating_rules[rating]
    elif rating == "OFFICIAL_SHORTAGE_S":
        expected_review = (
            "SHARED_SHORTAGE_INVESTIGATION"
            if sector_count > 1 else "SHORTAGE_WITH_CME_LINK_CONFIRMATION"
        )
    elif rating == "OFFICIAL_NO_SHORTAGE_NS":
        expected_review = (
            "SHARED_OCCUPATION_DEMAND_MONITORING"
            if sector_count > 1 else "SELECTED_OCCUPATION_MONITORING"
        )
    else:
        raise ValueError(f"Unknown official interpretation: {code}")

    driver_key = (
        original["Team_Driver_Status"].strip(),
        original["Team_Driver"].strip(),
    )
    if driver_key not in driver_rules:
        raise ValueError(f"Unrecognised driver evidence: {code} | {driver_key}")
    expected_driver = driver_rules[driver_key]

    review_checks += 1
    driver_checks += 1
    if row["Q2_Analyst_Review_Type"] != expected_review:
        issues.append(f"Wrong review type: {code}")
    if row["Q2_Driver_Interpretation"] != expected_driver:
        issues.append(f"Wrong driver interpretation: {code}")

    required_text = [
        (
            "Q2_Proposed_Next_Action",
            action_phrases[expected_review],
        ),
        (
            "Q2_Driver_Response_To_Assess",
            response_phrases[expected_driver],
        ),
        (
            "Q2_Analysis_Use_Note",
            "not official severity rankings",
        ),
        (
            "Q2_Analysis_Use_Note",
            "not current shortages",
        ),
    ]
    for field, phrase in required_text:
        text_checks += 1
        if phrase not in row[field]:
            issues.append(f"Expected wording missing: {code} | {field}")

    if row["Q2_Recommendation_Status"] != "PROVISIONAL_FOR_Q3_SYNTHESIS":
        issues.append(f"Recommendation prematurely finalised: {code}")

    if rating == "MIXED_MAPPED_RATINGS_HOLD":
        if not row["Q2_Driver_Response_To_Assess"].startswith(
            "Classification must be resolved first."
        ):
            issues.append(f"Classification safeguard missing: {code}")

    if rating in {"NO_OFFICIAL_ROW", "PARTIAL_OFFICIAL_COVERAGE"}:
        if not row["Q2_Driver_Response_To_Assess"].startswith(
            "Official coverage must be clarified first."
        ):
            issues.append(f"Coverage safeguard missing: {code}")

shared_codes = [
    code for code, row in result.items()
    if row["Q2_Analyst_Review_Type"] == "SHARED_SHORTAGE_INVESTIGATION"
]
if shared_codes != ["7331"]:
    issues.append(f"Unexpected shared shortage candidates: {shared_codes}")

changed = [
    path.name for path in paths
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]
]
if changed:
    issues.append(f"Files changed during validation: {changed}")

print(f"SOURCE OCCUPATIONS: {len(source)}")
print(f"RESULT OCCUPATIONS: {len(result)}")
print(f"RESULT COLUMNS: {len(result_columns)}")
print(f"ORIGINAL CELLS COMPARED: {source_checks}")
print(f"REVIEW TYPES CHECKED: {review_checks}")
print(f"DRIVER INTERPRETATIONS CHECKED: {driver_checks}")
print(f"REQUIRED TEXT CONDITIONS CHECKED: {text_checks}")
print(f"SHARED SHORTAGE CANDIDATES: {shared_codes}")
print(
    "REVIEW TYPE COUNTS: "
    f"{dict(Counter(row['Q2_Analyst_Review_Type'] for row in result.values()))}"
)
print(f"INPUT AND RESULT FILES CHANGED: {len(changed)}")
print(f"ISSUES: {len(issues)}")

for issue in issues[:20]:
    print(f"  {issue}")
if issues:
    raise ValueError("Q2 review-action validation failed")

print("Q2 REVIEW-ACTION VALIDATION: PASSED")
print(
    "BOUNDARY: Checks source fidelity and documented decision-rule consistency; "
    "it does not independently establish intervention effectiveness or CME-specific causes."
)

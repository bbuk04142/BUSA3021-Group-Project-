import csv
import hashlib
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
delivery = repo / "persona3/analysis/integrated/final_delivery"
analysis = repo / "persona3/analysis/integrated/final_analysis"
results = analysis / "outputs/analysis"

input_specs = [
    ("Persona3_Q1_Sector_State_Context.csv",
     40, 32, ["CME_Sector", "State"]),
    ("Persona3_Q1_Sector_Occupation_State_Detail.csv",
     480, 42, ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"]),
    ("Persona3_Q2_Occupation_Summary.csv",
     39, 42, ["ANZSCO_v13_Unit_Group"]),
    ("Persona3_Q2_Occupation_State_Evidence.csv",
     312, 46, ["ANZSCO_v13_Unit_Group", "State"]),
    ("Persona3_Q3_Candidate_State_Evidence.csv",
     88, 57, ["ANZSCO_v13_Unit_Group", "State"]),
    ("Persona3_WCM_Organisation_Context.csv",
     13, 22, ["Analysis_Record_ID"]),
]

result_specs = [
    ("phase6_03_occupation_state_ivi_yoy.csv",
     312, ["ANZSCO_v13_Unit_Group", "State"]),
    ("phase6_05_q1_detail_with_ivi_yoy.csv",
     480, ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"]),
    ("phase6_06_q1_sector_state_comparison.csv",
     40, ["CME_Sector", "State"]),
    ("phase6_13_q2_occupation_review_actions.csv",
     39, ["ANZSCO_v13_Unit_Group"]),
    ("phase6_15_q2_national_evidence_comparison.csv",
     39, ["ANZSCO_v13_Unit_Group"]),
    ("phase6_20_q3_recommendation_actions.csv",
     5, ["Recommendation_ID"]),
]

draft_names = [
    "phase6_10_q1_answer_draft.md",
    "phase6_17_q2_answer_and_visual_plan.md",
    "phase6_22_q3_answer_and_visual_plan.md",
]

paths = (
    [delivery / name for name, _, _, _ in input_specs]
    + [results / name for name, _, _ in result_specs]
    + [results / name for name in draft_names]
)

missing = [str(path) for path in paths if not path.is_file()]
if missing:
    raise FileNotFoundError(
        "Required files missing:\n" + "\n".join(missing)
    )

before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

def read_checked(path, expected_rows, keys, expected_columns=None):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames or []
        rows = list(reader)

    if len(columns) != len(set(columns)):
        raise ValueError(f"{path.name}: duplicate column names")
    if len(rows) != expected_rows:
        raise ValueError(
            f"{path.name}: expected {expected_rows} rows, got {len(rows)}"
        )
    if expected_columns is not None and len(columns) != expected_columns:
        raise ValueError(
            f"{path.name}: expected {expected_columns} columns, "
            f"got {len(columns)}"
        )
    if any(None in row or any(value is None for value in row.values())
           for row in rows):
        raise ValueError(f"{path.name}: malformed CSV rows")
    if not set(keys).issubset(columns):
        raise ValueError(f"{path.name}: required key columns missing")

    values = [tuple(row[key].strip() for key in keys) for row in rows]
    if any(any(not value for value in key) for key in values):
        raise ValueError(f"{path.name}: blank key")
    if len(set(values)) != len(values):
        raise ValueError(f"{path.name}: duplicate keys")

    print(
        f"  {path.name} | rows={len(rows)} | columns={len(columns)} "
        f"| key={' + '.join(keys)}"
    )
    return columns, rows

inputs = {}
outputs = {}

print("ORIGINAL DELIVERY INPUTS")
for name, count, width, keys in input_specs:
    inputs[name] = read_checked(delivery / name, count, keys, width)

print("\nANALYSIS RESULT TABLES")
for name, count, keys in result_specs:
    outputs[name] = read_checked(results / name, count, keys)

comparisons = [
    (
        "Q1 sector-state key coverage",
        inputs["Persona3_Q1_Sector_State_Context.csv"][1],
        outputs["phase6_06_q1_sector_state_comparison.csv"][1],
        ["CME_Sector", "State"],
    ),
    (
        "Q1 occupation-state detail key coverage",
        inputs["Persona3_Q1_Sector_Occupation_State_Detail.csv"][1],
        outputs["phase6_05_q1_detail_with_ivi_yoy.csv"][1],
        ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"],
    ),
    (
        "Q2 occupation key coverage",
        inputs["Persona3_Q2_Occupation_Summary.csv"][1],
        outputs["phase6_15_q2_national_evidence_comparison.csv"][1],
        ["ANZSCO_v13_Unit_Group"],
    ),
    (
        "Occupation-state IVI key coverage",
        inputs["Persona3_Q2_Occupation_State_Evidence.csv"][1],
        outputs["phase6_03_occupation_state_ivi_yoy.csv"][1],
        ["ANZSCO_v13_Unit_Group", "State"],
    ),
]

print("\nINPUT/OUTPUT KEY COVERAGE")
for label, source_rows, result_rows, keys in comparisons:
    source_keys = {tuple(row[key] for key in keys) for row in source_rows}
    result_keys = {tuple(row[key] for key in keys) for row in result_rows}
    lost = source_keys - result_keys
    added = result_keys - source_keys
    if lost or added:
        raise ValueError(
            f"{label}: missing={len(lost)}, unexpected={len(added)}"
        )
    print(f"  {label}: PASSED | keys={len(source_keys)}")

print("\nQ1 COMPARISON COLUMN DEFINITIONS")
print(" | ".join(outputs["phase6_06_q1_sector_state_comparison.csv"][0]))

print("\nWCM CONTEXT COLUMN DEFINITIONS")
print(" | ".join(inputs["Persona3_WCM_Organisation_Context.csv"][0]))
print(
    "WCM USE: Read as a separate context input in this profile. "
    "No workforce-pressure calculation or recommendation effect is inferred."
)

print("\nANSWER DRAFT CONTENTS")
for name in draft_names:
    content = (results / name).read_text(encoding="utf-8-sig")
    if not content.strip():
        raise ValueError(f"Empty draft: {name}")
    print(f"\nFILE: {name}")
    print(content.rstrip())

for path in paths:
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]:
        raise ValueError(f"Input changed during inspection: {path.name}")

print("\nINTEGRATED INPUT PROFILE SUMMARY")
print(f"ORIGINAL DELIVERY CSV FILES READ: {len(input_specs)}")
print(f"ANALYSIS RESULT CSV FILES READ: {len(result_specs)}")
print(f"ANSWER DRAFTS READ: {len(draft_names)}")
print(f"INPUT/OUTPUT KEY COVERAGE CHECKS: {len(comparisons)}")
print("INPUT FILES CHANGED: 0")
print("ISSUES: 0")
print("INTEGRATED ANALYSIS INPUT PROFILE: PASSED")
print(
    "BOUNDARY: This checks file structure and selected key coverage, "
    "and displays current answer drafts. It does not yet validate every "
    "retained value, calculation, narrative claim or recommendation."
)

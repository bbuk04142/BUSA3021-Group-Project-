import csv
import hashlib
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
delivery = repo / "persona3/analysis/integrated/final_delivery"
analysis = repo / "persona3/analysis/integrated/final_analysis"
results = analysis / "outputs/analysis"

before = {}
cache = {}
issues = []
total_cells = 0

def read_table(path):
    if path in cache:
        return cache[path]

    before[path] = hashlib.sha256(path.read_bytes()).hexdigest()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        rows = list(reader)

    if not headers or len(headers) != len(set(headers)):
        raise ValueError(f"Invalid headers: {path.name}")
    if any(None in row or any(value is None for value in row.values())
           for row in rows):
        raise ValueError(f"Malformed CSV: {path.name}")

    cache[path] = (headers, rows)
    return cache[path]

def keyed(rows, keys, label):
    lookup = {}
    for row in rows:
        if not set(keys).issubset(row):
            raise ValueError(f"Missing keys: {label}")
        key = tuple(row[field] for field in keys)
        if any(not value.strip() for value in key) or key in lookup:
            raise ValueError(f"Blank or duplicate key: {label} / {key}")
        lookup[key] = row
    return lookup

def compare(label, source_path, result_path, keys,
            fields=None, subset=False):
    global total_cells

    source_headers, source_rows = read_table(source_path)
    result_headers, result_rows = read_table(result_path)

    fields = list(source_headers) if fields is None else fields
    missing_fields = [
        field for field in fields
        if field not in source_headers or field not in result_headers
    ]
    if missing_fields:
        raise ValueError(f"{label}: missing fields {missing_fields}")

    source = keyed(source_rows, keys, source_path.name)
    result = keyed(result_rows, keys, result_path.name)

    missing_keys = set(source) - set(result)
    extra_keys = set(result) - set(source)

    if missing_keys or (extra_keys and not subset):
        raise ValueError(
            f"{label}: missing keys={len(missing_keys)}, "
            f"extra keys={len(extra_keys)}"
        )

    checked = 0
    differences = 0
    for key, row in source.items():
        for field in fields:
            checked += 1
            if row[field] != result[key][field]:
                differences += 1
                if len(issues) < 20:
                    issues.append(
                        f"{label} | key={key} | field={field} | "
                        f"source={row[field]!r} | result={result[key][field]!r}"
                    )

    total_cells += checked
    print(
        f"  {label}: "
        f"{'PASSED' if differences == 0 else 'FAILED'} "
        f"| rows={len(source)} | fields={len(fields)} "
        f"| cells={checked} | differences={differences}"
    )
    return differences

checks = [
    (
        "Q1 detail source preservation",
        delivery / "Persona3_Q1_Sector_Occupation_State_Detail.csv",
        results / "phase6_05_q1_detail_with_ivi_yoy.csv",
        ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"],
    ),
    (
        "Q1 context source preservation",
        delivery / "Persona3_Q1_Sector_State_Context.csv",
        results / "phase6_06_q1_sector_state_comparison.csv",
        ["CME_Sector", "State"],
    ),
    (
        "State IVI source preservation",
        delivery / "Persona3_Q2_Occupation_State_Evidence.csv",
        results / "phase6_03_occupation_state_ivi_yoy.csv",
        ["ANZSCO_v13_Unit_Group", "State"],
    ),
    (
        "Q2 review source preservation",
        delivery / "Persona3_Q2_Occupation_Summary.csv",
        results / "phase6_13_q2_occupation_review_actions.csv",
        ["ANZSCO_v13_Unit_Group"],
    ),
    (
        "Q2 national source preservation",
        delivery / "Persona3_Q2_Occupation_Summary.csv",
        results / "phase6_15_q2_national_evidence_comparison.csv",
        ["ANZSCO_v13_Unit_Group"],
    ),
    (
        "Q2 review-to-national preservation",
        results / "phase6_13_q2_occupation_review_actions.csv",
        results / "phase6_15_q2_national_evidence_comparison.csv",
        ["ANZSCO_v13_Unit_Group"],
    ),
]

print("SOURCE FIELD PRESERVATION")
differences = 0
for label, source, result, keys in checks:
    differences += compare(label, source, result, keys)

print("\nQ3/Q2 SHARED OCCUPATION EVIDENCE")

q3_path = delivery / "Persona3_Q3_Candidate_State_Evidence.csv"
q2_path = results / "phase6_15_q2_national_evidence_comparison.csv"
_, q3_rows = read_table(q3_path)
_, q2_rows = read_table(q2_path)

if len(q3_rows) != 88 or len(q2_rows) != 39:
    raise ValueError("Unexpected Q3/Q2 dimensions")

keyed(
    q3_rows,
    ["ANZSCO_v13_Unit_Group", "State"],
    q3_path.name,
)
q2 = keyed(q2_rows, ["ANZSCO_v13_Unit_Group"], q2_path.name)

shared_fields = [
    "Occupation_v13",
    "Shortage_Interpretation_Status",
    "Linked_CME_Sector_Count",
    "Linked_CME_Sectors",
]

q3_checked = 0
q3_differences = 0
for row in q3_rows:
    key = (row["ANZSCO_v13_Unit_Group"],)
    if key not in q2:
        raise ValueError(f"Q3 occupation missing from Q2: {key}")

    for field in shared_fields:
        if field not in row or field not in q2[key]:
            raise ValueError(f"Missing shared evidence field: {field}")
        q3_checked += 1
        if row[field] != q2[key][field]:
            q3_differences += 1
            if len(issues) < 20:
                issues.append(
                    f"Q3/Q2 | code={key[0]} | state={row['State']} "
                    f"| field={field}"
                )

differences += q3_differences
total_cells += q3_checked

print(
    f"  Q3/Q2 common evidence: "
    f"{'PASSED' if q3_differences == 0 else 'FAILED'} "
    f"| cells={q3_checked} | differences={q3_differences}"
)

print("\nRECOMMENDATION OCCUPATION COVERAGE")

actions_path = results / "phase6_20_q3_recommendation_actions.csv"
_, actions = read_table(actions_path)
action_lookup = keyed(actions, ["Recommendation_ID"], actions_path.name)

specs = {
    "Q3-A01": (
        "Q2_Analyst_Review_Type",
        "SHARED_SHORTAGE_INVESTIGATION",
    ),
    "Q3-A02": (
        "Q2_Analyst_Review_Type",
        "SHARED_OCCUPATION_DEMAND_MONITORING",
    ),
    "Q3-A03": (
        "Q2_Driver_Interpretation",
        "TRAINING_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
    ),
    "Q3-A04": (
        "Q2_Driver_Interpretation",
        "RETENTION_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
    ),
    "Q3-A05": (
        "Q2_Analyst_Review_Type",
        "CLASSIFICATION_HOLD",
    ),
}

if len(actions) != 5 or set(action_lookup) != {
    (action_id,) for action_id in specs
}:
    raise ValueError("Unexpected recommendation IDs")

covered = []
for action_id, (field, value) in specs.items():
    expected = {
        row["ANZSCO_v13_Unit_Group"]
        for row in q2_rows if row[field] == value
    }
    row = action_lookup[(action_id,)]
    codes = [
        code.strip() for code in row["Occupation_Codes"].split(";")
        if code.strip()
    ]
    if (
        not expected
        or len(codes) != len(set(codes))
        or set(codes) != expected
        or row["Occupation_Count"] != str(len(codes))
    ):
        raise ValueError(f"Recommendation coverage mismatch: {action_id}")

    covered.extend(codes)
    print(f"  {action_id}: PASSED | occupations={len(codes)}")

if len(covered) != 18 or len(set(covered)) != 18:
    raise ValueError("Unexpected action coverage or overlap")

remaining = [
    row for row in q2_rows
    if row["ANZSCO_v13_Unit_Group"] not in set(covered)
]
categories = {}
for row in remaining:
    category = row["Q2_Analyst_Review_Type"]
    categories[category] = categories.get(category, 0) + 1

print(f"\nOCCUPATIONS OUTSIDE THE FIVE ACTION GROUPS: {len(remaining)}")
print(f"RETAINED Q2 REVIEW CATEGORIES: {categories}")
print(
    "These occupations remain in the 39-row Q2 evidence table. "
    "They are not removed merely because the Q3 action table is selective."
)

changed = [
    path.name for path, digest in before.items()
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest
]
if changed:
    raise ValueError(f"Input files changed: {changed}")

print("\nSUMMARY")
print(f"SOURCE PRESERVATION LINKS CHECKED: {len(checks)}")
print(f"Q3/Q2 SHARED EVIDENCE CELLS CHECKED: {q3_checked}")
print(f"TOTAL FIELD COMPARISONS: {total_cells}")
print(f"FIELD DIFFERENCES: {differences}")
print("RECOMMENDATION GROUPS CHECKED: 5")
print("RECOMMENDATION OCCUPATIONS: 18")
print("INPUT FILES CHANGED: 0")

if differences:
    print("\nFIRST DIFFERENCES")
    for issue in issues:
        print(issue)
    raise ValueError("Source preservation or shared evidence mismatch")

print("ISSUES: 0")
print("INTEGRATED SOURCE PRESERVATION: PASSED")
print(
    "BOUNDARY: Checks retained source values, selected shared evidence "
    "and action-group coverage. It does not recalculate added measures, "
    "validate external source accuracy or approve every narrative claim. "
    "WCM remains separate context and is not assessed by these preservation links."
)

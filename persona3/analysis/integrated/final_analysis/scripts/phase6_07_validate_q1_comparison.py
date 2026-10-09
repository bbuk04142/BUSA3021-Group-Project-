import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"

context_path = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q1_Sector_State_Context.csv"
)
detail_path = (
    analysis / "outputs/analysis/phase6_05_q1_detail_with_ivi_yoy.csv"
)
comparison_path = (
    analysis / "outputs/analysis/phase6_06_q1_sector_state_comparison.csv"
)

paths = [context_path, detail_path, comparison_path]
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
        raise ValueError(f"Malformed CSV row: {path.name}")
    return columns, rows

context_columns, context_rows = read_csv(context_path)
detail_columns, detail_rows = read_csv(detail_path)
comparison_columns, comparison_rows = read_csv(comparison_path)

keys = ["CME_Sector", "State"]

def index_rows(rows, fields, label):
    indexed = {}
    for row in rows:
        key = tuple(row[field] for field in fields)
        if any(not value.strip() for value in key):
            raise ValueError(f"Blank key: {label}")
        if key in indexed:
            raise ValueError(f"Duplicate key: {label} | {key}")
        indexed[key] = row
    return indexed

context = index_rows(context_rows, keys, "context")
comparison = index_rows(comparison_rows, keys, "comparison")
index_rows(
    detail_rows, keys + ["ANZSCO_v13_Unit_Group"], "detail"
)

rating_columns = {
    "OFFICIAL_SHORTAGE_S": "Linked_Occupations_National_S_Count",
    "REGIONAL_SHORTAGE_R": "Linked_Occupations_National_R_Count",
    "OFFICIAL_NO_SHORTAGE_NS": "Linked_Occupations_National_NS_Count",
    "MIXED_MAPPED_RATINGS_HOLD": "Linked_Occupations_Mixed_Ratings_Hold_Count",
    "NO_OFFICIAL_ROW": "Linked_Occupations_No_Official_Row_Count",
    "PARTIAL_OFFICIAL_COVERAGE": "Linked_Occupations_Partial_Coverage_Count",
}
yoy_columns = {
    "CALCULATED": "Linked_Occupations_IVI_YoY_Calculated_Count",
    "ZERO_BASELINE_NO_PERCENT_CHANGE": "Linked_Occupations_IVI_Zero_Baseline_Count",
    "NO_IVI_CODE": "Linked_Occupations_No_IVI_Code_Count",
}

added_columns = (
    ["Selected_Linked_Occupation_Count"]
    + list(rating_columns.values())
    + list(yoy_columns.values())
    + [
        "Q1_Comparison_Use_Status",
        "National_Rating_Count_Use",
        "IVI_Availability_Count_Use",
    ]
)
if comparison_columns != context_columns + added_columns:
    raise ValueError("Unexpected comparison columns or column order")
if len(context) != 40 or len(comparison) != 40 or len(detail_rows) != 480:
    raise ValueError("Unexpected input or output row counts")
if context.keys() != comparison.keys():
    raise ValueError("Context and comparison keys differ")

groups = defaultdict(list)
for row in detail_rows:
    groups[tuple(row[field] for field in keys)].append(row)
if groups.keys() != context.keys():
    raise ValueError("Detail and context sector-state keys differ")

issues = []
original_checks = 0
count_checks = 0
status_checks = 0
boundary_checks = 0

for key, original in context.items():
    actual = comparison[key]
    rows = groups[key]

    for column in context_columns:
        original_checks += 1
        if actual[column] != original[column]:
            issues.append(f"Context value mismatch: {key} | {column}")

    occupations = {row["ANZSCO_v13_Unit_Group"] for row in rows}
    ratings = Counter(row["Shortage_Interpretation_Status"] for row in rows)
    yoy_statuses = Counter(row["IVI_YoY_Calculation_Status"] for row in rows)

    if set(ratings) - set(rating_columns):
        raise ValueError(f"Unknown rating status: {key}")
    if set(yoy_statuses) - set(yoy_columns):
        raise ValueError(f"Unknown IVI calculation status: {key}")

    expected_counts = {
        "Selected_Linked_Occupation_Count": len(occupations),
        **{
            column: ratings.get(status, 0)
            for status, column in rating_columns.items()
        },
        **{
            column: yoy_statuses.get(status, 0)
            for status, column in yoy_columns.items()
        },
    }

    for column, expected in expected_counts.items():
        count_checks += 1
        if actual[column] != str(expected):
            issues.append(f"Count mismatch: {key} | {column}")

    hold_flags = [
        row["Sector_Share_Use"].startswith("HOLD:") for row in rows
    ]
    if any(hold_flags) and not all(hold_flags):
        raise ValueError(f"Mixed sector hold flags: {key}")

    expected_status = (
        "HOLD_COMPOSITE_SECTOR_AGGREGATE"
        if all(hold_flags)
        else "SELECTED_BROAD_INDUSTRY_LINK_CONTEXT_ONLY"
    )
    status_checks += 1
    if actual["Q1_Comparison_Use_Status"] != expected_status:
        issues.append(f"Comparison use status mismatch: {key}")

    boundary_checks += 2
    if "not state shortage counts or CME shortage rates" not in actual["National_Rating_Count_Use"]:
        issues.append(f"National rating boundary missing: {key}")
    if "not a vacancy total or workforce-pressure score" not in actual["IVI_Availability_Count_Use"]:
        issues.append(f"IVI availability boundary missing: {key}")

statuses = Counter(
    row["Q1_Comparison_Use_Status"] for row in comparison_rows
)
expected_statuses = Counter({
    "SELECTED_BROAD_INDUSTRY_LINK_CONTEXT_ONLY": 32,
    "HOLD_COMPOSITE_SECTOR_AGGREGATE": 8,
})
if statuses != expected_statuses:
    issues.append("Unexpected comparison use status counts")

if any(
    row["Sector_State_CME_Organisation_Count"].strip()
    for row in comparison_rows
):
    issues.append("Unavailable sector-state organisation counts became populated")

# National rating composition is repeated context, not new state evidence.
national_count_columns = (
    ["Selected_Linked_Occupation_Count"] + list(rating_columns.values())
)
for sector in {row["CME_Sector"] for row in comparison_rows}:
    sector_rows = [
        row for row in comparison_rows if row["CME_Sector"] == sector
    ]
    if len(sector_rows) != 8:
        issues.append(f"Sector does not have eight state rows: {sector}")
    for column in national_count_columns:
        if len({row[column] for row in sector_rows}) != 1:
            issues.append(f"National context varies across states: {sector} | {column}")

changed = [
    path.name for path in paths
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]
]
if changed:
    issues.append(f"Files changed: {changed}")

print(f"COMPARISON ROWS: {len(comparison_rows)}")
print(f"UNIQUE SECTOR-STATE KEYS: {len(comparison)}")
print(f"COLUMNS: {len(comparison_columns)}")
print(f"ORIGINAL CONTEXT CELLS COMPARED: {original_checks}")
print(f"COUNT FIELDS INDEPENDENTLY CHECKED: {count_checks}")
print(f"COMPARISON USE STATUSES CHECKED: {status_checks}")
print(f"AGGREGATION BOUNDARIES CHECKED: {boundary_checks}")
print(f"USE STATUS COUNTS: {dict(statuses)}")
print(f"INPUT AND OUTPUT FILES CHANGED: {len(changed)}")
print(f"ISSUES: {len(issues)}")

for issue in issues[:20]:
    print(f"  {issue}")
if issues:
    raise ValueError("Independent Q1 comparison validation failed")

print("Q1 COMPARISON VALIDATION: PASSED")
print(
    "BOUNDARY: Checks source preservation and descriptive counts. "
    "It does not establish a CME workforce-pressure ranking."
)

import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
source_path = analysis / "outputs/analysis/phase6_13_q2_occupation_review_actions.csv"
result_path = analysis / "outputs/analysis/phase6_15_q2_national_evidence_comparison.csv"
state_path = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q2_Occupation_State_Evidence.csv"
)

paths = [source_path, result_path, state_path]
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
    return columns, rows

def index_rows(rows, key_columns):
    indexed = {}
    for row in rows:
        key = tuple(row[field] for field in key_columns)
        if any(not value.strip() for value in key) or key in indexed:
            raise ValueError(f"Blank or duplicate key: {key}")
        indexed[key] = row
    return indexed

source_columns, source_rows = read_csv(source_path)
result_columns, result_rows = read_csv(result_path)
_, state_rows = read_csv(state_path)

source = index_rows(source_rows, ["ANZSCO_v13_Unit_Group"])
result = index_rows(result_rows, ["ANZSCO_v13_Unit_Group"])
index_rows(state_rows, ["ANZSCO_v13_Unit_Group", "State"])

absolute_col = "National_IVI_YoY_Absolute_Change_2025_08_to_2026_08"
fraction_col = "National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08"
status_col = "National_IVI_YoY_Calculation_Status"
note_col = "Q2_Time_Horizon_Use_Note"

if result_columns != source_columns + [
    absolute_col, fraction_col, status_col, note_col
]:
    raise ValueError("Unexpected result columns or order")
if len(source) != 39 or source.keys() != result.keys() or len(state_rows) != 312:
    raise ValueError("Unexpected row counts or occupation sets")

state_groups = defaultdict(list)
for row in state_rows:
    state_groups[row["ANZSCO_v13_Unit_Group"]].append(row)
if set(state_groups) != {key[0] for key in source}:
    raise ValueError("National/state occupation sets differ")

expected_states = {"NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}
issues = []
source_checks = 0
numeric_checks = 0
blank_checks = 0
state_sum_checks = 0
missing_state_checks = 0
maximum_gap = Decimal(0)

def compare_numeric(raw, expected, code, field):
    global numeric_checks
    numeric_checks += 1
    if not raw.strip():
        issues.append(f"Missing calculated value: {code} | {field}")
        return
    actual = Decimal(raw)
    tolerance = max(Decimal("1e-20"), abs(expected) * Decimal("1e-30"))
    if not actual.is_finite() or abs(actual - expected) > tolerance:
        issues.append(f"Calculated value mismatch: {code} | {field}")

for key, original in source.items():
    code = key[0]
    actual = result[key]
    states = state_groups[code]

    if len(states) != 8 or {row["State"] for row in states} != expected_states:
        raise ValueError(f"Incomplete state coverage: {code}")

    for field in source_columns:
        source_checks += 1
        if original[field] != actual[field]:
            issues.append(f"Original value changed: {code} | {field}")

    match_status = original["National_IVI_Match_Status"]

    if match_status == "NO_IVI_CODE":
        expected_status = "NO_IVI_CODE"
        for field in [
            absolute_col, fraction_col,
            "National_IVI_3Month_Average_2025_08",
            "National_IVI_3Month_Average_2026_08",
        ]:
            blank_checks += 1
            if actual[field].strip():
                issues.append(f"Unavailable value populated: {code} | {field}")

        for row in states:
            missing_state_checks += 1
            if (
                row["IVI_Match_Status"] != "NO_IVI_CODE"
                or row["IVI_3Month_Average_2025_08"].strip()
                or row["IVI_3Month_Average_2026_08"].strip()
            ):
                issues.append(f"Unavailable state evidence mismatch: {code} | {row['State']}")

    elif match_status == "MATCHED":
        baseline = Decimal(original["National_IVI_3Month_Average_2025_08"])
        latest = Decimal(original["National_IVI_3Month_Average_2026_08"])
        if (
            not baseline.is_finite() or not latest.is_finite()
            or baseline < 0 or latest < 0
        ):
            raise ValueError(f"Invalid national values: {code}")

        with localcontext() as context:
            context.prec = 60
            change = latest - baseline
            compare_numeric(actual[absolute_col], change, code, absolute_col)
            if baseline > 0:
                expected_status = "CALCULATED"
                compare_numeric(actual[fraction_col], change / baseline, code, fraction_col)
            else:
                expected_status = "ZERO_BASELINE_NO_PERCENT_CHANGE"
                blank_checks += 1
                if actual[fraction_col].strip():
                    issues.append(f"Zero-baseline growth populated: {code}")

        for date in ["2025_08", "2026_08"]:
            national = Decimal(original[f"National_IVI_3Month_Average_{date}"])
            values = []
            for row in states:
                raw = row[f"IVI_3Month_Average_{date}"]
                if row["IVI_Match_Status"] != "MATCHED" or not raw.strip():
                    raise ValueError(f"Matched national code lacks state value: {code}")
                value = Decimal(raw)
                if not value.is_finite() or value < 0:
                    raise ValueError(f"Invalid state value: {code} | {row['State']}")
                values.append(value)

            gap = abs(national - sum(values, Decimal(0)))
            maximum_gap = max(maximum_gap, gap)
            state_sum_checks += 1
            if gap > Decimal("0.0001"):
                issues.append(f"National/state level mismatch: {code} | {date} | gap={gap}")

    else:
        raise ValueError(f"Unknown national match status: {code}")

    if actual[status_col] != expected_status:
        issues.append(f"Wrong calculation status: {code}")

    for phrase in [
        "three-month advertisement moving averages",
        "May 2025 and May 2035",
        "do not subtract or combine",
        "Neither is CME-specific",
    ]:
        if phrase not in actual[note_col]:
            issues.append(f"Time-horizon boundary missing: {code} | {phrase}")

statuses = Counter(row[status_col] for row in result_rows)
if statuses != Counter({"CALCULATED": 38, "NO_IVI_CODE": 1}):
    issues.append(f"Unexpected calculation statuses: {dict(statuses)}")

changed = [
    path.name for path in paths
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]
]
if changed:
    issues.append(f"Files changed: {changed}")

print(f"RESULT ROWS: {len(result_rows)}")
print(f"UNIQUE OCCUPATIONS: {len(result)}")
print(f"ORIGINAL CELLS COMPARED: {source_checks}")
print(f"DECIMAL CALCULATED VALUES CHECKED: {numeric_checks}")
print(f"REQUIRED BLANK VALUES CHECKED: {blank_checks}")
print(f"NATIONAL/STATE LEVEL SUM COMPARISONS: {state_sum_checks}")
print(f"UNAVAILABLE STATE ROWS CHECKED: {missing_state_checks}")
print(f"MAXIMUM ABSOLUTE NATIONAL/STATE GAP: {maximum_gap}")
print(f"CALCULATION STATUS: {dict(statuses)}")
print(f"INPUT AND RESULT FILES CHANGED: {len(changed)}")
print(f"ISSUES: {len(issues)}")

for issue in issues[:20]:
    print(f"  {issue}")
if issues:
    raise ValueError("Q2 national IVI validation failed")

print("Q2 NATIONAL IVI VALIDATION: PASSED")
print(
    "BOUNDARY: Checks calculations and level reconciliation. "
    "Does not validate CME-specific demand or average state growth rates."
)

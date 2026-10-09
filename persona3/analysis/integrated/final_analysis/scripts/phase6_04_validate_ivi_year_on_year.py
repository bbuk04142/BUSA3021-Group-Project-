import csv
import hashlib
from collections import Counter
from decimal import Decimal, localcontext
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
phase6 = repo / "persona3/analysis/integrated/final_analysis"

source_path = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q2_Occupation_State_Evidence.csv"
)
result_path = (
    phase6 / "outputs/analysis/phase6_03_occupation_state_ivi_yoy.csv"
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
        raise ValueError(f"Malformed CSV row: {path.name}")
    return columns, rows

source_columns, source_rows = read_csv(source_path)
result_columns, result_rows = read_csv(result_path)

key_columns = ["ANZSCO_v13_Unit_Group", "State"]

def index_rows(rows, label):
    indexed = {}
    for row in rows:
        key = tuple(row[column] for column in key_columns)
        if any(not value.strip() for value in key):
            raise ValueError(f"Blank key in {label}")
        if key in indexed:
            raise ValueError(f"Duplicate key in {label}: {key}")
        indexed[key] = row
    return indexed

source = index_rows(source_rows, "source")
result = index_rows(result_rows, "result")

absolute_column = "IVI_YoY_Absolute_Change_2025_08_to_2026_08"
fraction_column = "IVI_YoY_Growth_Fraction_2025_08_to_2026_08"
status_column = "IVI_YoY_Calculation_Status"
note_column = "IVI_YoY_Use_Note"

expected_columns = source_columns + [
    absolute_column, fraction_column, status_column, note_column
]
if result_columns != expected_columns:
    raise ValueError("Output columns or column order differ from specification")
if source.keys() != result.keys():
    raise ValueError("Source and result key sets differ")
if len(source) != 312:
    raise ValueError("Unexpected source row count")

issues = []
original_cells = 0
numeric_checks = 0
blank_checks = 0
status_checks = 0
note_checks = 0

def compare_number(raw_value, expected, key, field):
    global numeric_checks
    numeric_checks += 1
    if not raw_value.strip():
        issues.append(f"Missing calculated value: {key} | {field}")
        return

    try:
        actual = Decimal(raw_value)
    except Exception:
        issues.append(f"Invalid calculated value: {key} | {field}")
        return

    if not actual.is_finite():
        issues.append(f"Non-finite calculated value: {key} | {field}")
        return

    tolerance = max(
        Decimal("1e-8"),
        abs(expected) * Decimal("1e-12")
    )
    if abs(actual - expected) > tolerance:
        issues.append(f"Calculation mismatch: {key} | {field}")

def check_blank(row, key, field):
    global blank_checks
    blank_checks += 1
    if row[field].strip():
        issues.append(f"Expected blank: {key} | {field}")

for key, original in source.items():
    calculated = result[key]

    for field in source_columns:
        original_cells += 1
        if original[field] != calculated[field]:
            issues.append(f"Original value changed: {key} | {field}")

    match_status = original["IVI_Match_Status"]
    baseline_raw = original["IVI_3Month_Average_2025_08"]
    latest_raw = original["IVI_3Month_Average_2026_08"]

    if match_status == "NO_IVI_CODE":
        if baseline_raw.strip() or latest_raw.strip():
            raise ValueError(f"Unavailable source has IVI values: {key}")
        expected_status = "NO_IVI_CODE"
        check_blank(calculated, key, absolute_column)
        check_blank(calculated, key, fraction_column)

    elif match_status == "MATCHED":
        baseline = Decimal(baseline_raw)
        latest = Decimal(latest_raw)

        if (
            not baseline.is_finite() or not latest.is_finite()
            or baseline < 0 or latest < 0
        ):
            raise ValueError(f"Invalid source IVI value: {key}")

        with localcontext() as decimal_context:
            decimal_context.prec = 40
            absolute = latest - baseline
            compare_number(
                calculated[absolute_column], absolute, key, absolute_column
            )

            if baseline == 0:
                expected_status = "ZERO_BASELINE_NO_PERCENT_CHANGE"
                check_blank(calculated, key, fraction_column)
            else:
                expected_status = "CALCULATED"
                compare_number(
                    calculated[fraction_column],
                    absolute / baseline,
                    key, fraction_column
                )
    else:
        raise ValueError(f"Unexpected source match status: {key}")

    status_checks += 1
    if calculated[status_column] != expected_status:
        issues.append(f"Wrong calculation status: {key}")

    note_checks += 1
    note = calculated[note_column]
    if not (
        "three-month moving averages" in note
        and "not CME vacancy growth or shortage severity" in note
    ):
        issues.append(f"Required interpretation boundary missing: {key}")

statuses = Counter(row[status_column] for row in result_rows)
expected_statuses = Counter({
    "CALCULATED": 297,
    "NO_IVI_CODE": 8,
    "ZERO_BASELINE_NO_PERCENT_CHANGE": 7,
})
if statuses != expected_statuses:
    issues.append(f"Unexpected status counts: {dict(statuses)}")

changed = [
    path.name for path in paths
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]
]
if changed:
    issues.append(f"Files changed during validation: {changed}")

print(f"SOURCE ROWS: {len(source_rows)}")
print(f"RESULT ROWS: {len(result_rows)}")
print(f"UNIQUE RESULT KEYS: {len(result)}")
print(f"ORIGINAL CELLS COMPARED: {original_cells}")
print(f"DECIMAL CALCULATION VALUES CHECKED: {numeric_checks}")
print(f"REQUIRED BLANK VALUES CHECKED: {blank_checks}")
print(f"CALCULATION STATUSES CHECKED: {status_checks}")
print(f"USE NOTES CHECKED: {note_checks}")
print(f"STATUS COUNTS: {dict(statuses)}")

print("\nZERO-BASELINE ROWS")
for key, row in result.items():
    if row[status_column] == "ZERO_BASELINE_NO_PERCENT_CHANGE":
        print(
            f"  {key[0]} | {key[1]} "
            f"| latest={row['IVI_3Month_Average_2026_08']} "
            f"| absolute_change={row[absolute_column]}"
        )

print(f"\nINPUT AND RESULT FILES CHANGED: {len(changed)}")
print(f"ISSUES: {len(issues)}")
for issue in issues[:20]:
    print(f"  {issue}")

if issues:
    raise ValueError("Independent IVI year-on-year validation failed")

print("INDEPENDENT CALCULATION VALIDATION: PASSED")
print("BOUNDARY: Validates the calculation, not CME demand or shortage severity.")

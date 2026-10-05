from pathlib import Path
import csv
from collections import Counter

repo = Path(__file__).resolve().parents[4]
delivery = repo / "persona3/analysis/integrated/final_delivery"

specs = [
    (
        "Persona3_Q1_Sector_State_Context.csv",
        40,
        ["CME_Sector", "State"],
        "One CME sector and state per row."
    ),
    (
        "Persona3_Q1_Sector_Occupation_State_Detail.csv",
        480,
        ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"],
        "One sector, occupation and state per row."
    ),
    (
        "Persona3_Q2_Occupation_Summary.csv",
        39,
        ["ANZSCO_v13_Unit_Group"],
        "One occupation per row."
    ),
    (
        "Persona3_Q2_Occupation_State_Evidence.csv",
        312,
        ["ANZSCO_v13_Unit_Group", "State"],
        "One occupation and state per row."
    ),
    (
        "Persona3_Q3_Candidate_State_Evidence.csv",
        88,
        ["ANZSCO_v13_Unit_Group", "State"],
        "One candidate occupation and state per row."
    ),
    (
        "Persona3_WCM_Organisation_Context.csv",
        13,
        ["Analysis_Record_ID"],
        "One source observation per row; multiple metrics per organisation."
    ),
]

issues = []
total_fields = 0
unique_fields = set()

for filename, expected_rows, keys, grain in specs:
    path = delivery / filename
    if not path.is_file():
        raise FileNotFoundError(path)

    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        rows = list(reader)

    print(f"\nFILE: {filename}")
    print(f"ROWS: {len(rows)} | COLUMNS: {len(fields)}")
    print(f"GRAIN: {grain}")
    print(f"KEY: {' + '.join(keys)}")

    if len(fields) != len(set(fields)):
        issues.append(f"{filename}: duplicate column names")
    if len(rows) != expected_rows:
        issues.append(f"{filename}: unexpected row count")

    missing_keys = [key for key in keys if key not in fields]
    if missing_keys:
        issues.append(f"{filename}: missing key columns {missing_keys}")
    else:
        key_counts = Counter(tuple(row[key] for key in keys) for row in rows)
        duplicates = sum(count - 1 for count in key_counts.values())
        blank_keys = sum(
            any(not row[key].strip() for key in keys) for row in rows
        )
        print(f"DUPLICATE KEYS: {duplicates} | BLANK KEYS: {blank_keys}")
        if duplicates or blank_keys:
            issues.append(f"{filename}: duplicate or blank keys")

    print("FIELDS: position | name | populated | blank")
    for position, field in enumerate(fields, start=1):
        populated = sum(
            row.get(field) is not None and bool(row[field].strip())
            for row in rows
        )
        print(
            f"  {position:02d} | {field} | "
            f"{populated} | {len(rows) - populated}"
        )

    malformed = sum(
        None in row or any(value is None for value in row.values())
        for row in rows
    )
    if malformed:
        issues.append(f"{filename}: {malformed} malformed CSV rows")

    print("SELECTED STATUS VALUES:")
    for field in fields:
        if (
            field.endswith("_Status")
            or field in {
                "Mapping_Confidence",
                "Shortage_Interpretation_Status",
                "Team_Candidate_Tier",
                "Employee_Measure_Type",
                "Unit",
                "Metric",
            }
        ):
            counts = Counter(
                row.get(field, "").strip() or "<blank>" for row in rows
            )
            print(f"  {field}: {dict(counts)}")

    total_fields += len(fields)
    unique_fields.update(fields)

print("\nSUMMARY")
print(f"DELIVERY FILES CHECKED: {len(specs)}")
print(f"FILE-COLUMN DEFINITIONS REQUIRED: {total_fields}")
print(f"DISTINCT COLUMN NAMES: {len(unique_fields)}")
print(f"STRUCTURAL ISSUES: {len(issues)}")

for issue in issues:
    print(f"  ISSUE: {issue}")

print(
    "BOUNDARY: Blank-value counts are descriptive, not automatic errors. "
    "Missing evidence must remain distinct from observed zero. "
    "Units and meanings will be documented from source definitions, "
    "not inferred solely from numeric values."
)
print("PACKAGE STATUS: IN_PREPARATION")

if issues:
    raise ValueError("Dictionary field profile failed.")

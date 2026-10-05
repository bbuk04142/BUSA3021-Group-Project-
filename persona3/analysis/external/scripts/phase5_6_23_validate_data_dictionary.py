from pathlib import Path
from collections import Counter
import csv
import hashlib

repo = Path(__file__).resolve().parents[4]
delivery = repo / "persona3/analysis/integrated/final_delivery"

specs = [
    ("Persona3_Q1_Sector_State_Context.csv", 40, 32,
     ["CME_Sector", "State"], "COMPOSITE_KEY"),
    ("Persona3_Q1_Sector_Occupation_State_Detail.csv", 480, 42,
     ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"], "COMPOSITE_KEY"),
    ("Persona3_Q2_Occupation_Summary.csv", 39, 42,
     ["ANZSCO_v13_Unit_Group"], "PRIMARY_KEY"),
    ("Persona3_Q2_Occupation_State_Evidence.csv", 312, 46,
     ["ANZSCO_v13_Unit_Group", "State"], "COMPOSITE_KEY"),
    ("Persona3_Q3_Candidate_State_Evidence.csv", 88, 57,
     ["ANZSCO_v13_Unit_Group", "State"], "COMPOSITE_KEY"),
    ("Persona3_WCM_Organisation_Context.csv", 13, 22,
     ["Analysis_Record_ID"], "PRIMARY_KEY"),
]

issues = []

def read_csv(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        rows = list(reader)
    if len(fields) != len(set(fields)):
        issues.append(f"{path.name}: duplicate headers")
    if any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError(f"Malformed CSV rows: {path.name}")
    return fields, rows

dictionary_path = delivery / "Persona3_Data_Dictionary.csv"
source_path = delivery / "Persona3_Source_Index.csv"

_, dictionary = read_csv(dictionary_path)
_, sources = read_csv(source_path)

source_ids = [row["Source_ID"] for row in sources]
valid_ids = set(source_ids)
if len(source_ids) != len(valid_ids):
    issues.append("Source index: duplicate Source_ID")

required_metadata = [
    "Definition", "Recommended_Data_Type", "Unit", "Measure_Scope",
    "Reference_Period", "Source_IDs",
    "Aggregation_And_Use_Rule", "Blank_Meaning", "Row_Grain"
]

dictionary_keys = [
    (row["Delivery_File"], row["Column_Name"]) for row in dictionary
]
key_counts = Counter(dictionary_keys)
for key, count in key_counts.items():
    if count != 1:
        issues.append(f"Duplicate dictionary definition: {key}")

expected_files = {spec[0] for spec in specs}
extra_files = sorted(
    {row["Delivery_File"] for row in dictionary} - expected_files
)
if extra_files:
    issues.append(f"Unexpected dictionary files: {extra_files}")

# Hashes establish that this read-only check leaves its inputs unchanged.
input_paths = [
    delivery / spec[0] for spec in specs
] + [dictionary_path, source_path]
before_hashes = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in input_paths
}

columns_checked = 0
blank_counts_checked = 0
metadata_checks = 0
source_links_checked = 0
expected_dictionary_keys = set()

for filename, expected_rows, expected_columns, keys, key_role in specs:
    fields, data = read_csv(delivery / filename)
    section = [
        row for row in dictionary if row["Delivery_File"] == filename
    ]
    section_index = {
        row["Column_Name"]: row for row in section
    }

    print(f"\nFILE: {filename}")
    print(f"ROWS: {len(data)} | COLUMNS: {len(fields)}")
    print(f"DICTIONARY DEFINITIONS: {len(section)}")

    if len(data) != expected_rows or len(fields) != expected_columns:
        issues.append(f"{filename}: unexpected dimensions")

    actual_column_set = set(fields)
    defined_column_set = set(section_index)
    if actual_column_set != defined_column_set:
        issues.append(
            f"{filename}: missing definitions="
            f"{sorted(actual_column_set - defined_column_set)}; "
            f"extra definitions={sorted(defined_column_set - actual_column_set)}"
        )

    missing_keys = [key for key in keys if key not in actual_column_set]
    if missing_keys:
        issues.append(f"{filename}: missing key columns {missing_keys}")
    else:
        observed_keys = [
            tuple(row[key] for key in keys) for row in data
        ]
        duplicate_keys = len(observed_keys) - len(set(observed_keys))
        blank_keys = sum(
            any(not row[key].strip() for key in keys) for row in data
        )
        print(
            f"DUPLICATE KEYS: {duplicate_keys} | BLANK KEYS: {blank_keys}"
        )
        if duplicate_keys or blank_keys:
            issues.append(f"{filename}: duplicate or blank keys")

    for position, field in enumerate(fields, start=1):
        expected_dictionary_keys.add((filename, field))
        definition = section_index.get(field)
        if definition is None:
            continue

        columns_checked += 1
        if definition["Column_Position"] != str(position):
            issues.append(f"{filename}: incorrect position for {field}")

        expected_role = key_role if field in keys else "NON_KEY"
        if definition["Key_Role"] != expected_role:
            issues.append(f"{filename}: incorrect key role for {field}")

        populated = sum(bool(row[field].strip()) for row in data)
        blank = len(data) - populated
        for name, expected in [
            ("Observed_Populated_Rows", populated),
            ("Observed_Blank_Rows", blank),
        ]:
            blank_counts_checked += 1
            if definition[name] != str(expected):
                issues.append(f"{filename}: {field}: incorrect {name}")

        for name in required_metadata:
            metadata_checks += 1
            if not definition[name].strip():
                issues.append(f"{filename}: {field}: missing {name}")

        for source_id in definition["Source_IDs"].split(";"):
            source_id = source_id.strip()
            source_links_checked += 1
            if source_id not in valid_ids:
                issues.append(
                    f"{filename}: {field}: unknown Source_ID {source_id}"
                )

    print("COLUMN AND METADATA CHECKS: COMPLETED")

if set(dictionary_keys) != expected_dictionary_keys:
    issues.append("Dictionary file-column coverage differs from the six CSVs.")
if len(dictionary) != 241:
    issues.append(f"Expected 241 definitions; found {len(dictionary)}.")

# Guard the distinction between unknown evidence and observed zero.
for filename, field, expected_blank in [
    ("Persona3_Q1_Sector_State_Context.csv",
     "Sector_State_CME_Organisation_Count", 40),
    ("Persona3_Q3_Candidate_State_Evidence.csv",
     "Actual_Affected_CME_Organisation_Count", 88),
]:
    _, rows = read_csv(delivery / filename)
    blank = sum(not row[field].strip() for row in rows)
    if blank != expected_blank:
        issues.append(f"{filename}: unavailable count field unexpectedly populated")

changed_inputs = [
    path.name for path in input_paths
    if hashlib.sha256(path.read_bytes()).hexdigest() != before_hashes[path]
]
if changed_inputs:
    issues.append(f"Inputs changed during validation: {changed_inputs}")

print("\nSUMMARY")
print(f"DELIVERY FILES CHECKED: {len(specs)}")
print(f"DICTIONARY DEFINITIONS: {len(dictionary)}")
print(f"COLUMN POSITIONS AND KEY ROLES CHECKED: {columns_checked}")
print(f"POPULATED/BLANK COUNTS CHECKED: {blank_counts_checked}")
print(f"REQUIRED METADATA CHECKS: {metadata_checks}")
print(f"SOURCE-ID REFERENCES CHECKED: {source_links_checked}")
print(f"INPUT FILES CHANGED: {len(changed_inputs)}")
print(f"ISSUES: {len(issues)}")
for issue in issues:
    print(f"  ISSUE: {issue}")

print(
    "BOUNDARY: Structural dictionary coverage, metadata presence, source-ID "
    "validity and recorded blank counts were checked. This does not "
    "independently establish the semantic accuracy of every definition "
    "or revalidate every original-source value."
)

if issues:
    print("DICTIONARY VALIDATION: FAILED")
    raise ValueError("Data dictionary validation failed.")

print("DICTIONARY VALIDATION: PASSED")
print("PACKAGE STATUS: IN_PREPARATION")

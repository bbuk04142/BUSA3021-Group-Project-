import csv
import hashlib
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
results = analysis / "outputs/analysis"
destination = analysis / "handover/powerbi_data"

context_path = results / "phase6_06_q1_sector_state_comparison.csv"
detail_path = results / "phase6_05_q1_detail_with_ivi_yoy.csv"
occupation_path = results / "phase6_15_q2_national_evidence_comparison.csv"
state_path = results / "phase6_03_occupation_state_ivi_yoy.csv"
action_path = results / "phase6_20_q3_recommendation_actions.csv"

paths = [
    context_path, detail_path, occupation_path, state_path, action_path
]
before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

def read_rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames or []
        if len(columns) != len(set(columns)):
            raise ValueError(f"Duplicate columns: {path.name}")
        if not set(required).issubset(columns):
            raise ValueError(f"Required columns missing: {path.name}")
        rows = list(reader)
    if any(None in row or any(value is None for value in row.values())
           for row in rows):
        raise ValueError(f"Malformed CSV: {path.name}")
    return rows

def validate_keys(rows, keys, expected_count, label):
    values = [tuple(row[key] for key in keys) for row in rows]
    if len(rows) != expected_count:
        raise ValueError(f"{label}: unexpected row count {len(rows)}")
    if len(set(values)) != len(values):
        raise ValueError(f"{label}: duplicate keys")
    if any(any(not value.strip() for value in key) for key in values):
        raise ValueError(f"{label}: blank keys")

context = read_rows(context_path, ["CME_Sector", "State", "State_Name"])
detail = read_rows(detail_path, [
    "CME_Sector", "ANZSCO_v13_Unit_Group", "State"
])
occupations = read_rows(occupation_path, ["ANZSCO_v13_Unit_Group"])
state_evidence = read_rows(state_path, ["ANZSCO_v13_Unit_Group", "State"])
actions = read_rows(action_path, [
    "Recommendation_ID", "Occupation_Codes", "Occupation_Count"
])

validate_keys(context, ["CME_Sector", "State"], 40, "Q1 context")
validate_keys(
    detail, ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"],
    480, "Q1 detail"
)
validate_keys(occupations, ["ANZSCO_v13_Unit_Group"], 39, "Q2 occupations")
validate_keys(
    state_evidence, ["ANZSCO_v13_Unit_Group", "State"],
    312, "State evidence"
)
validate_keys(actions, ["Recommendation_ID"], 5, "Actions")

sector_codes = {row["CME_Sector"] for row in context}
occupation_codes = {
    row["ANZSCO_v13_Unit_Group"] for row in occupations
}
expected_states = {"NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}

if len(sector_codes) != 5:
    raise ValueError("Unexpected sector scope")

state_names = {}
for row in context:
    code, name = row["State"], row["State_Name"]
    if not name.strip():
        raise ValueError(f"Blank state name: {code}")
    if code in state_names and state_names[code] != name:
        raise ValueError(f"Inconsistent state name: {code}")
    state_names[code] = name

if set(state_names) != expected_states:
    raise ValueError("Unexpected context state scope")
if {row["State"] for row in state_evidence} != expected_states:
    raise ValueError("Unexpected IVI state scope")
if {row["CME_Sector"] for row in detail} != sector_codes:
    raise ValueError("Detail sector scope differs from context")

for row in detail:
    if row["ANZSCO_v13_Unit_Group"] not in occupation_codes:
        raise ValueError("Unknown detail occupation code")

sector_pairs = {
    (row["CME_Sector"], row["ANZSCO_v13_Unit_Group"])
    for row in detail
}
if len(sector_pairs) != 60:
    raise ValueError("Unexpected sector-occupation pair count")

for sector, code in sector_pairs:
    states = {
        row["State"] for row in detail
        if row["CME_Sector"] == sector
        and row["ANZSCO_v13_Unit_Group"] == code
    }
    if states != expected_states:
        raise ValueError(f"Incomplete linked detail states: {sector} / {code}")

action_pairs = set()
for row in actions:
    codes = [
        code.strip() for code in row["Occupation_Codes"].split(";")
        if code.strip()
    ]
    if len(codes) != len(set(codes)):
        raise ValueError(f"Duplicate action codes: {row['Recommendation_ID']}")
    if row["Occupation_Count"] != str(len(codes)):
        raise ValueError(f"Action count differs: {row['Recommendation_ID']}")
    for code in codes:
        if code not in occupation_codes:
            raise ValueError(f"Unknown action occupation: {code}")
        action_pairs.add((row["Recommendation_ID"], code))

if len(action_pairs) != 18:
    raise ValueError("Unexpected action-occupation pair count")

outputs = [
    (
        "Dim_Sector.csv",
        ["CME_Sector"],
        [{"CME_Sector": sector} for sector in sorted(sector_codes)],
        ["CME_Sector"], 5,
    ),
    (
        "Dim_State.csv",
        ["State", "State_Name"],
        [
            {"State": code, "State_Name": state_names[code]}
            for code in sorted(state_names)
        ],
        ["State"], 8,
    ),
    (
        "Bridge_Sector_Occupation.csv",
        ["CME_Sector", "ANZSCO_v13_Unit_Group"],
        [
            {"CME_Sector": sector, "ANZSCO_v13_Unit_Group": code}
            for sector, code in sorted(sector_pairs)
        ],
        ["CME_Sector", "ANZSCO_v13_Unit_Group"], 60,
    ),
    (
        "Bridge_Action_Occupation.csv",
        ["Recommendation_ID", "ANZSCO_v13_Unit_Group"],
        [
            {"Recommendation_ID": action, "ANZSCO_v13_Unit_Group": code}
            for action, code in sorted(action_pairs)
        ],
        ["Recommendation_ID", "ANZSCO_v13_Unit_Group"], 18,
    ),
]

for name, fields, rows, keys, count in outputs:
    validate_keys(rows, keys, count, name)

for path, digest in before.items():
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input changed: {path.name}")

destination.mkdir(parents=True, exist_ok=True)

for name, fields, rows, keys, count in outputs:
    path = destination / name
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    written = read_rows(path, fields)
    validate_keys(written, keys, count, name)
    if written != rows:
        raise ValueError(f"Write/read mismatch: {name}")
    print(f"  {name}: PASSED | rows={len(written)}")

written_sector_pairs = {
    (row["CME_Sector"], row["ANZSCO_v13_Unit_Group"])
    for row in read_rows(
        destination / "Bridge_Sector_Occupation.csv",
        ["CME_Sector", "ANZSCO_v13_Unit_Group"],
    )
}
written_action_pairs = {
    (row["Recommendation_ID"], row["ANZSCO_v13_Unit_Group"])
    for row in read_rows(
        destination / "Bridge_Action_Occupation.csv",
        ["Recommendation_ID", "ANZSCO_v13_Unit_Group"],
    )
}
if written_sector_pairs != sector_pairs or written_action_pairs != action_pairs:
    raise ValueError("Written bridge coverage differs from source")

for path, digest in before.items():
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input changed: {path.name}")

print(f"\nOUTPUT FOLDER: {destination}")
print(f"FILES CREATED OR REFRESHED: {len(outputs)}")
print("SECTOR DIMENSION ROWS: 5")
print("STATE DIMENSION ROWS: 8")
print("SECTOR-OCCUPATION BRIDGE ROWS: 60")
print("ACTION-OCCUPATION BRIDGE ROWS: 18")
print("UNKNOWN OCCUPATION REFERENCES: 0")
print("DUPLICATE OUTPUT KEYS: 0")
print("BRIDGE SOURCE COVERAGE: PASSED")
print("INPUT FILES CHANGED: 0")
print("WRITE/READ CHECKS: PASSED")
print("ISSUES: 0")
print("POWER BI DIMENSION AND BRIDGE PREPARATION: PASSED")
print(
    "BOUNDARY: Bridge rows preserve selected analytical links, not confirmed "
    "CME employment or employer exposure. Power BI relationships and "
    "filter propagation have not yet been implemented or tested."
)

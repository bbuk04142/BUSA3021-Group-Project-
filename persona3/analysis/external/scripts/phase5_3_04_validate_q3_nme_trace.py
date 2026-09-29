import csv
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)

source_columns, source = read_csv(
    external / "outputs/prepared/phase4_5_q3_candidate_state_ivi.csv"
)
trace_columns, trace = read_csv(
    external / "outputs/prepared/phase5_3_q3_candidate_state_nme_trace.csv"
)
_, nme = read_csv(
    repo / "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv"
)

issues = []
nme_by_id = {row["Record_ID"]: row for row in nme}
if len(nme_by_id) != len(nme):
    issues.append("Duplicate NME Record_ID")

def key(row):
    return row["ANZSCO_v13_Unit_Group"], row["State"]

source_by_key = {key(row): row for row in source}
trace_by_key = {key(row): row for row in trace}
if len(source_by_key) != len(source) or len(trace_by_key) != len(trace):
    issues.append("Duplicate occupation-state key")
if set(source_by_key) != set(trace_by_key):
    issues.append("Source and trace occupation-state keys differ")
if trace_columns[:len(source_columns)] != source_columns:
    issues.append("Original Q3 column order changed")

original_cells_checked = 0
national_id_checks = 0
state_id_checks = 0

for row_key, row in trace_by_key.items():
    original = source_by_key.get(row_key)
    if original is None:
        continue

    for column in source_columns:
        original_cells_checked += 1
        if row[column] != original[column]:
            issues.append(f"Original Q3 value changed: {row_key} | {column}")

    sectors = [s.strip() for s in row["CME_Sectors"].split(";") if s.strip()]
    ids = [
        item.strip()
        for item in row["NME_National_Candidate_Sectors_Record_IDs"].split(";")
        if item.strip()
    ]
    if len(ids) != len(sectors):
        issues.append(f"Sector and Record_ID counts differ: {row_key}")
        continue

    national_total = Decimal(0)
    for sector, record_id in zip(sectors, ids):
        record = nme_by_id.get(record_id)
        if record is None:
            issues.append(f"Unknown national Record_ID: {row_key} | {record_id}")
            continue
        if (
            record["Record_Level"] != "Industry"
            or record["Industry"] != sector
            or record["Metric"] != "Total_CME_Organisations"
        ):
            issues.append(f"Wrong national Record_ID mapping: {row_key} | {record_id}")
        national_total += Decimal(record["Value"])
        national_id_checks += 1

    if national_total != Decimal(row["Potentially_Exposed_CME_Organisations_Context"]):
        issues.append(f"National sector context value mismatch: {row_key}")

    state_id = row["NME_All_Sector_State_Organisations_Record_ID"]
    state_record = nme_by_id.get(state_id)
    if state_record is None:
        issues.append(f"Unknown state Record_ID: {row_key} | {state_id}")
    else:
        if (
            state_record["Record_Level"] != "State"
            or state_record["State"] != row["State"]
            or state_record["Metric"] != "Total_CME_Organisations"
            or Decimal(state_record["Value"]) != Decimal(row["State_All_CME_Organisations"])
        ):
            issues.append(f"Wrong state Record_ID mapping or value: {row_key}")
        state_id_checks += 1

    if "not a count of organisations affected" not in row["NME_National_Sector_Context_Use"]:
        issues.append(f"National context boundary missing: {row_key}")
    if "not a candidate-sector-by-state organisation count" not in row["NME_State_Context_Use"]:
        issues.append(f"State context boundary missing: {row_key}")

print(f"SOURCE ROWS: {len(source)}")
print(f"TRACE ROWS: {len(trace)}")
print(f"UNIQUE TRACE KEYS: {len(trace_by_key)}")
print(f"ORIGINAL Q3 CELLS COMPARED: {original_cells_checked}")
print(f"NATIONAL SECTOR RECORD IDs CHECKED: {national_id_checks}")
print(f"ALL-SECTOR STATE RECORD IDs CHECKED: {state_id_checks}")
print(f"ISSUES: {len(issues)}")
for issue in issues[:30]:
    print(f"  {issue}")

if issues:
    raise ValueError("Q3 NME trace validation failed")

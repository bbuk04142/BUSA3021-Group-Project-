import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)

base_columns, base = read_csv(
    external / "outputs/prepared/phase4_4_q1_sector_state_context.csv"
)
trace_columns, trace = read_csv(
    external / "outputs/prepared/phase5_2_q1_sector_state_nme_trace.csv"
)
_, nme = read_csv(
    repo / "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv"
)

issues = []
base_by_key = {(r["CME_Sector"], r["State"]): r for r in base}
trace_by_key = {(r["CME_Sector"], r["State"]): r for r in trace}
nme_by_id = {r["Record_ID"]: r for r in nme}

if len(base_by_key) != len(base):
    issues.append("Duplicate key in Q1 base")
if len(trace_by_key) != len(trace):
    issues.append("Duplicate key in Q1 trace")
if len(nme_by_id) != len(nme):
    issues.append("Duplicate Record_ID in NME master")
if set(base_by_key) != set(trace_by_key):
    issues.append("Q1 base and trace keys differ")
if trace_columns[:len(base_columns)] != base_columns:
    issues.append("Original Q1 column order changed")

specs = (
    ("NME_Sector_Organisations_Record_ID", "Industry", "Total_CME_Organisations",
     "Team_Q1_Context_Sector_National_CME_Organisations"),
    ("NME_Sector_Turnover_Record_ID", "Industry", "Combined_Turnover_AUD",
     "Team_Q1_Context_Sector_National_Turnover_AUD"),
    ("NME_Sector_Assets_Record_ID", "Industry", "Combined_Assets_AUD",
     "Team_Q1_Context_Sector_National_Assets_AUD"),
    ("NME_Sector_Employment_Record_ID", "Industry", "Direct_Employment",
     "Team_Q1_Context_Sector_National_Direct_Employment"),
    ("NME_State_Organisations_Record_ID", "State", "Total_CME_Organisations",
     "Team_Q1_Context_State_All_CME_Organisations"),
    ("NME_State_Turnover_Record_ID", "State", "Combined_Turnover_AUD",
     "Team_Q1_Context_State_All_CME_Turnover_AUD"),
    ("NME_State_Employment_Record_ID", "State", "Direct_Employment",
     "Team_Q1_Context_State_All_CME_Direct_Employment"),
    ("NME_Top100_Sector_State_Turnover_Record_ID", "State x Industry",
     "Top100_State_Industry_Turnover_AUD",
     "Team_Q1_State_Top100_Sector_State_Turnover_AUD"),
)

original_cells_checked = 0
id_value_checks = 0
status = Counter()

for key, row in trace_by_key.items():
    original = base_by_key.get(key)
    if original is None:
        continue

    for column in base_columns:
        original_cells_checked += 1
        if row[column] != original[column]:
            issues.append(f"Original field changed: {key} | {column}")

    sector, state = key
    for id_column, level, metric, value_column in specs:
        record_id = row[id_column]
        original_value = original[value_column]

        if not record_id:
            if level != "State x Industry" or original_value.strip():
                issues.append(f"Unexpected missing Record_ID: {key} | {id_column}")
            continue

        record = nme_by_id.get(record_id)
        if record is None:
            issues.append(f"Unknown Record_ID: {record_id}")
            continue

        expected_industry = sector if level != "State" else ""
        expected_state = state if level != "Industry" else ""
        if (
            record["Record_Level"] != level
            or record["Industry"] != expected_industry
            or record["State"] != expected_state
            or record["Metric"] != metric
        ):
            issues.append(f"Record_ID points to wrong NME grain or metric: {key} | {record_id}")
        if not original_value.strip() or Decimal(original_value) != Decimal(record["Value"]):
            issues.append(f"Record_ID value mismatch: {key} | {record_id}")
        id_value_checks += 1

    top100_id = row["NME_Top100_Sector_State_Turnover_Record_ID"]
    expected_status = "OBSERVED_TOP100_ONLY" if top100_id else "NOT_REPORTED"
    if row["NME_Top100_Sector_State_Record_Status"] != expected_status:
        issues.append(f"Incorrect Top100 status: {key}")
    if not top100_id and original["Team_Q1_Context_Top100_Sector_State_Turnover_AUD"].strip():
        issues.append(f"Second Top100 field has a value without source ID: {key}")
    status[expected_status] += 1

print(f"BASE ROWS: {len(base)}")
print(f"TRACE ROWS: {len(trace)}")
print(f"UNIQUE TRACE KEYS: {len(trace_by_key)}")
print(f"ORIGINAL Q1 CELLS COMPARED: {original_cells_checked}")
print(f"NME RECORD IDs AND VALUES CHECKED: {id_value_checks}")
print(f"TOP100 STATUS: {dict(status)}")
print(f"ISSUES: {len(issues)}")
for issue in issues[:30]:
    print(f"  {issue}")

if issues:
    raise ValueError("Q1 NME trace validation failed")

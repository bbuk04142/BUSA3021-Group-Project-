import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

q3 = read_csv(
    external / "outputs/prepared/phase4_5_q3_candidate_state_ivi.csv"
)
nme = read_csv(
    repo / "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv"
)

industry_records = {}
state_records = {}
issues = []

for record in nme:
    if record["Metric"] != "Total_CME_Organisations":
        continue
    if record["Record_Level"] == "Industry":
        key, target = record["Industry"], industry_records
    elif record["Record_Level"] == "State":
        key, target = record["State"], state_records
    else:
        continue
    if key in target:
        issues.append(f"Duplicate NME organisation key: {record['Record_Level']} | {key}")
    target[key] = record

keys = set()
sector_sets = Counter()
context_checks = 0
state_checks = 0

for row in q3:
    code, state = row["ANZSCO_v13_Unit_Group"], row["State"]
    key = (code, state)
    if key in keys:
        issues.append(f"Duplicate Q3 occupation-state key: {key}")
    keys.add(key)

    sectors = [s.strip() for s in row["CME_Sectors"].split(";") if s.strip()]
    if not sectors or len(sectors) != len(set(sectors)):
        issues.append(f"Missing or duplicate candidate sector: {key}")
        continue
    if Decimal(row["Candidate_Sector_Count"]) != Decimal(len(sectors)):
        issues.append(f"Candidate sector count mismatch: {key}")

    missing = [sector for sector in sectors if sector not in industry_records]
    if missing:
        issues.append(f"NME national sector record missing: {key} | {missing}")
    else:
        national_sector_sum = sum(
            Decimal(industry_records[sector]["Value"]) for sector in sectors
        )
        if Decimal(row["Potentially_Exposed_CME_Organisations_Context"]) != national_sector_sum:
            issues.append(f"National sector context mismatch: {key}")
        context_checks += 1
        sector_sets[tuple(sectors)] += 1

    state_record = state_records.get(state)
    if state_record is None:
        issues.append(f"NME all-sector state record missing: {key}")
    else:
        if Decimal(row["State_All_CME_Organisations"]) != Decimal(state_record["Value"]):
            issues.append(f"All-sector state value mismatch: {key}")
        state_checks += 1

print(f"Q3 ROWS: {len(q3)}")
print(f"UNIQUE OCCUPATION-STATE KEYS: {len(keys)}")
print(f"NATIONAL SECTOR CONTEXT COMPARISONS: {context_checks}")
print(f"ALL-SECTOR STATE COMPARISONS: {state_checks}")
print("CANDIDATE SECTOR SETS:")
for sectors, count in sector_sets.items():
    total = sum(Decimal(industry_records[s]["Value"]) for s in sectors)
    print(f"  {count} rows | {'; '.join(sectors)} | national_total={total}")
print(f"ISSUES: {len(issues)}")
for issue in issues[:30]:
    print(f"  {issue}")

if issues:
    raise ValueError("Q3 NME context validation failed")

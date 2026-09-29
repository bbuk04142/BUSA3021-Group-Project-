import csv
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
source_path = external / "outputs/prepared/phase4_5_q3_candidate_state_ivi.csv"
nme_path = repo / "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv"
destination = external / "outputs/prepared/phase5_3_q3_candidate_state_nme_trace.csv"

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)

original_columns, original_rows = read_csv(source_path)
_, nme_rows = read_csv(nme_path)

industry = {}
state = {}
for record in nme_rows:
    if record["Metric"] != "Total_CME_Organisations":
        continue
    if record["Record_Level"] == "Industry":
        if record["Industry"] in industry:
            raise ValueError(f"Duplicate industry: {record['Industry']}")
        industry[record["Industry"]] = record
    elif record["Record_Level"] == "State":
        if record["State"] in state:
            raise ValueError(f"Duplicate state: {record['State']}")
        state[record["State"]] = record

added_columns = [
    "NME_National_Candidate_Sectors_Record_IDs",
    "NME_All_Sector_State_Organisations_Record_ID",
    "NME_National_Sector_Context_Use",
    "NME_State_Context_Use",
]
output_rows = []
for original in original_rows:
    row = dict(original)
    sectors = [s.strip() for s in row["CME_Sectors"].split(";") if s.strip()]
    if not sectors or len(sectors) != len(set(sectors)):
        raise ValueError(f"Invalid sector list: {row['ANZSCO_v13_Unit_Group']}")

    sector_records = [industry[s] for s in sectors]
    state_record = state[row["State"]]
    sector_total = sum(Decimal(record["Value"]) for record in sector_records)

    if sector_total != Decimal(row["Potentially_Exposed_CME_Organisations_Context"]):
        raise ValueError(f"Sector context mismatch: {row['ANZSCO_v13_Unit_Group']}")
    if Decimal(state_record["Value"]) != Decimal(row["State_All_CME_Organisations"]):
        raise ValueError(f"State context mismatch: {row['State']}")

    row["NME_National_Candidate_Sectors_Record_IDs"] = "; ".join(
        record["Record_ID"] for record in sector_records
    )
    row["NME_All_Sector_State_Organisations_Record_ID"] = state_record["Record_ID"]
    row["NME_National_Sector_Context_Use"] = (
        "Sum of national organisation totals for the listed CME sectors; "
        "repeated across states; not a count of organisations affected by this occupation."
    )
    row["NME_State_Context_Use"] = (
        "All CME sectors in this state; repeated across occupations; "
        "not a candidate-sector-by-state organisation count."
    )
    output_rows.append(row)

keys = [(r["ANZSCO_v13_Unit_Group"], r["State"]) for r in output_rows]
if len(output_rows) != 88 or len(set(keys)) != 88:
    raise ValueError("Expected 88 unique Q3 occupation-state rows")

destination.parent.mkdir(parents=True, exist_ok=True)
with destination.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=original_columns + added_columns)
    writer.writeheader()
    writer.writerows(output_rows)

print(f"OUTPUT: {destination}")
print(f"ROWS: {len(output_rows)}")
print(f"UNIQUE OCCUPATION-STATE KEYS: {len(set(keys))}")
print(f"ORIGINAL COLUMNS RETAINED: {len(original_columns)}")
print(f"ADDED COLUMNS: {len(added_columns)}")
print("TRUCK DRIVER SOURCE-ID EXAMPLES:")
for row in output_rows:
    if row["ANZSCO_v13_Unit_Group"] == "7331" and row["State"] in ("NSW", "QLD"):
        print(
            f"  {row['State']} | "
            f"national_sector_ids={row['NME_National_Candidate_Sectors_Record_IDs']} | "
            f"all_sector_state_id={row['NME_All_Sector_State_Organisations_Record_ID']}"
        )
print(f"FILE SIZE: {destination.stat().st_size:,} bytes")

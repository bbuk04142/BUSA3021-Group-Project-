import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
source_path = external / "outputs/prepared/phase4_4_q1_sector_state_context.csv"
nme_path = repo / "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv"
destination = external / "outputs/prepared/phase5_2_q1_sector_state_nme_trace.csv"

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)

source_columns, source_rows = read_csv(source_path)
_, nme_rows = read_csv(nme_path)

nme_index = {}
for record in nme_rows:
    key = (
        record["Record_Level"],
        record["Industry"],
        record["State"],
        record["Metric"],
    )
    if key in nme_index:
        raise ValueError(f"Duplicate NME key: {key}")
    nme_index[key] = record

fields = (
    ("Industry", "Total_CME_Organisations",
     "Team_Q1_Context_Sector_National_CME_Organisations",
     "NME_Sector_Organisations_Record_ID"),
    ("Industry", "Combined_Turnover_AUD",
     "Team_Q1_Context_Sector_National_Turnover_AUD",
     "NME_Sector_Turnover_Record_ID"),
    ("Industry", "Combined_Assets_AUD",
     "Team_Q1_Context_Sector_National_Assets_AUD",
     "NME_Sector_Assets_Record_ID"),
    ("Industry", "Direct_Employment",
     "Team_Q1_Context_Sector_National_Direct_Employment",
     "NME_Sector_Employment_Record_ID"),
    ("State", "Total_CME_Organisations",
     "Team_Q1_Context_State_All_CME_Organisations",
     "NME_State_Organisations_Record_ID"),
    ("State", "Combined_Turnover_AUD",
     "Team_Q1_Context_State_All_CME_Turnover_AUD",
     "NME_State_Turnover_Record_ID"),
    ("State", "Direct_Employment",
     "Team_Q1_Context_State_All_CME_Direct_Employment",
     "NME_State_Employment_Record_ID"),
    ("State x Industry", "Top100_State_Industry_Turnover_AUD",
     "Team_Q1_State_Top100_Sector_State_Turnover_AUD",
     "NME_Top100_Sector_State_Turnover_Record_ID"),
)
added_columns = [item[3] for item in fields] + [
    "NME_Top100_Sector_State_Record_Status",
    "NME_Trace_Interpretation",
]

result = []
for original in source_rows:
    sector, state = original["CME_Sector"], original["State"]
    row = dict(original)

    for level, metric, source_column, id_column in fields:
        key = (
            level,
            sector if level != "State" else "",
            state if level != "Industry" else "",
            metric,
        )
        record = nme_index.get(key)
        source_value = original[source_column].strip()

        if record is None:
            if level != "State x Industry" or source_value:
                raise ValueError(f"Unexpected missing NME record: {key}")
            row[id_column] = ""
            continue

        if not source_value:
            raise ValueError(f"Missing Q1 value for existing NME record: {key}")
        if Decimal(source_value) != Decimal(record["Value"]):
            raise ValueError(f"Q1/NME value mismatch: {key}")
        row[id_column] = record["Record_ID"]

    top100_id = row["NME_Top100_Sector_State_Turnover_Record_ID"]
    row["NME_Top100_Sector_State_Record_Status"] = (
        "OBSERVED_TOP100_ONLY" if top100_id else "NOT_REPORTED"
    )
    row["NME_Trace_Interpretation"] = (
        "National sector totals and all-sector state totals have different grains; "
        "neither is a sector-state CME count. Top 100 turnover covers reported "
        "large organisations only; an unreported value is not zero."
    )
    result.append(row)

if len(result) != 40:
    raise ValueError(f"Expected 40 Q1 rows; found {len(result)}")
keys = [(row["CME_Sector"], row["State"]) for row in result]
if len(set(keys)) != len(keys):
    raise ValueError("Duplicate sector-state key")

destination.parent.mkdir(parents=True, exist_ok=True)
with destination.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=source_columns + added_columns)
    writer.writeheader()
    writer.writerows(result)

status = Counter(row["NME_Top100_Sector_State_Record_Status"] for row in result)
print(f"OUTPUT: {destination}")
print(f"ROWS: {len(result)}")
print(f"UNIQUE SECTOR-STATE KEYS: {len(set(keys))}")
print(f"ORIGINAL Q1 COLUMNS RETAINED: {len(source_columns)}")
print(f"NME RECORD-ID COLUMNS ADDED: {len(fields)}")
print(f"TOP100 STATUS: {dict(status)}")
print("NSW SOURCE-ID EXAMPLES:")
for row in result:
    if row["State"] == "NSW":
        print(
            f"  {row['CME_Sector']} | "
            f"sector_org={row['NME_Sector_Organisations_Record_ID']} | "
            f"state_org={row['NME_State_Organisations_Record_ID']} | "
            f"top100_turnover={row['NME_Top100_Sector_State_Turnover_Record_ID']}"
        )
print(f"FILE SIZE: {destination.stat().st_size:,} bytes")

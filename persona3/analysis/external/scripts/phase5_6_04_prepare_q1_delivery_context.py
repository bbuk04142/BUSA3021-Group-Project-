import csv
from collections import Counter
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
source_path = external / "outputs/prepared/phase5_2_q1_sector_state_nme_trace.csv"
delivery = repo / "persona3/analysis/integrated/final_delivery"
destination = delivery / "Persona3_Q1_Sector_State_Context.csv"

# Each output column below maps directly to one validated input column.
column_map = {
    "CME_Sector": "CME_Sector",
    "State": "State",
    "State_Name": "Team_Q1_Context_State_Name",
    "Mapped_ANZSIC_Divisions": "Team_Q1_Context_Mapped_ANZSIC_Divisions",
    "Mapping_Confidence": "Team_Q1_Context_Mapping_Confidence",
    "Sector_National_CME_Organisations": "Team_Q1_Context_Sector_National_CME_Organisations",
    "Sector_National_Turnover_AUD": "Team_Q1_Context_Sector_National_Turnover_AUD",
    "Sector_National_Assets_AUD": "Team_Q1_Context_Sector_National_Assets_AUD",
    "Sector_National_Direct_Employment": "Team_Q1_Context_Sector_National_Direct_Employment",
    "State_All_CME_Organisations": "Team_Q1_Context_State_All_CME_Organisations",
    "State_All_CME_Turnover_AUD": "Team_Q1_Context_State_All_CME_Turnover_AUD",
    "State_All_CME_Direct_Employment": "Team_Q1_Context_State_All_CME_Direct_Employment",
    "Top100_Sector_State_Turnover_AUD": "Team_Q1_State_Top100_Sector_State_Turnover_AUD",
    "Top100_Reporting_Status": "NME_Top100_Sector_State_Record_Status",
    "Sector_State_CME_Organisation_Count": "Team_Q1_Context_Sector_State_CME_Organisation_Count",
    "Sector_State_CME_Organisation_Count_Status": "Team_Q1_Context_Sector_State_CME_Organisation_Count_Status",
    "NME_Sector_Organisations_Record_ID": "NME_Sector_Organisations_Record_ID",
    "NME_Sector_Turnover_Record_ID": "NME_Sector_Turnover_Record_ID",
    "NME_Sector_Assets_Record_ID": "NME_Sector_Assets_Record_ID",
    "NME_Sector_Employment_Record_ID": "NME_Sector_Employment_Record_ID",
    "NME_State_Organisations_Record_ID": "NME_State_Organisations_Record_ID",
    "NME_State_Turnover_Record_ID": "NME_State_Turnover_Record_ID",
    "NME_State_Employment_Record_ID": "NME_State_Employment_Record_ID",
    "NME_Top100_Sector_State_Turnover_Record_ID": "NME_Top100_Sector_State_Turnover_Record_ID",
    "National_Sector_Total_Use": "National_Sector_Total_Use",
    "State_CME_Total_Use": "State_CME_Total_Use",
    "Top100_Turnover_Use": "Top100_Turnover_Use",
    "Sector_State_CME_Count_Use": "Sector_State_CME_Count_Use",
    "NME_Interpretation": "NME_Trace_Interpretation",
}

with source_path.open(encoding="utf-8-sig", newline="") as handle:
    reader = csv.DictReader(handle)
    missing_columns = set(column_map.values()) - set(reader.fieldnames)
    if missing_columns:
        raise ValueError(f"Required source columns missing: {sorted(missing_columns)}")
    source = list(reader)

keys = [(r["CME_Sector"], r["State"]) for r in source]
if len(source) != 40 or len(set(keys)) != 40:
    raise ValueError("Expected 40 unique sector-state input rows")

extra_columns = [
    "Q1_Workforce_Evidence_Use",
    "Delivery_Source_File",
    "NME_Source_Master",
]
result = []
for original in source:
    row = {output: original[input_column] for output, input_column in column_map.items()}
    row["Q1_Workforce_Evidence_Use"] = (
        "Use the separate occupation-state detail for shortage and IVI evidence. "
        "Broad-industry mapping does not measure CME workforce demand."
    )
    if row["CME_Sector"] == "Motoring Services":
        row["Q1_Workforce_Evidence_Use"] += (
            " Motoring 5/20 aggregate remains on hold."
        )
    row["Delivery_Source_File"] = source_path.relative_to(repo).as_posix()
    row["NME_Source_Master"] = (
        "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv"
    )
    result.append(row)

delivery.mkdir(parents=True, exist_ok=True)
with destination.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(column_map) + extra_columns)
    writer.writeheader()
    writer.writerows(result)

with destination.open(encoding="utf-8-sig", newline="") as handle:
    written = list(csv.DictReader(handle))

source_by_key = {
    (r["CME_Sector"], r["State"]): r for r in source
}
written_keys = [(r["CME_Sector"], r["State"]) for r in written]
if len(written_keys) != 40 or set(written_keys) != set(source_by_key):
    raise ValueError("Written Q1 keys differ from source")

checked = 0
for row in written:
    original = source_by_key[(row["CME_Sector"], row["State"])]
    for output, input_column in column_map.items():
        if row[output] != original[input_column]:
            raise ValueError(f"Source value changed: {output}")
        checked += 1

print(f"OUTPUT: {destination}")
print(f"ROWS: {len(written)}")
print(f"UNIQUE SECTOR-STATE KEYS: {len(set(written_keys))}")
print(f"COLUMNS: {len(column_map) + len(extra_columns)}")
print(f"SOURCE CELLS VERIFIED: {checked}")
print(f"TOP100 STATUS: {dict(Counter(r['Top100_Reporting_Status'] for r in written))}")
print(
    "SECTOR-STATE CME COUNTS PRESENT: "
    f"{sum(bool(r['Sector_State_CME_Organisation_Count'].strip()) for r in written)}"
)
print("SOURCE VALUE MISMATCHES: 0")
print("PACKAGE STATUS: IN_PREPARATION")

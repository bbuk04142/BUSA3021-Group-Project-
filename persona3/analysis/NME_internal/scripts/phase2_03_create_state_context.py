from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import csv

# Phase 2, Step 03: reconcile and export state-level CME context.
# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
analysis_dir = Path(__file__).resolve().parents[1]
package_dir = persona_dir / "NME" / "analysis_package"

master_path = package_dir / "NME_Persona3_Internal_Analysis_Master.csv"
source_path = package_dir / "core_sources" / "nme_state_overview_2024_25.csv"
output_path = analysis_dir / "outputs" / "phase2_state_cme_context.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    master = list(csv.DictReader(file))

with source_path.open("r", encoding="utf-8-sig", newline="") as file:
    source_rows = list(csv.DictReader(file))

mapping = {
    "Total_CME_Organisations": "Total_CME_Count",
    "Combined_Turnover_AUD": "Combined_Turnover_AUD",
    "Combined_Assets_AUD": "Combined_Assets_AUD",
    "Direct_Employment": "Direct_Employment",
}
expected_units = {
    "Total_CME_Organisations": "Organisations",
    "Combined_Turnover_AUD": "AUD",
    "Combined_Assets_AUD": "AUD",
    "Direct_Employment": "Persons",
}

selected = [
    row for row in master
    if row["Record_Level"].strip() == "State"
    and row["Metric"].strip() in mapping
    and row["Scope"].strip() == "NME state overview"
    and row["Period"].strip() == "FY2024-25"
    and row["Source_Dataset"].strip() == source_path.name
]

grouped = defaultdict(dict)

for row in selected:
    state = row["State"].strip()
    metric = row["Metric"].strip()

    if not state:
        raise ValueError(f"Blank state: {row['Record_ID']}")
    if metric in grouped[state]:
        raise ValueError(f"Duplicate metric: {state}, {metric}")
    if row["Unit"].strip() != expected_units[metric]:
        raise ValueError(f"Unexpected unit: {row['Record_ID']}")

    source_index = int(row["Source_Row"]) - 1
    if not 0 <= source_index < len(source_rows):
        raise ValueError(f"Invalid source row: {row['Record_ID']}")

    source = source_rows[source_index]
    if source["State"].strip() != state:
        raise ValueError(f"State mismatch: {row['Record_ID']}")
    if source["State_Name"].strip() != row["State_Name"].strip():
        raise ValueError(f"State name mismatch: {row['Record_ID']}")
    if source["Source_Page"].strip() != row["Source_Page"].strip():
        raise ValueError(f"Page mismatch: {row['Record_ID']}")
    if Decimal(row["Value"]) != Decimal(source[mapping[metric]]):
        raise ValueError(f"Value mismatch: {row['Record_ID']}")

    grouped[state][metric] = row

if len(source_rows) != 8 or len(grouped) != 8 or len(selected) != 32:
    raise ValueError("Unexpected source or Master coverage")

for state, values in grouped.items():
    if set(values) != set(mapping):
        raise ValueError(f"Incomplete metrics: {state}")

fields = [
    "State",
    "State_Name",
    "Total_CME_Organisations",
    "Combined_Turnover_AUD",
    "Combined_Assets_AUD",
    "Direct_Employment_Persons",
    "Period",
    "Scope",
    "Source_Dataset",
    "Source_Row",
    "Source_Page",
    "Master_Record_IDs",
]

def number(row):
    return format(Decimal(row["Value"]), "f").removesuffix(".0")

output_rows = []
for state in sorted(grouped):
    values = grouped[state]
    source_rows_used = {row["Source_Row"] for row in values.values()}
    pages_used = {row["Source_Page"] for row in values.values()}

    if len(source_rows_used) != 1 or len(pages_used) != 1:
        raise ValueError(f"Inconsistent source references: {state}")

    organisation_row = values["Total_CME_Organisations"]
    output_rows.append({
        "State": state,
        "State_Name": organisation_row["State_Name"],
        "Total_CME_Organisations": number(organisation_row),
        "Combined_Turnover_AUD": number(values["Combined_Turnover_AUD"]),
        "Combined_Assets_AUD": number(values["Combined_Assets_AUD"]),
        "Direct_Employment_Persons": number(values["Direct_Employment"]),
        "Period": "FY2024-25",
        "Scope": "NME state overview",
        "Source_Dataset": source_path.name,
        "Source_Row": next(iter(source_rows_used)),
        "Source_Page": next(iter(pages_used)),
        "Master_Record_IDs": ";".join(
            values[metric]["Record_ID"] for metric in mapping
        ),
    })

output_path.parent.mkdir(parents=True, exist_ok=True)
with output_path.open("x", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(output_rows)

print("RECONCILIATION: PASS - 32 Master values match source CSV")
print(f"OUTPUT: {output_path}")
print(f"OUTPUT ROWS: {len(output_rows)}")

for row in output_rows:
    print(
        f"{row['State']} | organisations={row['Total_CME_Organisations']} "
        f"| turnover_AUD={row['Combined_Turnover_AUD']} "
        f"| assets_AUD={row['Combined_Assets_AUD']} "
        f"| employment={row['Direct_Employment_Persons']}"
    )

from decimal import Decimal
from pathlib import Path
import csv

# Phase 3, Step 05: export Top 100 organisation counts by state.
# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
analysis_dir = Path(__file__).resolve().parents[1]
package_dir = persona_dir / "NME" / "analysis_package"

master_path = package_dir / "NME_Persona3_Internal_Analysis_Master.csv"
source_path = package_dir / "core_sources" / "nme_state_top100_summary_2024_25.csv"
output_path = analysis_dir / "outputs" / "phase3_top100_state_counts.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    master = list(csv.DictReader(file))

with source_path.open("r", encoding="utf-8-sig", newline="") as file:
    source = list(csv.DictReader(file))

selected = [
    row for row in master
    if row["Metric"].strip() == "Top100_Organisation_Count"
    and row["Record_Level"].strip() == "State"
    and row["Scope"].strip() == "Top 100"
    and row["Source_Dataset"].strip() == source_path.name
]

if len(source) != 8 or len(selected) != 8:
    raise ValueError(
        f"Expected 8 source and 8 Master rows; "
        f"found {len(source)} and {len(selected)}"
    )

by_state = {}

for row in selected:
    state = row["State"].strip()
    if not state or state in by_state:
        raise ValueError(f"Blank or duplicate state: {state}")
    if row["Unit"].strip() != "Organisations":
        raise ValueError(f"Unexpected unit: {row['Record_ID']}")
    if row["Period"].strip() != "FY2024-25":
        raise ValueError(f"Unexpected period: {row['Record_ID']}")

    index = int(row["Source_Row"]) - 1
    if not 0 <= index < len(source):
        raise ValueError(f"Invalid source row: {row['Record_ID']}")

    original = source[index]
    if state != original["State"].strip():
        raise ValueError(f"State mismatch: {row['Record_ID']}")
    if Decimal(row["Value"]) != Decimal(original["Top100_Count"]):
        raise ValueError(f"Count mismatch: {row['Record_ID']}")

    source_pages = {
        original["Summary_Source_Page"].strip(),
        original["Snapshot_Source_Page"].strip(),
    }
    if row["Source_Page"].strip() not in source_pages:
        raise ValueError(f"Page mismatch: {row['Record_ID']}")

    by_state[state] = row

total = sum(Decimal(row["Value"]) for row in selected)
if total != 100:
    raise ValueError(f"Expected Top 100 count of 100, found {total}")

fields = [
    "State",
    "Top100_Organisation_Count",
    "Period",
    "Scope",
    "Source_Dataset",
    "Source_Row",
    "Source_Page",
    "Secondary_Source_Page",
    "Master_Record_ID",
]

output_rows = []
for state, row in sorted(
    by_state.items(),
    key=lambda item: (-Decimal(item[1]["Value"]), item[0])
):
    output_rows.append({
        "State": state,
        "Top100_Organisation_Count": str(int(Decimal(row["Value"]))),
        "Period": row["Period"],
        "Scope": row["Scope"],
        "Source_Dataset": row["Source_Dataset"],
        "Source_Row": row["Source_Row"],
        "Source_Page": row["Source_Page"],
        "Secondary_Source_Page": row["Secondary_Source_Page"],
        "Master_Record_ID": row["Record_ID"],
    })

output_path.parent.mkdir(parents=True, exist_ok=True)
with output_path.open("x", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(output_rows)

print("RECONCILIATION: PASS - 8 Master counts match source CSV")
print("TOP 100 STATE COUNT SUM: 100")
print(f"OUTPUT: {output_path}")

for row in output_rows:
    print(f"{row['State']}: {row['Top100_Organisation_Count']}")

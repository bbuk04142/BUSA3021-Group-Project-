from decimal import Decimal
from pathlib import Path
import csv

# Phase 3, Step 03: export the single detailed Top 100 industry count table.
# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
analysis_dir = Path(__file__).resolve().parents[1]
package_dir = persona_dir / "NME" / "analysis_package"

master_path = package_dir / "NME_Persona3_Internal_Analysis_Master.csv"
source_path = package_dir / "core_sources" / "nme_top100_industry_count_2024_25.csv"
output_path = analysis_dir / "outputs" / "phase3_top100_industry_counts.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    master = list(csv.DictReader(file))

with source_path.open("r", encoding="utf-8-sig", newline="") as file:
    source = list(csv.DictReader(file))

selected = [
    row for row in master
    if row["Metric"].strip() == "Top100_Organisation_Count"
    and row["Record_Level"].strip() == "Industry"
    and row["Scope"].strip() == "Top 100"
    and row["Source_Dataset"].strip() == source_path.name
]

if len(source) != 14 or len(selected) != 14:
    raise ValueError(
        f"Expected 14 source and 14 Master rows; "
        f"found {len(source)} and {len(selected)}"
    )

by_industry = {}
for row in selected:
    industry = row["Industry"].strip()
    if not industry or industry in by_industry:
        raise ValueError(f"Blank or duplicate industry: {industry}")
    if row["Unit"].strip() != "Organisations":
        raise ValueError(f"Unexpected unit: {row['Record_ID']}")

    index = int(row["Source_Row"]) - 1
    if not 0 <= index < len(source):
        raise ValueError(f"Invalid source row: {row['Record_ID']}")

    original = source[index]
    for column in ("Industry", "Period", "Source_Page"):
        if row[column].strip() != original[column].strip():
            raise ValueError(f"{column} mismatch: {row['Record_ID']}")

    if Decimal(row["Value"]) != Decimal(original["Organisation_Count"]):
        raise ValueError(f"Count mismatch: {row['Record_ID']}")

    by_industry[industry] = row

total = sum(Decimal(row["Value"]) for row in selected)
if total != 100:
    raise ValueError(f"Expected Top 100 count of 100, found {total}")

fields = [
    "Industry",
    "Top100_Organisation_Count",
    "Period",
    "Scope",
    "Source_Dataset",
    "Source_Row",
    "Source_Page",
    "Master_Record_ID",
]

output_rows = []
for industry, row in sorted(
    by_industry.items(),
    key=lambda item: (-Decimal(item[1]["Value"]), item[0])
):
    output_rows.append({
        "Industry": industry,
        "Top100_Organisation_Count": str(int(Decimal(row["Value"]))),
        "Period": row["Period"],
        "Scope": row["Scope"],
        "Source_Dataset": row["Source_Dataset"],
        "Source_Row": row["Source_Row"],
        "Source_Page": row["Source_Page"],
        "Master_Record_ID": row["Record_ID"],
    })

output_path.parent.mkdir(parents=True, exist_ok=True)
with output_path.open("x", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(output_rows)

print("RECONCILIATION: PASS - 14 Master counts match source CSV")
print("TOP 100 COUNT SUM: 100")
print(f"OUTPUT: {output_path}")

for row in output_rows:
    print(
        f"{row['Industry']}: "
        f"{row['Top100_Organisation_Count']} Top 100 organisations"
    )

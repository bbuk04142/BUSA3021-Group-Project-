from decimal import Decimal
from pathlib import Path
import csv

# Phase 3, Step 04: export observed Top 100 State x Industry turnover.
# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
analysis_dir = Path(__file__).resolve().parents[1]
package_dir = persona_dir / "NME" / "analysis_package"

master_path = package_dir / "NME_Persona3_Internal_Analysis_Master.csv"
source_path = package_dir / "core_sources" / "nme_industry_state_turnover_2024_25.csv"
output_path = (
    analysis_dir / "outputs" / "phase3_top100_state_industry_turnover.csv"
)

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    master = list(csv.DictReader(file))

with source_path.open("r", encoding="utf-8-sig", newline="") as file:
    source = list(csv.DictReader(file))

selected = [
    row for row in master
    if row["Metric"].strip() == "Top100_State_Industry_Turnover_AUD"
    and row["Record_Level"].strip() == "State x Industry"
    and row["Scope"].strip() == "Top 100"
    and row["Source_Dataset"].strip() == source_path.name
]

if len(source) != 28 or len(selected) != 28:
    raise ValueError(
        f"Expected 28 source and 28 Master rows; "
        f"found {len(source)} and {len(selected)}"
    )

by_pair = {}

for row in selected:
    state = row["State"].strip()
    industry = row["Industry"].strip()
    pair = (state, industry)

    if not all(pair) or pair in by_pair:
        raise ValueError(f"Blank or duplicate State x Industry pair: {pair}")
    if row["Unit"].strip() != "AUD":
        raise ValueError(f"Unexpected unit: {row['Record_ID']}")

    index = int(row["Source_Row"]) - 1
    if not 0 <= index < len(source):
        raise ValueError(f"Invalid source row: {row['Record_ID']}")

    original = source[index]

    for column in ("State", "Industry", "Period", "Source_Page"):
        if row[column].strip() != original[column].strip():
            raise ValueError(f"{column} mismatch: {row['Record_ID']}")

    if original["Coverage"].strip() != "Top 100 organisations only":
        raise ValueError(f"Unexpected source coverage: {row['Record_ID']}")
    if Decimal(row["Value"]) != Decimal(original["Turnover_AUD"]):
        raise ValueError(f"Turnover mismatch: {row['Record_ID']}")

    by_pair[pair] = row

source_pairs = {
    (row["State"].strip(), row["Industry"].strip()) for row in source
}
if set(by_pair) != source_pairs:
    raise ValueError("Master and source State x Industry coverage differs")

fields = [
    "State",
    "Industry",
    "Top100_Turnover_AUD",
    "Period",
    "Scope",
    "Coverage",
    "Source_Dataset",
    "Source_Row",
    "Source_Page",
    "Master_Record_ID",
]

output_rows = []
for (state, industry), row in sorted(by_pair.items()):
    output_rows.append({
        "State": state,
        "Industry": industry,
        "Top100_Turnover_AUD": str(int(Decimal(row["Value"]))),
        "Period": row["Period"],
        "Scope": row["Scope"],
        "Coverage": "Top 100 organisations only",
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

print("RECONCILIATION: PASS - 28 Master values match source CSV")
print(f"OBSERVED STATE x INDUSTRY PAIRS: {len(output_rows)}")
print(f"OUTPUT: {output_path}")
print("\nHIGHEST OBSERVED PAIRS:")

for row in sorted(
    output_rows,
    key=lambda item: -int(item["Top100_Turnover_AUD"])
)[:10]:
    print(
        f"{row['State']} | {row['Industry']} | "
        f"AUD {int(row['Top100_Turnover_AUD']):,}"
    )

print("\nMissing pairs were not filled with zero.")

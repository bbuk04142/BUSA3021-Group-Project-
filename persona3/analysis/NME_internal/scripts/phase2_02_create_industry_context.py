from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import csv

# Phase 2, Step 02: reconcile and export five-industry CME context.
# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
analysis_dir = Path(__file__).resolve().parents[1]
package_dir = persona_dir / "NME" / "analysis_package"

master_path = package_dir / "NME_Persona3_Internal_Analysis_Master.csv"
source_path = package_dir / "core_sources" / "nme_industry_overview_2024_25.csv"
output_path = analysis_dir / "outputs" / "phase2_industry_cme_context.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    master = list(csv.DictReader(file))

with source_path.open("r", encoding="utf-8-sig", newline="") as file:
    source_rows = list(csv.DictReader(file))

mapping = {
    "Total_CME_Organisations": "Total_Organisations",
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
    if row["Record_Level"].strip() == "Industry"
    and row["Metric"].strip() in mapping
    and row["Scope"].strip() == "NME industry overview"
    and row["Period"].strip() == "FY2024-25"
    and row["Source_Dataset"].strip() == source_path.name
]

grouped = defaultdict(dict)

for row in selected:
    industry = row["Industry"].strip()
    metric = row["Metric"].strip()

    if metric in grouped[industry]:
        raise ValueError(f"Duplicate metric: {industry}, {metric}")

    if row["Unit"].strip() != expected_units[metric]:
        raise ValueError(f"Unexpected unit: {row['Record_ID']}")

    source_index = int(row["Source_Row"]) - 1
    if not 0 <= source_index < len(source_rows):
        raise ValueError(f"Invalid source row: {row['Record_ID']}")

    source = source_rows[source_index]
    if source["Industry"].strip() != industry:
        raise ValueError(f"Industry mismatch: {row['Record_ID']}")
    if source["Period"].strip() != row["Period"].strip():
        raise ValueError(f"Period mismatch: {row['Record_ID']}")
    if source["Source_Page"].strip() != row["Source_Page"].strip():
        raise ValueError(f"Page mismatch: {row['Record_ID']}")

    master_value = Decimal(row["Value"])
    source_value = Decimal(source[mapping[metric]])
    if master_value != source_value:
        raise ValueError(f"Value mismatch: {row['Record_ID']}")

    grouped[industry][metric] = row

if len(source_rows) != 5 or len(grouped) != 5 or len(selected) != 20:
    raise ValueError("Unexpected source or Master coverage")

for industry, values in grouped.items():
    if set(values) != set(mapping):
        raise ValueError(f"Incomplete metrics: {industry}")

fields = [
    "Industry",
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

output_rows = []
for industry in sorted(grouped):
    values = grouped[industry]
    source_rows_used = {row["Source_Row"] for row in values.values()}
    pages_used = {row["Source_Page"] for row in values.values()}
    if len(source_rows_used) != 1 or len(pages_used) != 1:
        raise ValueError(f"Inconsistent source references: {industry}")

    def number(metric):
        return format(Decimal(values[metric]["Value"]), "f").removesuffix(".0")

    output_rows.append({
        "Industry": industry,
        "Total_CME_Organisations": number("Total_CME_Organisations"),
        "Combined_Turnover_AUD": number("Combined_Turnover_AUD"),
        "Combined_Assets_AUD": number("Combined_Assets_AUD"),
        "Direct_Employment_Persons": number("Direct_Employment"),
        "Period": "FY2024-25",
        "Scope": "NME industry overview",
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

print("RECONCILIATION: PASS - 20 Master values match source CSV")
print(f"OUTPUT: {output_path}")
print(f"OUTPUT ROWS: {len(output_rows)}")
for row in output_rows:
    print(
        f"{row['Industry']} | organisations={row['Total_CME_Organisations']} "
        f"| turnover_AUD={row['Combined_Turnover_AUD']} "
        f"| assets_AUD={row['Combined_Assets_AUD']} "
        f"| employment={row['Direct_Employment_Persons']}"
    )

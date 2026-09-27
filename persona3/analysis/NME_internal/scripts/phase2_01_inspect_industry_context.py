from pathlib import Path
from collections import defaultdict
import csv

# Phase 2, Step 01: inspect comparable industry-level NME observations.
# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
master_path = (
    persona_dir / "NME" / "analysis_package"
    / "NME_Persona3_Internal_Analysis_Master.csv"
)

metrics = (
    "Total_CME_Organisations",
    "Combined_Turnover_AUD",
    "Combined_Assets_AUD",
    "Direct_Employment",
)
scope = "NME industry overview"
period = "FY2024-25"
source = "nme_industry_overview_2024_25.csv"

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    master = list(csv.DictReader(file))

selected = [
    row for row in master
    if row["Record_Level"].strip() == "Industry"
    and row["Metric"].strip() in metrics
    and row["Scope"].strip() == scope
    and row["Period"].strip() == period
    and row["Source_Dataset"].strip() == source
]

grouped = defaultdict(dict)

for row in selected:
    industry = row["Industry"].strip()
    metric = row["Metric"].strip()

    if not industry:
        raise ValueError(f"Blank industry: {row['Record_ID']}")
    if metric in grouped[industry]:
        raise ValueError(f"Duplicate {metric} for {industry}")

    grouped[industry][metric] = row

if len(grouped) != 5 or len(selected) != 20:
    raise ValueError(
        f"Expected 5 industries and 20 metric rows; "
        f"found {len(grouped)} industries and {len(selected)} rows"
    )

for industry, values in grouped.items():
    missing = set(metrics) - set(values)
    if missing:
        raise ValueError(f"Missing metrics for {industry}: {sorted(missing)}")

print(f"MASTER: {master_path}")
print(f"SCOPE: {scope}")
print(f"PERIOD: {period}")
print(f"SOURCE: {source}")
print(
    f"CHECK: {len(grouped)} industries x {len(metrics)} metrics "
    f"= {len(selected)} unique observations"
)

for industry in sorted(grouped):
    print(f"\nINDUSTRY: {industry}")

    for metric in metrics:
        row = grouped[industry][metric]
        print(
            f"  {metric}: {row['Value']} {row['Unit']} "
            f"| ID={row['Record_ID']} "
            f"| Source row={row['Source_Row']} "
            f"| Page={row['Source_Page']}"
        )

from collections import defaultdict
from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
analysis_root = Path(__file__).resolve().parents[2]
nme_path = (
    analysis_root / "NME_internal" / "final_delivery"
    / "NME_Persona3_Analysis_Master.csv"
)
wcm_path = (
    analysis_root / "WCM_internal" / "final_delivery"
    / "WCM_Persona3_Analysis_Master.csv"
)

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

nme = read_csv(nme_path)
wcm = read_csv(wcm_path)

nme_metrics = (
    "Total_CME_Organisations",
    "Combined_Turnover_AUD",
    "Combined_Assets_AUD",
    "Direct_Employment",
)

for level, scope, label_field in (
    ("Industry", "NME industry overview", "Industry"),
    ("State", "NME state overview", "State"),
):
    selected = [
        row for row in nme
        if row["Record_Level"] == level
        and row["Scope"] == scope
        and row["Metric"] in nme_metrics
    ]
    grouped = defaultdict(dict)
    for row in selected:
        label = row[label_field].strip()
        metric = row["Metric"].strip()
        if not label or metric in grouped[label]:
            raise ValueError(f"Blank label or duplicate NME metric: {label}, {metric}")
        grouped[label][metric] = row

    expected = 5 if level == "Industry" else 8
    if len(grouped) != expected or len(selected) != expected * 4:
        raise ValueError(f"Unexpected NME {level} coverage")

    print("\n" + "=" * 72)
    print(f"NME {level.upper()} CONTEXT | {scope} | FY2024-25")
    for label in sorted(grouped):
        values = grouped[label]
        if set(values) != set(nme_metrics):
            raise ValueError(f"Incomplete NME metrics: {label}")
        print(
            f"{label} | organisations={values['Total_CME_Organisations']['Value']} "
            f"| turnover_AUD={values['Combined_Turnover_AUD']['Value']} "
            f"| assets_AUD={values['Combined_Assets_AUD']['Value']} "
            f"| direct_employment={values['Direct_Employment']['Value']}"
        )

organisation_rows = [
    row for row in wcm if row["Record_Level"] == "Organisation"
]
grouped_wcm = defaultdict(dict)
for row in organisation_rows:
    key = row["Organisation_Match_Key"].strip()
    metric = row["Metric"].strip()
    if metric in grouped_wcm[key]:
        raise ValueError(f"Duplicate WCM organisation metric: {key}, {metric}")
    grouped_wcm[key][metric] = row

if len(grouped_wcm) != 3 or len(organisation_rows) != 13:
    raise ValueError("Unexpected Australian WCM organisation coverage")

print("\n" + "=" * 72)
print("WCM AUSTRALIAN RANKED ORGANISATION EXAMPLES | 2023 measures")
for key in sorted(grouped_wcm):
    metrics = grouped_wcm[key]
    turnover = metrics["turnover_2023_usd_bn"]
    employee = metrics.get("employees_2023")
    print(
        f"{turnover['Organisation_Name']} "
        f"| WCM_activity={turnover['WCM_Economic_Activity']} "
        f"| turnover_USD_bn={turnover['Value']} "
        f"| employees={employee['Value'] if employee else '[not reported]'} "
        f"| turnover_source_page={turnover['Source_PDF_Page']}"
    )

print("\nINTERPRETATION:")
print("NME rows are Australian aggregates; WCM rows are selected ranked organisations.")
print("No cross-source sector match, currency conversion or workforce-pressure score was made.")

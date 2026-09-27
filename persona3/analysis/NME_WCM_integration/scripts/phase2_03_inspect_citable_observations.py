from decimal import Decimal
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

def value(row):
    return Decimal(row["Value"].strip().replace(",", ""))

nme = read_csv(nme_path)
wcm = read_csv(wcm_path)

groups = (
    ("NME INDUSTRY OVERVIEW", "Industry", "NME industry overview",
     ("Total_CME_Organisations", "Combined_Turnover_AUD", "Direct_Employment")),
    ("NME STATE OVERVIEW", "State", "NME state overview",
     ("Total_CME_Organisations", "Combined_Turnover_AUD", "Direct_Employment")),
)

for title, level, scope, metrics in groups:
    print("\n" + "=" * 72)
    print(title)
    for metric in metrics:
        selected = [
            row for row in nme
            if row["Record_Level"] == level
            and row["Scope"] == scope
            and row["Metric"] == metric
        ]
        expected = 5 if level == "Industry" else 8
        if len(selected) != expected:
            raise ValueError(f"Unexpected {level} observations: {metric}")
        ordered = sorted(selected, key=value, reverse=True)
        print(f"\n{metric} | {scope}:")
        for row in ordered[:3]:
            label = row["Industry"] if level == "Industry" else row["State"]
            print(
                f"  {label}: {value(row):,} {row['Unit']} "
                f"| ID={row['Record_ID']}"
            )

pairs = [
    row for row in nme
    if row["Record_Level"] == "State x Industry"
    and row["Scope"] == "Top 100"
    and row["Metric"] == "Top100_State_Industry_Turnover_AUD"
]
if len(pairs) != 28:
    raise ValueError("Unexpected Top 100 state x industry pairs")

print("\n" + "=" * 72)
print("NME TOP 100 OBSERVED STATE x INDUSTRY TURNOVER | top 5 of 28")
for row in sorted(pairs, key=value, reverse=True)[:5]:
    print(
        f"  {row['State']} | {row['Industry']}: "
        f"{value(row):,} AUD | ID={row['Record_ID']}"
    )

australian = [
    row for row in wcm if row["Record_Level"] == "Organisation"
]
if len(australian) != 13:
    raise ValueError("Unexpected WCM organisation observations")

print("\n" + "=" * 72)
print("WCM AUSTRALIAN RANKED ORGANISATION OBSERVATIONS")
for name in sorted({row["Organisation_Name"] for row in australian}):
    rows = [row for row in australian if row["Organisation_Name"] == name]
    print(f"\n{name} | activity={rows[0]['WCM_Economic_Activity']}")
    for row in sorted(rows, key=lambda item: item["Metric"]):
        print(
            f"  {row['Metric']}: {value(row):,} {row['Unit']} "
            f"| period={row['Measure_Period']} "
            f"| ID={row['Analysis_Record_ID']}"
        )

print("\nThese are separate NME aggregates and WCM ranked examples.")
print("No combined ranking, industry crosswalk or shortage measure was created.")

from collections import Counter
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

state_industry = [
    row for row in nme
    if row["Record_Level"].strip() == "State x Industry"
]

print(f"NME STATE x INDUSTRY ROWS: {len(state_industry)}")
print("METRICS:", dict(Counter(
    row["Metric"].strip() for row in state_industry
)))
print("SCOPES:", dict(Counter(
    row["Scope"].strip() for row in state_industry
)))
print("COVERAGE:", dict(Counter(
    row["Coverage"].strip() for row in state_industry
)))
print("UNITS:", dict(Counter(
    row["Unit"].strip() for row in state_industry
)))

pairs = {
    (row["State"].strip(), row["Industry"].strip())
    for row in state_industry
}
if len(state_industry) != 28 or len(pairs) != 28:
    raise ValueError("Unexpected NME state x industry observations")

print(f"DISTINCT OBSERVED STATE x INDUSTRY PAIRS: {len(pairs)}")
print("STATES:", ", ".join(sorted({state for state, _ in pairs})))
print("INDUSTRIES:")
for industry in sorted({industry for _, industry in pairs}):
    print(f"  {industry}")

print("\nFIRST FIVE OBSERVATIONS:")
for row in sorted(
    state_industry,
    key=lambda item: (item["State"], item["Industry"])
)[:5]:
    print(
        f"  {row['Record_ID']} | {row['State']} | {row['Industry']} "
        f"| {row['Metric']}={row['Value']} {row['Unit']} "
        f"| coverage={row['Coverage']}"
    )

state_industry_org_counts = [
    row for row in state_industry
    if row["Metric"] == "Total_CME_Organisations"
]
print(
    "\nFULL-POPULATION STATE x INDUSTRY ORGANISATION COUNTS: "
    f"{len(state_industry_org_counts)}"
)

wcm_state_fields = [
    column for column in wcm[0]
    if column.casefold() in {"state", "state_name", "territory"}
]
print(f"WCM AUSTRALIAN STATE FIELDS: {wcm_state_fields}")

print("\nINTERPRETATION:")
print("Observed NME pairs measure Top 100 turnover, not CME organisation counts.")
print("Absent NME pairs are missing, not automatically zero.")
print("WCM final Master cannot assign its Australian examples to a state.")

import csv
from collections import Counter, defaultdict
from pathlib import Path

external = Path(__file__).resolve().parents[1]
persona = external.parents[1]
context_path = external / "outputs" / "prepared" / "phase4_4_q1_sector_state_context.csv"
detail_path = external / "outputs" / "prepared" / "phase4_4_q1_sector_occupation_state_detail.csv"
nme_path = persona / "analysis" / "NME_internal" / "final_delivery" / "NME_Persona3_Analysis_Master.csv"

def load(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

context = load(context_path)
detail = load(detail_path)
nme = load(nme_path)

print(f"Q1 CONTEXT ROWS: {len(context)}")
print(f"Q1 DETAIL ROWS: {len(detail)}")
print(f"NME ANALYSIS ROWS: {len(nme)}")

print("\nNME METRICS BY RECORD LEVEL")
by_level = defaultdict(Counter)
for row in nme:
    by_level[row["Record_Level"]][row["Metric"]] += 1
for level, metrics in sorted(by_level.items()):
    print(f"  {level}:")
    for metric, count in metrics.items():
        print(f"    {metric}: {count}")

print("\nQ1 SECTOR CONTEXT: NSW EXAMPLE PER SECTOR")
selected = [
    "Team_Q1_Context_Mapping_Confidence",
    "Team_Q1_Context_Sector_National_CME_Organisations",
    "Team_Q1_Context_Sector_National_Turnover_AUD",
    "Team_Q1_Context_Employment_Weighted_State_Shortage_Density_Proxy",
    "Team_Q1_Context_Employment_Weighted_National_Growth_2025_2035_Proxy",
    "Team_Q1_State_Occupation_Groups_In_Shortage",
    "Team_Q1_State_Top100_Sector_State_Turnover_AUD",
    "Team_Q1_Context_Sector_State_CME_Organisation_Count_Status",
    "Team_Shortage_Share_Use",
]
for row in context:
    if row["State"] == "NSW":
        print(f"  SECTOR: {row['CME_Sector']}")
        for field in selected:
            print(f"    {field}: {row.get(field)!r}")

print("\nQ1 NME SOURCE RECORDS FOR FIVE SECTORS")
sector_names = {row["CME_Sector"] for row in context}
for row in nme:
    if row["Record_Level"] == "Industry" and row["Industry"] in sector_names:
        print(
            f"  {row['Record_ID']} | {row['Industry']} | {row['Metric']} "
            f"| value={row['Value']} | period={row['Period']} | scope={row['Scope']}"
        )

print("\nQ1 DETAIL STATUS BY SECTOR")
by_sector = defaultdict(list)
for row in detail:
    by_sector[row["CME_Sector"]].append(row)
for sector, rows in sorted(by_sector.items()):
    codes = {r["ANZSCO_v13_Unit_Group"] for r in rows}
    states = {r["State"] for r in rows}
    national_shortage_codes = {
        r["ANZSCO_v13_Unit_Group"]
        for r in rows
        if r["Classmate_National_In_Shortage"].lower() == "true"
    }
    print(
        f"  {sector} | rows={len(rows)} | occupations={len(codes)} "
        f"| states={len(states)} | national_shortage_codes={len(national_shortage_codes)} "
        f"| IVI_status={dict(Counter(r['Q2_IVI_Match_Status'] for r in rows))}"
    )
